from typing import Final
from src.importer.constants.general import DATA_DIR

WEATHER_FEATURE_FILE : Final[str] = str(DATA_DIR / "weather_features.parquet")
DEFAULT_HEATING_BASE : Final[float] = 18
DEFAULT_COOLING_BASE : Final[float] = 22
HOURS_PER_DAY : Final[int] = 24
PRECEDING_HOUR_COLUMNS : Final[tuple[str, ...]] = ("Precipitation", "ShortwaveRadiation")
