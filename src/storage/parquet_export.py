from abc import ABC, abstractmethod

import pandas as pd

class ParquetExport(ABC):
    file: str

    @abstractmethod
    def build(self) -> pd.DataFrame: ...

    def export(self) -> None:
        self.build().to_parquet(self.file, index=False)
