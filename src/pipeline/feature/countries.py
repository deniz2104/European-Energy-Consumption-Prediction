import numpy as np
import pandas as pd

from src.pipeline.feature.constants.countries import EU_LABELS, REST_COUNTRIES_FEATURE_FILE
from src.pipeline.constants.columns import CODE
from src.importer.constants.rest_countries import REST_COUNTRIES_FILE
from src.storage.parquet_export import ParquetExport

class CountryFeatured(ParquetExport):
    file = REST_COUNTRIES_FEATURE_FILE

    def __init__(self):
        self.countries = pd.read_parquet(REST_COUNTRIES_FILE)

    def build(self) -> pd.DataFrame:
        countries = self.countries
        columns = [CODE, "Name", "Capital", "CapitalLatitude", "CapitalLongitude", "SubRegion", "EuMember"]
        return countries[columns].assign(
            SubRegion=countries["SubRegion"].astype("category"),
            SubRegionEu=(countries["SubRegion"] + ", " + countries["EuMember"].map(EU_LABELS)).astype("category"),
            LogDensity=np.log(countries["Population"] / countries["AreaKm2"]),
        )
