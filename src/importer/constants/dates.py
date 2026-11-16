import pandas as pd

from src.importer.constants.general import TIMEZONE

LAG_DAYS = 5
HISTORY_YEARS = 3

def end_date() -> str:
    return (pd.Timestamp.today().normalize() - pd.Timedelta(days=LAG_DAYS)).date().isoformat()

def start_date() -> str:
    return (pd.Timestamp(end_date()) - pd.DateOffset(years=HISTORY_YEARS)).date().isoformat()

def years() -> list[int]:
    return list(range(pd.Timestamp(start_date()).year, pd.Timestamp(end_date()).year + 1))

def yearly_windows() -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    start = pd.Timestamp(start_date(), tz=TIMEZONE)
    end = pd.Timestamp(end_date(), tz=TIMEZONE) + pd.Timedelta(days=1)
    bounds = [*pd.date_range(start, end, freq=pd.DateOffset(years=1)), end]
    return list(zip(bounds, bounds[1:]))
