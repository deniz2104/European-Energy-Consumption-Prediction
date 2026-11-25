from dataclasses import dataclass
from typing import Any

import pandas as pd

@dataclass(frozen=True)
class Reader:
    file: str

    def lists(self, *columns: str) -> list[list[Any]]:
        df = pd.read_parquet(self.file)
        return [df[column].tolist() for column in columns]
