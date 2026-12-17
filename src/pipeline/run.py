from concurrent.futures import ThreadPoolExecutor
from typing import Callable

from src.storage.cleaner import build_and_clean
from src.storage.exporter import Exporter
from src.importer.constants.nager import NAGER_HOLIDAYS_FILE, NAGER_LONG_WEEKENDS_FILE
from src.importer.constants.rest_countries import REST_COUNTRIES_FILE
from src.importer.constants.dates import archive_end_date, end_date, recent_start_date, start_date
from src.importer.constants.open_meteo import (
    OPEN_METEO_ARCHIVE_URL,
    OPEN_METEO_FILE,
    OPEN_METEO_FORECAST_URL,
)
from src.pipeline.transform.dataset import EnergyDataset
from src.pipeline.extract.entso_e import EntsoeExporter
from src.pipeline.extract.nager import nager_source
from src.pipeline.extract.open_meteo import open_meteo_source
from src.pipeline.feature.calendar import NagerFeatured
from src.pipeline.feature.countries import CountryFeatured
from src.pipeline.feature.weather import WeatherFeatures
from src.pipeline.extract.rest_countries import rest_countries_source
from src.utils.logger import MaskingFormatter
from src.utils.secrets import ENTSOE_API_KEY, REST_COUNTRIES_API_KEY

def countries_task() -> None:
    Exporter(rest_countries_source(REST_COUNTRIES_API_KEY)).export()
    build_and_clean(CountryFeatured(), REST_COUNTRIES_FILE)

def weather_task() -> None:
    # both write the same file: the archive first, then the recent days it does not have yet
    Exporter(
        open_meteo_source(OPEN_METEO_ARCHIVE_URL, start_date(), archive_end_date(), OPEN_METEO_FILE),
        open_meteo_source(OPEN_METEO_FORECAST_URL, recent_start_date(), end_date(), OPEN_METEO_FILE),
    ).export()
    build_and_clean(WeatherFeatures(), OPEN_METEO_FILE)

def nager_task() -> None:
    Exporter(nager_source()).export()
    # the calendar needs only the two nager files
    build_and_clean(NagerFeatured(), NAGER_HOLIDAYS_FILE, NAGER_LONG_WEEKENDS_FILE)

def load_task() -> None:
    EntsoeExporter(ENTSOE_API_KEY).export()

def run_parallel(*tasks: Callable[[], None]) -> None:
    with ThreadPoolExecutor(max_workers=len(tasks)) as pool:
        futures = [pool.submit(task) for task in tasks]

    for future in futures:
        future.result()

def main() -> None:
    MaskingFormatter.setup_logging()
    countries_task()
    nager_task()
    run_parallel(weather_task, load_task)
    EnergyDataset().export()

if __name__ == "__main__":
    main()
