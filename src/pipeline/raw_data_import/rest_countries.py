from src.importer.constants.rest_countries import (
    REST_COUNTRIES_ENDPOINTS,
    REST_COUNTRIES_LIMIT,
    REST_COUNTRIES_PAUSE,
    REST_COUNTRIES_URL,
)
from src.importer.pagination import OffsetPagination
from src.importer.source import Source, SourceGroup

def rest_countries_source(token: str | None) -> SourceGroup:
    return SourceGroup(
        base=Source(
            api_token=token,
            url=REST_COUNTRIES_URL,
            paginator=OffsetPagination(
                REST_COUNTRIES_LIMIT, REST_COUNTRIES_PAUSE, records_path="data.objects", more="data.meta.more"
            ),
        ),
        endpoints=REST_COUNTRIES_ENDPOINTS,
    )
