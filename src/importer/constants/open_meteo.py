from typing import Final
from src.importer.source import Column, Endpoint
from src.importer.constants.dates import end_date, start_date
from src.importer.constants.general import DATA_DIR, TIMEZONE

OPEN_METEO_URL : Final[str] = "https://archive-api.open-meteo.com/v1/archive"
OPEN_METEO_PAUSE : Final[int] = 10

OPEN_METEO_FILE : Final[str] = str(DATA_DIR / "open_meteo.parquet")

OPEN_METEO_FIELDS : Final[list[Column]] = [
    Column("code", "Code"),
    Column("time", "Datetime"),
    Column("temperature_2m", "Temperature"),
    Column("relative_humidity_2m", "Humidity"),
    Column("precipitation", "Precipitation"),
    Column("cloud_cover", "CloudCover"),
    Column("wind_speed_10m", "WindSpeed"),
    Column("shortwave_radiation", "ShortwaveRadiation"),
    Column("is_day", "IsDay"),
]

OPEN_METEO_FIXED_PARAMS : Final[dict[str, str]] = {
    "hourly": ",".join(c.field for c in OPEN_METEO_FIELDS if c.field not in ("time", "code")),
    "start_date": start_date(),
    "end_date": end_date(),
    "timezone": TIMEZONE,
}

OPEN_METEO_ENDPOINTS : Final[list[Endpoint]] = [
    Endpoint(OPEN_METEO_FIELDS, OPEN_METEO_FILE),
]