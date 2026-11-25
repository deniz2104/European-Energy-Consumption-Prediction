from src.storage.exporter import Exporter
from src.importer.constants.dates import archive_end_date, end_date, recent_start_date, start_date
from src.importer.constants.open_meteo import (
    OPEN_METEO_ARCHIVE_URL,
    OPEN_METEO_FILE,
    OPEN_METEO_FORECAST_URL,
)
from src.pipeline.raw_data_import.entso_e import EntsoeExporter
from src.pipeline.raw_data_import.nager import nager_source
from src.pipeline.raw_data_import.open_meteo import open_meteo_source
from src.pipeline.raw_data_import.raw_data_explained.nager import NagerCalendar
from src.pipeline.raw_data_import.rest_countries import rest_countries_source
from src.utils.logger import setup_logging
from src.utils.secrets import ENTSOE_API_KEY, REST_COUNTRIES_API_KEY

def export_open_meteo() -> None:
    Exporter(open_meteo_source(OPEN_METEO_ARCHIVE_URL, start_date(), archive_end_date(), OPEN_METEO_FILE)).export()
    Exporter(open_meteo_source(OPEN_METEO_FORECAST_URL, recent_start_date(), end_date(), OPEN_METEO_FILE)).export(append=True)

def export_nager() -> None:
    Exporter(nager_source()).export()
    # the calendar needs only the two nager files
    NagerCalendar().export()

def main() -> None:
    setup_logging()
    Exporter(rest_countries_source(REST_COUNTRIES_API_KEY)).export(needs_flatten=True)
    export_nager()
    export_open_meteo()
    EntsoeExporter(ENTSOE_API_KEY).export()

if __name__ == "__main__":
    main()
