from src.importer.constants.open_meteo import (
    OPEN_METEO_ENDPOINTS,
    OPEN_METEO_FIXED_PARAMS,
    OPEN_METEO_PAUSE,
    OPEN_METEO_URL,
)
from src.importer.constants.rest_countries import REST_COUNTRIES_FILE
from src.importer.pagination import ColumnarPage, SinglePage
from src.storage.reader import Reader
from src.importer.source import Query, Source, SourceGroup

def open_meteo_source() -> SourceGroup:
    return SourceGroup(
        base=Source(
            api_token=None,
            url=OPEN_METEO_URL,
            paginator=ColumnarPage(SinglePage(records_path="hourly", pause=OPEN_METEO_PAUSE)),
            query=Query(
                fixed=OPEN_METEO_FIXED_PARAMS,
                keys=["code", "latitude", "longitude"],
                values=Reader(REST_COUNTRIES_FILE).lists("Code", "CapitalLatitude", "CapitalLongitude"),
            ),
        ),
        endpoints=OPEN_METEO_ENDPOINTS,
    )
