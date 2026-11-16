from dataclasses import dataclass
from typing import Any

import pandas as pd

@dataclass(frozen=True)
class CsvReader:
    file: str

    def lists(self, *columns: str) -> list[list[Any]]:
        df = pd.read_csv(self.file, keep_default_na=False)
        return [df[column].tolist() for column in columns]
