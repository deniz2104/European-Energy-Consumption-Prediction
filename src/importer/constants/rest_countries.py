from typing import Final
from src.importer.constants.general import DATA_DIR
from src.importer.models import Column, Endpoint

REST_COUNTRIES_URL : Final[str] = "https://api.restcountries.com/countries/v5/region/Europe"
REST_COUNTRIES_LIMIT : Final[int] = 100
REST_COUNTRIES_PAUSE : Final[int] = 1
REST_COUNTRIES_FILE : Final[str] = str(DATA_DIR / "countries.parquet")

REST_COUNTRIES_FIELDS: Final[list[Column]] = [
    Column("names.common", "Name"),
    Column("codes.alpha_2", "Code"),
    Column("subregion", "SubRegion"),
    Column("capitals.0.name", "Capital"),
    Column("capitals.0.coordinates.lat", "CapitalLatitude"),
    Column("capitals.0.coordinates.lng", "CapitalLongitude"),
    Column("population", "Population"),
    Column("area.kilometers", "AreaKm2"),
    Column("memberships.eu", "EuMember"),
]

REST_COUNTRIES_ENDPOINTS : Final[list[Endpoint]] = [
    Endpoint(REST_COUNTRIES_FIELDS, REST_COUNTRIES_FILE),
]