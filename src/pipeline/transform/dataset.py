import numpy as np
import pandas as pd
from entsoe import Area

from src.importer.constants.general import DATASET_FILE
from src.importer.constants.nager import NAGER_FEATURED_FILE

from src.pipeline.constants.columns import CODE, DATETIME, LOCAL_DATETIME, DATE
from src.pipeline.feature.constants.weather import WEATHER_FEATURE_FILE
from src.pipeline.feature.constants.load import LOAD_FEATURE_FILE
from src.pipeline.transform.quality_criteria import QualityCriteria
from src.storage.parquet_export import ParquetExport

class EnergyDataset(ParquetExport):
    file = DATASET_FILE

    def __init__(self):
        self.load = pd.read_parquet(LOAD_FEATURE_FILE)
        self.weather = pd.read_parquet(WEATHER_FEATURE_FILE)
        self.calendar = pd.read_parquet(NAGER_FEATURED_FILE)

    @staticmethod
    def local_time(df: pd.DataFrame) -> pd.Series:
        return df.groupby(CODE)[DATETIME].transform(lambda s: s.dt.tz_convert(Area[s.name].tz).dt.tz_localize(None))

    @staticmethod
    def cyclical(name: str, value: pd.Series, period: int) -> dict:
        angle = 2 * np.pi * value / period
        return {name + "Sin": np.sin(angle), name + "Cos": np.cos(angle)}

    def add_time(self, df: pd.DataFrame) -> pd.DataFrame:
        local = df[LOCAL_DATETIME].dt
        return df.assign(
            Hour=local.hour,
            DayOfWeek=local.dayofweek,
            Month=local.month,
            **self.cyclical("Hour", local.hour, 24),
            **self.cyclical("DayOfWeek", local.dayofweek, 7),
            **self.cyclical("Month", local.month - 1, 12),
        )

    def build(self) -> pd.DataFrame:
        # weather has every hour, so hours without load stay as rows and can be flagged
        weather = self.weather[self.weather[CODE].isin(self.load[CODE])]
        df = weather.merge(self.load, on=[CODE, DATETIME], how="left")
        df[LOCAL_DATETIME] = self.local_time(df)
        df[DATE] = df[LOCAL_DATETIME].dt.normalize()
        df = self.add_time(df)
        df = df.merge(self.calendar, on=[CODE, DATE])
        return QualityCriteria.flag(df)
