from typing import Final
from pathlib import Path

METHOD : Final[str] = "GET"
TIMEOUT : Final[int] = 60
RETRY_TOTAL : Final[int] = 5
RETRY_BACKOFF_FACTOR : Final[float] = 2
RETRY_AFTER_MAX : Final[int] = 120
RETRY_STATUS_CODES : Final[tuple[int, ...]] = (429, 502, 503, 504, 599)
SKIP_STATUS_CODES : Final[tuple[int, ...]] = (400, 404)
DATA_DIR : Final[Path] = Path(__file__).resolve().parents[2] / "data"
TIMEZONE : Final[str] = "UTC"
EXCLUDED_COUNTRIES : Final[tuple[str, ...]] = ("CY",)  # most of 2024 load is missing
DATASET_FILE : Final[str] = str(DATA_DIR / "dataset.parquet")
