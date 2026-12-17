from src.importer.constants.dates import years
from src.importer.constants.nager import NAGER_ENDPOINTS, NAGER_URL
from src.pipeline.feature.constants.countries import REST_COUNTRIES_FEATURE_FILE
from src.importer.pagination import SinglePage
from src.storage.reader import Reader
from src.importer.models import Path
from src.importer.source import Source, SourceGroup

def nager_source() -> SourceGroup:
    codes, = Reader(REST_COUNTRIES_FEATURE_FILE).lists("Code")
    return SourceGroup(
        base=Source(
            api_token=None,
            url=NAGER_URL,
            paginator=SinglePage(records_path=""),
            path=Path(keys=["code", "year"], values=[codes, years()]),
        ),
        endpoints=NAGER_ENDPOINTS,
    )
