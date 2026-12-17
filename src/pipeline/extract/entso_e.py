import logging
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

import pandas as pd
from entsoe.entsoe import EntsoeRawClient
from entsoe.parsers import parse_loads
from requests import RequestException

from src.storage.exporter import Exporter
from src.importer.client.retry_session import RetrySession
from src.importer.client.skip_status import SkipStatus
from src.utils.logger import MaskingFormatter
from src.importer.constants.dates import yearly_windows
from src.importer.constants.entso_e import ENTSOE_LOAD, ENTSOE_WORKERS
from src.importer.constants.general import TIMEOUT, TIMEZONE
from src.pipeline.extract.utils import common_countries

log = logging.getLogger(__name__)

@dataclass(frozen=True)
class EntsoeExporter:
    api_key: str

    def export(self) -> None:
        with ThreadPoolExecutor(max_workers=ENTSOE_WORKERS) as pool:
            countries = pool.map(self._country, common_countries()["Code"])
        frames = [frame for country in countries for frame in country]

        df = pd.concat(frames).rename_axis("time").reset_index()
        df = df.drop_duplicates(["code", "time"])
        Exporter.write(df, ENTSOE_LOAD.columns, ENTSOE_LOAD.file)

    def _country(self, code: str) -> list[pd.DataFrame]:
        client = EntsoeRawClient(api_key=self.api_key, timeout=TIMEOUT, session=RetrySession())
        country = []
        for start, end in reversed(yearly_windows()):
            try:
                with SkipStatus() as skip:
                    xml = client.query_load(code, start=start, end=end)
                    country.append(self._hourly(xml, code))
            
            except RequestException as error:
                raise type(error)(MaskingFormatter.mask_token(str(error))) from None

            if skip and not country:
                log.warning("skipped %s: no data in the latest year", code)
                break

            if skip:
                log.warning("skipped %s from %s", code, start.date())

        return country[::-1]

    @staticmethod
    def _hourly(xml: str, code: str) -> pd.DataFrame:
        return (
            parse_loads(xml, process_type="A16")
            .tz_convert(TIMEZONE)
            .resample("h")
            .mean()
            .assign(code=code)
        )
