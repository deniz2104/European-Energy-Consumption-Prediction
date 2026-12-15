import pandas as pd
from src.importer.constants.rest_countries import REST_COUNTRIES_FILE
from src.importer.constants.nager import NAGER_LONG_WEEKENDS_FILE
from entsoe.mappings import Area

def common_countries() -> pd.DataFrame:
    countries = pd.read_parquet(REST_COUNTRIES_FILE, columns=["Code", "CapitalLatitude", "CapitalLongitude"])
    nager = pd.read_parquet(NAGER_LONG_WEEKENDS_FILE, columns=["Code"])
    return countries[countries.Code.isin(nager.Code) & countries.Code.isin(list(Area.__members__))]
