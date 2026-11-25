import pandas as pd

from src.importer.constants.general import TIMEZONE

ERA5_LAG_DAYS = 6  # ERA5 in the Open-Meteo archive is published ~6 days late
HISTORY_YEARS = 3

def _days_ago(days: int) -> str:
    return (pd.Timestamp.today().normalize() - pd.Timedelta(days=days)).date().isoformat()

def end_date() -> str:
    return _days_ago(1)

def start_date() -> str:
    return (pd.Timestamp(end_date()) - pd.DateOffset(years=HISTORY_YEARS)).date().isoformat()

def archive_end_date() -> str:
    return _days_ago(ERA5_LAG_DAYS)

def recent_start_date() -> str:
    return _days_ago(ERA5_LAG_DAYS - 1)

def years() -> list[int]:
    return list(range(pd.Timestamp(start_date()).year, pd.Timestamp(end_date()).year + 1))

def yearly_windows() -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    start = pd.Timestamp(start_date(), tz=TIMEZONE)
    end = pd.Timestamp(end_date(), tz=TIMEZONE) + pd.Timedelta(days=1)
    bounds = [*pd.date_range(start, end, freq=pd.DateOffset(years=1)), end]
    return list(zip(bounds, bounds[1:]))
