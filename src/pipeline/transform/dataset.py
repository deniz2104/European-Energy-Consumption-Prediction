import pandas as pd
from entsoe import Area

from src.importer.constants.entso_e import ENTSOE_LOAD
from src.importer.constants.general import DATASET_FILE
from src.importer.constants.nager import NAGER_CALENDAR_FILE

from src.pipeline.constants.columns import CODE, DATETIME, LOCAL_DATETIME, DATE
from src.pipeline.feature.constants.weather import WEATHER_FEATURE_FILE
from src.pipeline.transform.quality_criteria import QualityCriteria
from src.storage.parquet_export import ParquetExport

class EnergyDataset(ParquetExport):
    file = DATASET_FILE

    def __init__(self):
        self.load = pd.read_parquet(ENTSOE_LOAD.file)
        self.weather = pd.read_parquet(WEATHER_FEATURE_FILE)
        self.calendar = pd.read_parquet(NAGER_CALENDAR_FILE)

    @staticmethod
    def local_time(df: pd.DataFrame) -> pd.Series:
        return df.groupby(CODE)[DATETIME].transform(lambda s: s.dt.tz_convert(Area[s.name].tz).dt.tz_localize(None))

    def build(self) -> pd.DataFrame:
        # weather has every hour, so hours without load stay as rows and can be flagged
        weather = self.weather[self.weather[CODE].isin(self.load[CODE])]
        df = weather.merge(self.load, on=[CODE, DATETIME], how="left")
        df[LOCAL_DATETIME] = self.local_time(df)
        df[DATE] = df[LOCAL_DATETIME].dt.normalize()
        return QualityCriteria.flag(df.merge(self.calendar, on=[CODE, DATE]))
