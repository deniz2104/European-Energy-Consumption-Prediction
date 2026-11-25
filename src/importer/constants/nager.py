from typing import Final
from src.importer.constants.general import DATA_DIR
from src.importer.source import Column, Endpoint

NAGER_URL : Final[str] = "https://date.nager.at/api/v3/{endpoint}/{year}/{code}"
NAGER_PUBLIC_HOLIDAY_ENDPOINT : Final[str] = "PublicHolidays"
NAGER_LONG_WEEKEND_ENDPOINT : Final[str] = "LongWeekend"

NAGER_HOLIDAYS_FILE : Final[str] = str(DATA_DIR / "nager_holidays.parquet")
NAGER_LONG_WEEKENDS_FILE : Final[str] = str(DATA_DIR / "nager_long_weekends.parquet")
NAGER_CALENDAR_FILE : Final[str] = str(DATA_DIR / "nager_calendar.parquet")

NAGER_HOLIDAY_FIELDS : Final[list[Column]] = [
    Column("code", "Code"),
    Column("year", "Year"),
    Column("date", "Date"),
    Column("localName", "LocalName"),
    Column("name", "Name"),
    Column("global", "Global"),
    Column("types", "Types"),
    Column("counties", "Counties", required=False),
]

NAGER_LONG_WEEKEND_FIELDS : Final[list[Column]] = [
    Column("code", "Code"),
    Column("year", "Year"),
    Column("startDate", "StartDate"),
    Column("endDate", "EndDate"),
    Column("dayCount", "DayCount"),
    Column("bridgeDays", "BridgeDays"),
]

NAGER_ENDPOINTS : Final[list[Endpoint]] = [
    Endpoint(NAGER_HOLIDAY_FIELDS, NAGER_HOLIDAYS_FILE, {"endpoint": NAGER_PUBLIC_HOLIDAY_ENDPOINT}),
    Endpoint(NAGER_LONG_WEEKEND_FIELDS, NAGER_LONG_WEEKENDS_FILE, {"endpoint": NAGER_LONG_WEEKEND_ENDPOINT}),
]
