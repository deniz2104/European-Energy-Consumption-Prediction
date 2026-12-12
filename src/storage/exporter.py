import logging
from collections import defaultdict
from itertools import chain
from pathlib import Path
from typing import Callable, Iterable

import pandas as pd

from src.importer.models import Column, Page
from src.importer.source import SourceGroup

log = logging.getLogger(__name__)

ToFormat = Callable[..., None]
PARQUET: ToFormat = pd.DataFrame.to_parquet
CSV: ToFormat = pd.DataFrame.to_csv


class Exporter:
    def __init__(self, *groups: SourceGroup):
        self.groups = groups

    def export(self, to_format: ToFormat = PARQUET) -> None:
        sources_per_file = defaultdict(list)
        for group in self.groups:
            for source, file in group.sources():
                sources_per_file[file].append(source)

        for file, sources in sources_per_file.items():
            pages = chain.from_iterable(source.fetch() for source in sources)
            self.write(to_frame(pages), sources[0].columns, file, to_format)

    @staticmethod
    def write(df: pd.DataFrame, columns: list[Column], file: str, to_format: ToFormat = PARQUET) -> None:
        path = Path(file).with_suffix("." + to_format.__name__.removeprefix("to_"))
        path.parent.mkdir(parents=True, exist_ok=True)
        to_format(clean(df, columns), path, index=False)


def clean(df: pd.DataFrame, columns: list[Column]) -> pd.DataFrame:
    fields = [column.field for column in columns]
    names = [column.name for column in columns]
    required = [column.name for column in columns if column.required]

    df = flatten(df, fields).reindex(columns=fields).set_axis(names, axis=1)
    df = drop_incomplete(df, required)
    return parse_dates(df.convert_dtypes())


def to_frame(pages: Iterable[Page]) -> pd.DataFrame:
    frames = [pd.json_normalize(page) for page in pages if page]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def flatten(df: pd.DataFrame, fields: list[str]) -> pd.DataFrame:
    # json_normalize keeps lists whole: "capitals.0.name" comes from the first item of "capitals"
    for field in fields:
        head, sep, rest = field.partition(".0.")
        if sep and head in df:
            values = df[head].astype(object).str[0]
            for key in rest.split("."):
                values = values.astype(object).str.get(key)
            df[field] = values
    return df


def drop_incomplete(df: pd.DataFrame, required: list[str]) -> pd.DataFrame:
    complete = df[required].replace("", None).notna().all(axis=1)
    if not complete.all():
        log.warning("dropped %d/%d rows with a null/empty value", (~complete).sum(), len(df))
    return df[complete].reset_index(drop=True)


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    for name in df.select_dtypes("string"):
        has_time = df[name].str.contains(":").any()  # timestamps go to UTC, plain dates do not
        try:
            df[name] = pd.to_datetime(df[name], format="ISO8601", utc=has_time)
        except (ValueError, TypeError):
            pass  # not a date column
    return df
