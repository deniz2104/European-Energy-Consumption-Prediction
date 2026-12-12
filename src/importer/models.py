from dataclasses import dataclass, field
from itertools import product
from typing import Any, NamedTuple

Record = dict[str, Any]
Page = list[Record]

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
