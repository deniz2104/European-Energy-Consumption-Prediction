import numpy as np
import pandas as pd

from src.pipeline.feature.constants.countries import EU_LABELS, REST_COUNTRIES_FEATURE_FILE
from src.pipeline.constants.columns import CODE
from src.importer.constants.rest_countries import REST_COUNTRIES_FILE

class CountryFeatured:
    def __init__(self):
        self.countries = pd.read_parquet(REST_COUNTRIES_FILE)

    def build(self) -> pd.DataFrame:
        c = self.countries
        return c[[CODE, "Name", "Capital", "SubRegion", "EuMember"]].assign(
            SubRegion=c["SubRegion"].astype("category"),
            SubRegionEu=(c["SubRegion"] + ", " + c["EuMember"].map(EU_LABELS)).astype("category"),
            LogDensity=np.log(c["Population"] / c["AreaKm2"]),
        )

    def export(self) -> None:
        self.build().to_parquet(REST_COUNTRIES_FEATURE_FILE, index=False)
