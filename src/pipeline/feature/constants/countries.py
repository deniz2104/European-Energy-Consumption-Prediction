from src.importer.constants.general import DATA_DIR
from typing import Final

REST_COUNTRIES_FEATURE_FILE : Final[str] = str(DATA_DIR / "countries_features.parquet")
EU_LABELS : Final[dict[bool, str]] = {True: "EU", False: "non-EU"}