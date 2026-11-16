from src.csv_io.exporter import CsvExporter
from src.pipeline.raw_data_import.entso_e import EntsoeExporter
from src.pipeline.raw_data_import.nager import nager_source
from src.pipeline.raw_data_import.open_meteo import open_meteo_source
from src.pipeline.raw_data_import.rest_countries import rest_countries_source
from src.utils.logger import setup_logging
from src.utils.secrets import ENTSOE_API_KEY, REST_COUNTRIES_API_KEY

SOURCES = {
    "rest_countries": lambda: rest_countries_source(REST_COUNTRIES_API_KEY),
    "nager": nager_source,
    "open_meteo": open_meteo_source
}

def main() -> None:
    setup_logging()
    for _, source in SOURCES.items():
        CsvExporter(source()).export()

    EntsoeExporter(ENTSOE_API_KEY).export()

if __name__ == "__main__":
    main()
