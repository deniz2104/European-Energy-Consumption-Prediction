import pandas as pd

from src.pipeline.transform.constants.quality_criteria import IS_INVALID_LOAD, LOAD

class QualityCriteria:
    @staticmethod
    def flag(df: pd.DataFrame) -> pd.DataFrame:
        return df.assign(**{IS_INVALID_LOAD: df[LOAD].isna() | (df[LOAD] <= 0)})
