from src.importer.constants.open_meteo import (
    OPEN_METEO_FIELDS,
    OPEN_METEO_FIXED_PARAMS,
    OPEN_METEO_PAUSE,
)

from src.importer.pagination import ColumnarPage, SinglePage
from src.importer.models import Endpoint, Query
from src.importer.source import Source, SourceGroup
from src.pipeline.extract.utils import common_countries

def open_meteo_source(url: str, start: str, end: str, file: str) -> SourceGroup:
    countries = common_countries()
    return SourceGroup(
        base=Source(
            api_token=None,
            url=url,
            paginator=ColumnarPage(SinglePage(records_path="hourly", pause=OPEN_METEO_PAUSE)),
            query=Query(
                fixed=OPEN_METEO_FIXED_PARAMS | {"start_date": start, "end_date": end},
                keys=["code", "latitude", "longitude"],
                values=[countries[c].tolist() for c in countries],
            ),
        ),
        endpoints=[Endpoint(OPEN_METEO_FIELDS, file)],
    )
