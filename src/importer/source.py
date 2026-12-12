from dataclasses import dataclass, field, replace
from typing import Any, Iterator

from src.importer.client.api_client import APIClient
from src.importer.client.skip_status import SkipStatus
from src.importer.models import Endpoint, Page, Path, Query, Column
from src.importer.pagination import Paginator

@dataclass(frozen=True)
class Source:
    api_token: str | None
    url: str
    paginator: Paginator
    endpoint_params: dict[str, Any] | None = None
    columns: list[Column] = field(default_factory=list)
    path: Path = field(default_factory=Path)
    query: Query = field(default_factory=Query)
    failed_query_calls: set = field(default_factory=set, init=False, repr=False)

    def fetch(self) -> Iterator[Page]:
        with APIClient(self.url, self.api_token) as api:
            for path in self.path.combos:
                outer = next(iter(path.values()), None)
                
                if outer in self.failed_query_calls:
                    continue
                
                for sent in self.query.calls:
                    with SkipStatus() as skip:
                        for page in self.paginator.pages(api, self.endpoint_params or {}, path, sent):
                            yield [path | sent | record for record in page]
                    
                    if skip:
                        self.failed_query_calls.add(outer)

@dataclass(frozen=True)
class SourceGroup:
    base: Source
    endpoints: list[Endpoint]

    def __post_init__(self):
        if not self.endpoints:
            raise ValueError("A SourceGroup needs at least one endpoint")

    def sources(self) -> Iterator[tuple[Source, str]]:
        for endpoint in self.endpoints:
            yield replace(self.base, endpoint_params=endpoint.params, columns=endpoint.columns), endpoint.file
