import logging
from dataclasses import dataclass

import pandas as pd
from entsoe.entsoe import EntsoeRawClient
from entsoe.mappings import Area
from entsoe.parsers import parse_loads

from src.storage.exporter import Exporter
from src.storage.reader import Reader
from src.importer.client.retry_session import RetrySession
from src.importer.client.skip_status import SkipStatus
from src.importer.constants.dates import yearly_windows
from src.importer.constants.entso_e import ENTSOE_LOAD
from src.importer.constants.general import TIMEOUT, TIMEZONE
from src.importer.constants.rest_countries import REST_COUNTRIES_FILE

log = logging.getLogger(__name__)

@dataclass(frozen=True)
class EntsoeExporter:
    api_key: str

    def export(self) -> None:
        client = EntsoeRawClient(api_key=self.api_key, timeout=TIMEOUT, session=RetrySession())
        frames = []
        for code in self._codes():
            country = []
            for start, end in reversed(yearly_windows()):
                with SkipStatus() as skip:
                    xml = client.query_load(code, start=start, end=end)
                    country.append(self._hourly(xml, code))
                
                if skip and not country:
                    log.warning("skipped %s: no data in the latest year", code)
                    break
                
                if skip:
                    log.warning("skipped %s from %s", code, start.date())
            
            frames.extend(reversed(country))

        df = pd.concat(frames).rename_axis("time").reset_index()
        df = df.drop_duplicates(["code", "time"])
        Exporter.write(df, ENTSOE_LOAD.columns, ENTSOE_LOAD.file)

    @staticmethod
    def _codes() -> list[str]:
        codes, = Reader(REST_COUNTRIES_FILE).lists("Code")
        return [code for code in codes if code in Area.__members__]

    @staticmethod
    def _hourly(xml: str, code: str) -> pd.DataFrame:
        return (
            parse_loads(xml, process_type="A16")
            .tz_convert(TIMEZONE)
            .resample("h")
            .mean()
            .assign(code=code)
        )
