from typing import Final

import pandas as pd
from entsoe import Area

from src.importer.constants.entso_e import ENTSOE_LOAD
from src.importer.constants.general import DATASET_FILE
from src.importer.constants.nager import NAGER_CALENDAR_FILE
from src.importer.constants.open_meteo import OPEN_METEO_FILE

CODE : Final[str] = "Code"
DATETIME : Final[str] = "Datetime"
LOCAL_DATETIME : Final[str] = "LocalDatetime"
DATE : Final[str] = "Date"

class EnergyDataset:
    def __init__(self):
        self.load = pd.read_parquet(ENTSOE_LOAD.file)
        self.weather = pd.read_parquet(OPEN_METEO_FILE)
        self.calendar = pd.read_parquet(NAGER_CALENDAR_FILE)

    @staticmethod
    def local_time(df: pd.DataFrame) -> pd.Series:
        return df.groupby(CODE)[DATETIME].transform(lambda s: s.dt.tz_convert(Area[s.name].tz).dt.tz_localize(None))

    def build(self) -> pd.DataFrame:
        df = self.load.merge(self.weather, on=[CODE, DATETIME])
        df[LOCAL_DATETIME] = self.local_time(df)
        df[DATE] = df[LOCAL_DATETIME].dt.normalize()
        return df.merge(self.calendar, on=[CODE, DATE])

    def export(self) -> None:
        self.build().to_parquet(DATASET_FILE, index=False)
