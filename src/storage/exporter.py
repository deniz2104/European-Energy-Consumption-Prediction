import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pandas as pd

from src.importer.models import Column, Page
from src.importer.source import SourceGroup

log = logging.getLogger(__name__)

@dataclass(frozen=True)
class Exporter:
    group: SourceGroup

    def export(self, needs_flatten: bool = False, append: bool = False) -> None:
        for source, file in self.group.sources():
            self.write(self._pages_to_frame(source.fetch()), source.columns, file, needs_flatten, append)

    @staticmethod
    def write(df: pd.DataFrame, columns: list[Column], file: str, needs_flatten: bool = False, append: bool = False) -> None:
        df = Exporter._select_columns(df, columns, needs_flatten)
        df = Exporter._drop_incomplete_rows(df, columns)
        df = Exporter._detect_dates(df.convert_dtypes())

        df = pd.concat([pd.read_parquet(file), df], ignore_index=True) if append else df

        Path(file).parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(file, index=False)

    @staticmethod
    def _detect_dates(df: pd.DataFrame) -> pd.DataFrame:
        for column in df.select_dtypes("string"):
            try:
                # only timestamps go to UTC; plain dates (holidays) stay calendar dates
                df[column] = pd.to_datetime(df[column], format="ISO8601", utc=df[column].str.contains(":").any())
            except (ValueError, TypeError):
                pass  # not a date column
        return df

    @staticmethod
    def _pages_to_frame(pages: Iterable[Page]) -> pd.DataFrame:
        frames = [pd.json_normalize(page) for page in pages if page]
        return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

    @staticmethod
    def _select_columns(df: pd.DataFrame, columns: list[Column], needs_flatten: bool = False) -> pd.DataFrame:
        fields = [column.field for column in columns]
        names = [column.name for column in columns]
        df = Exporter.flatten_list(fields, df) if needs_flatten else df
        return df.reindex(columns=fields).set_axis(names, axis=1)

    @staticmethod
    def flatten_list(fields:list[str], df: pd.DataFrame) -> pd.DataFrame:
        for field in fields:
            # json_normalize keeps lists whole: "capitals.0.name" is read from the first item of "capitals"
            head, sep, rest = field.partition(".0.")
            if sep and head in df:
                values = df[head]
                for key in [0, *rest.split(".")]:
                    values = values.astype(object).str.get(key)
                df[field] = values
        return df

    @staticmethod
    def _drop_incomplete_rows(df: pd.DataFrame, columns: list[Column]) -> pd.DataFrame:
        required = df[[column.name for column in columns if column.required]]
        incomplete = (required.isna() | required.isin([""])).any(axis=1)
        
        if incomplete.any():
            log.warning("dropped %d/%d rows with a null/empty value", incomplete.sum(), len(df))
        
        return df[~incomplete].reset_index(drop=True)
