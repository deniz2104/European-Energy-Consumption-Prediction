import time
from typing import Any, Iterable, Iterator, Protocol

from src.importer.client.api_client import APIClient
from src.importer.models import Page

def _dig_json(data: Any, path: str) -> Any:
    for key in filter(None, path.split(".")):
        data = data[key]
    return data

class Paginator(Protocol):
    def pages(self, api: APIClient, endpoint_params: dict | None, path_params: dict | None, query_params: dict | None) -> Iterable[Page]: ...

class SinglePage:
    def __init__(self, records_path: str, pause: float = 0):
        self.records_path, self.pause = records_path, pause

    def pages(self, api: APIClient, endpoint_params: dict | None,  path_params: dict | None, query_params: dict | None):
        raw = api.request(endpoint_params, path_params, query_params)
        time.sleep(self.pause)
        yield _dig_json(raw, self.records_path)

class OffsetPagination:
    def __init__(self, limit: int, pause: float, records_path: str, more: str):
        self.limit, self.pause, self.records_path, self.more = limit, pause, records_path, more

    def pages(self, api: APIClient, endpoint_params: dict | None, path_params: dict | None, query_params: dict | None):
        offset = 0
        while True:
            raw = api.request(
                endpoint_params,
                path_params,
                query_params={**(query_params or {}), "limit": self.limit, "offset": offset},
            )
            records = _dig_json(raw, self.records_path)
            yield records
            if not _dig_json(raw, self.more) or not records:
                return
            offset += len(records)
            time.sleep(self.pause)

class ColumnarPage:
    def __init__(self, inner):
        self.inner = inner

    def pages(self, api : APIClient, endpoint_params: dict | None, path_params: dict | None, query_params: dict | None) -> Iterator[Page]:
        for page in self.inner.pages(api, endpoint_params, path_params, query_params):
            yield [dict(zip(page, row)) for row in zip(*page.values(), strict=True)]