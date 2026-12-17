from typing import Final
from src.importer.constants.general import DATA_DIR

LOAD_FEATURE_FILE : Final[str] = str(DATA_DIR / "load_features.parquet")
DAY_AHEAD_GAP_HOURS : Final[int] = 48
WEEK_HOURS : Final[int] = 168
ROLLING_MIN_HOURS : Final[int] = 144
