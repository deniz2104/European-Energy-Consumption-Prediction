from collections import defaultdict

import pandas as pd

from src.importer.constants.dates import end_date, start_date
from src.importer.constants.nager import NAGER_CALENDAR_FILE, NAGER_HOLIDAYS_FILE, NAGER_LONG_WEEKENDS_FILE
from src.pipeline.feature.constants.calendar import (
    PUBLIC,
    REGIONAL,
    LONG_WEEKEND,
    BRIDGE_DAY,
    WEEKEND,
    WORKDAY,
    SATURDAY,
)

class NagerCalendar:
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
                labels_by_day[weekend["Code"], day].add(LONG_WEEKEND)
            for day in weekend["BridgeDays"]:
                labels_by_day[weekend["Code"], pd.Timestamp(day)].add(BRIDGE_DAY)

    @staticmethod
    def _holiday_label(label: str, is_global: bool) -> str:
        return REGIONAL if label == PUBLIC and not is_global else label

    @staticmethod
    def _row(code: str, day: pd.Timestamp, labels: set[str], all_labels: list[str]) -> dict:
        if day.dayofweek >= SATURDAY:
            labels = labels | {WEEKEND}

        flags = {"Is" + label: label in labels for label in all_labels}
        day_type = " + ".join(sorted(labels)) if labels else WORKDAY
        return {"Code": code, "Date": day, **flags, "DayType": day_type}

    def build(self) -> pd.DataFrame:
        labels_by_day = self.labels_per_day()
        all_labels = sorted(set().union(*labels_by_day.values()) | {WEEKEND})
        days = pd.date_range(start_date(), end_date())
        return pd.DataFrame(
            self._row(code, day, labels_by_day.get((code, day), set()), all_labels)
            for code in self.holidays["Code"].unique()
            for day in days
        )

    def export(self) -> None:
        self.build().convert_dtypes().to_parquet(NAGER_CALENDAR_FILE, index=False)
