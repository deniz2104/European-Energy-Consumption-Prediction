import pandas as pd

from src.importer.constants.open_meteo import OPEN_METEO_FILE
from src.pipeline.constants.columns import CODE, DATETIME
from src.pipeline.feature.constants.weather import (
    WEATHER_FEATURE_FILE,
    DEFAULT_HEATING_BASE,
    DEFAULT_COOLING_BASE,
    HOURS_PER_DAY,
    PRECEDING_HOUR_COLUMNS,
)
from src.storage.parquet_export import ParquetExport

class WeatherFeatures(ParquetExport):
    file = WEATHER_FEATURE_FILE

    def __init__(self):
        self.weather = pd.read_parquet(OPEN_METEO_FILE)

    def build(self) -> pd.DataFrame:
        df = self.weather.sort_values([CODE, DATETIME], ignore_index=True)
        temperature = df["Temperature"]
        by_country = temperature.groupby(df[CODE])

        # Open-Meteo reports these for the preceding hour, load is for the following one
        preceding = list(PRECEDING_HOUR_COLUMNS)

        return df.assign(
            **df.groupby(CODE)[preceding].shift(-1),
            HeatingDegrees=(DEFAULT_HEATING_BASE - temperature).clip(lower=0),
            CoolingDegrees=(temperature - DEFAULT_COOLING_BASE).clip(lower=0),
            Temperature24hMean=by_country.transform(lambda s: s.rolling(HOURS_PER_DAY).mean()),
            TemperatureChange24h=by_country.diff(HOURS_PER_DAY),
        )
