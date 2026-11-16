from dataclasses import dataclass, field, replace
from itertools import product
from typing import Any, Iterable, Iterator, NamedTuple, Protocol

from src.importer.client.api_client import APIClient
from src.importer.client.skip_status import SkipStatus

Record = dict[str, Any]
Page = list[Record]

class Paginator(Protocol):
    def pages(self, api: APIClient, endpoint_params: dict | None, path_params: dict | None, query_params: dict | None) -> Iterable[Page]: ...

class Column(NamedTuple):
    field: str
    name: str
    required: bool = True

@dataclass(frozen=True)
class Path:
    keys: list[str] = field(default_factory=list)
    values: list[list[Any]] = field(default_factory=list)

    def __post_init__(self):
        if len(self.keys) != len(self.values):
            raise ValueError(f"keys ({len(self.keys)}) and values ({len(self.values)}) must have the same length")

    @property
    def combos(self) -> list[dict[str, Any]]:
        return [dict(zip(self.keys, c)) for c in product(*self.values)] if self.values else [{}]

@dataclass(frozen=True)
class Query:
    fixed: dict[str, Any] = field(default_factory=dict)
    keys: list[str] = field(default_factory=list)
    values: list[list[Any]] = field(default_factory=list)

    def __post_init__(self):
        if len(self.keys) != len(self.values):
            raise ValueError(f"keys ({len(self.keys)}) and values ({len(self.values)}) must have the same length")
        if len({len(v) for v in self.values}) > 1:
            raise ValueError("every values list must have the same length")

    @property
    def calls(self) -> list[dict[str, Any]]:
        return [self.fixed] if not self.keys else [self.fixed | dict(zip(self.keys, row)) for row in zip(*self.values)]

@dataclass(frozen=True)
class Endpoint:
    columns: list[Column]
    file: str
    params: dict[str, Any] | None = None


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