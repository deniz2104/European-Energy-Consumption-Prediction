from src.importer.constants.open_meteo import (
    OPEN_METEO_FIELDS,
    OPEN_METEO_FIXED_PARAMS,
    OPEN_METEO_PAUSE,
)
from src.importer.constants.rest_countries import REST_COUNTRIES_FILE
from src.importer.pagination import ColumnarPage, SinglePage
from src.storage.reader import Reader
from src.importer.models import Endpoint, Query
from src.importer.source import Source, SourceGroup

def open_meteo_source(url: str, start: str, end: str, file: str) -> SourceGroup:
    return SourceGroup(
        base=Source(
            api_token=None,
            url=url,
            paginator=ColumnarPage(SinglePage(records_path="hourly", pause=OPEN_METEO_PAUSE)),
            query=Query(
                fixed=OPEN_METEO_FIXED_PARAMS | {"start_date": start, "end_date": end},
                keys=["code", "latitude", "longitude"],
                values=Reader(REST_COUNTRIES_FILE).lists("Code", "CapitalLatitude", "CapitalLongitude"),
            ),
        ),
        endpoints=[Endpoint(OPEN_METEO_FIELDS, file)],
    )
