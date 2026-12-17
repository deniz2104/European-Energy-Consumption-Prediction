from pathlib import Path
from typing import Protocol

class Exportable(Protocol):
    def export(self) -> None: ...

def build_and_clean(features: Exportable, *raw_files: str) -> None:
    features.export()
    for file in raw_files:
        Path(file).unlink()
