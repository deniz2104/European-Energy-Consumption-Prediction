from src.importer.constants.dates import years
from src.importer.constants.nager import NAGER_ENDPOINTS, NAGER_URL
from src.importer.constants.rest_countries import REST_COUNTRIES_FILE
from src.importer.pagination import SinglePage
from src.csv_io.reader import CsvReader
from src.importer.source import Path, Source, SourceGroup

def nager_source() -> SourceGroup:
    codes, = CsvReader(REST_COUNTRIES_FILE).lists("Code")
    return SourceGroup(
        base=Source(
            api_token=None,
            url=NAGER_URL,
            paginator=SinglePage(records_path=""),
            path=Path(keys=["code", "year"], values=[codes, years()]),
        ),
        endpoints=NAGER_ENDPOINTS,
    )
