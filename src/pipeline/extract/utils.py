import pandas as pd
from src.importer.constants.general import EXCLUDED_COUNTRIES
from src.importer.constants.nager import NAGER_FEATURED_FILE
from src.pipeline.feature.constants.countries import REST_COUNTRIES_FEATURE_FILE
from entsoe.mappings import Area

def common_countries() -> pd.DataFrame:
    countries = pd.read_parquet(REST_COUNTRIES_FEATURE_FILE, columns=["Code", "CapitalLatitude", "CapitalLongitude"])
    nager = pd.read_parquet(NAGER_FEATURED_FILE, columns=["Code"])
    return countries[
        countries.Code.isin(nager.Code)
        & countries.Code.isin(list(Area.__members__))
        & ~countries.Code.isin(EXCLUDED_COUNTRIES)
    ]
