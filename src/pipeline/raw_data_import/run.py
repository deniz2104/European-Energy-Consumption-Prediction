from src.storage.exporter import Exporter
from src.pipeline.raw_data_import.entso_e import EntsoeExporter
from src.pipeline.raw_data_import.nager import nager_source
from src.pipeline.raw_data_import.open_meteo import open_meteo_source
from src.pipeline.raw_data_import.rest_countries import rest_countries_source
from src.utils.logger import setup_logging
from src.utils.secrets import ENTSOE_API_KEY, REST_COUNTRIES_API_KEY

def main() -> None:
    setup_logging()
    Exporter(rest_countries_source(REST_COUNTRIES_API_KEY)).export(needs_flatten=True)
    Exporter(nager_source()).export()
    Exporter(open_meteo_source()).export()
    EntsoeExporter(ENTSOE_API_KEY).export()

if __name__ == "__main__":
    main()
