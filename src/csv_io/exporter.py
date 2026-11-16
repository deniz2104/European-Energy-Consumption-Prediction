import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd

from src.importer.source import Column, Page, SourceGroup

log = logging.getLogger(__name__)

ENCODING = "utf-8"

@dataclass(frozen=True)
class CsvExporter:
    group: SourceGroup

    def export(self) -> None:
        for source, file in self.group.sources():
            self.write(self._pages_to_frame(source.fetch()), source.columns, file)

    @staticmethod
    def write(df: pd.DataFrame, columns: list[Column], file: str) -> None:
        df = CsvExporter._select_columns(df, columns)
        df = CsvExporter._drop_incomplete_rows(df, columns)

        Path(file).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(file, index=False, encoding=ENCODING)

    @staticmethod
    def _pages_to_frame(pages: Iterable[Page]) -> pd.DataFrame:
        frames = [pd.json_normalize(page) for page in pages if page]
        return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

    @staticmethod
    def _select_columns(df: pd.DataFrame, columns: list[Column]) -> pd.DataFrame:
        fields = [column.field for column in columns]
        names = [column.name for column in columns]
        return df.reindex(columns=fields).set_axis(names, axis=1)

    @staticmethod
    def _drop_incomplete_rows(df: pd.DataFrame, columns: list[Column]) -> pd.DataFrame:
        required = df[[column.name for column in columns if column.required]]
        incomplete = (required.isna() | required.isin([""])).any(axis=1)
        
        if incomplete.any():
            log.warning("dropped %d/%d rows with a null/empty value", incomplete.sum(), len(df))
        
        return df[~incomplete].reset_index(drop=True)
