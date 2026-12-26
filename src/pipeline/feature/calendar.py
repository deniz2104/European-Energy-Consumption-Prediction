from collections import defaultdict

import pandas as pd

from src.importer.constants.dates import calendar_end_date, start_date, years
from src.importer.constants.nager import NAGER_FEATURED_FILE, NAGER_HOLIDAYS_FILE, NAGER_LONG_WEEKENDS_FILE
from src.pipeline.feature.constants.calendar import (
    DayLabel,
    WORKDAY,
    SATURDAY,
    DAY_TYPE_PRIORITY,
)
from src.storage.parquet_export import ParquetExport

class NagerFeatured(ParquetExport):
    file = NAGER_FEATURED_FILE

    def __init__(self):
        self.holidays = pd.read_parquet(NAGER_HOLIDAYS_FILE)
        self.long_weekends = pd.read_parquet(NAGER_LONG_WEEKENDS_FILE)

    def labels_per_day(self) -> dict:
        labels_by_day = defaultdict(set)
        self._add_holidays(labels_by_day)
        self._add_long_weekends(labels_by_day)
        return labels_by_day

    def _add_holidays(self, labels_by_day: dict) -> None:
        for holiday in self.holidays.to_dict("records"):
            labels = {self._holiday_label(label, holiday["Global"]) for label in holiday["Types"]}
            labels_by_day[holiday["Code"], holiday["Date"]] |= labels

    def _add_long_weekends(self, labels_by_day: dict) -> None:
        for weekend in self.long_weekends.to_dict("records"):
            for day in pd.date_range(weekend["StartDate"], weekend["EndDate"]):
                labels_by_day[weekend["Code"], day].add(DayLabel.LONG_WEEKEND)
            for day in weekend["BridgeDays"]:
                labels_by_day[weekend["Code"], pd.Timestamp(day)].add(DayLabel.BRIDGE_DAY)

    @staticmethod
    def _holiday_label(label: str, is_global: bool) -> str:
        return DayLabel.REGIONAL if label == DayLabel.PUBLIC and not is_global else label

    @staticmethod
    def _row(code: str, day: pd.Timestamp, labels: set[str]) -> dict:
        if day.dayofweek >= SATURDAY:
            labels = labels | {DayLabel.WEEKEND}

        flags = {"Is" + label: label in labels for label in DayLabel}
        day_type = next((label for label in DAY_TYPE_PRIORITY if label in labels), WORKDAY)
        return {"Code": code, "Date": day, **flags, "DayType": day_type}

    @staticmethod
    def _add_neighbours(df: pd.DataFrame) -> pd.DataFrame:
        holiday, long_weekend, code = df["IsPublic"], df["IsLongWeekend"], df["Code"]
        next_holiday = df["Date"].where(holiday).groupby(code).bfill()
        runs = long_weekend.groupby([code, (~long_weekend).cumsum()])

        return df.assign(
            IsDayBeforeHoliday=holiday.groupby(code).shift(-1, fill_value=False),
            IsDayAfterHoliday=holiday.groupby(code).shift(1, fill_value=False),
            DaysToNextHoliday=(next_holiday - df["Date"]).dt.days,
            LongWeekendCount=runs.transform("sum").where(long_weekend, 0),
        )

    def build(self) -> pd.DataFrame:
        labels_by_day = self.labels_per_day()
        days = pd.date_range(f"{start_date()[:4]}-01-01", f"{years()[-1]}-12-31")
        df = self._add_neighbours(pd.DataFrame(
            self._row(code, day, labels_by_day.get((code, day), set()))
            for code in self.holidays["Code"].unique()
            for day in days
        ))
        return df[df["Date"].between(start_date(), calendar_end_date())].reset_index(drop=True).convert_dtypes()
