from collections import defaultdict
from typing import Final

import pandas as pd

from src.importer.constants.dates import end_date, start_date
from src.importer.constants.nager import NAGER_CALENDAR_FILE, NAGER_HOLIDAYS_FILE, NAGER_LONG_WEEKENDS_FILE

PUBLIC : Final[str] = "Public"
REGIONAL : Final[str] = "Regional"
LONG_WEEKEND : Final[str] = "LongWeekend"
BRIDGE_DAY : Final[str] = "BridgeDay"
WEEKEND : Final[str] = "Weekend"
WORKDAY : Final[str] = "Workday"
SATURDAY : Final[int] = 5

class NagerCalendar:
    def __init__(self):
        self.holidays = pd.read_parquet(NAGER_HOLIDAYS_FILE)
        self.long_weekends = pd.read_parquet(NAGER_LONG_WEEKENDS_FILE)

    def labels_per_day(self) -> dict:
        labels_by_day = defaultdict(set)

        for holiday in self.holidays.to_dict("records"):
            for label in holiday["Types"]:
                # a public holiday that only applies to some regions of the country
                if label == PUBLIC and not holiday["Global"]:
                    label = REGIONAL
                labels_by_day[holiday["Code"], holiday["Date"]].add(label)

        for weekend in self.long_weekends.to_dict("records"):
            for day in pd.date_range(weekend["StartDate"], weekend["EndDate"]):
                labels_by_day[weekend["Code"], day].add(LONG_WEEKEND)
            for day in weekend["BridgeDays"]:
                labels_by_day[weekend["Code"], pd.Timestamp(day)].add(BRIDGE_DAY)

        return labels_by_day

    def build(self) -> pd.DataFrame:
        labels_by_day = self.labels_per_day()
        all_labels = sorted(set().union(*labels_by_day.values()) | {WEEKEND})

        rows = []
        for code in self.holidays["Code"].unique():
            for day in pd.date_range(start_date(), end_date()):
                labels = labels_by_day.get((code, day), set())
                if day.dayofweek >= SATURDAY:
                    labels = labels | {WEEKEND}

                row = {"Code": code, "Date": day}
                for label in all_labels:
                    row["Is" + label] = label in labels
                row["DayType"] = " + ".join(sorted(labels)) if labels else WORKDAY
                rows.append(row)

        return pd.DataFrame(rows)

    def export(self) -> None:
        self.build().convert_dtypes().to_parquet(NAGER_CALENDAR_FILE, index=False)
