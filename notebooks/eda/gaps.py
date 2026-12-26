from dataclasses import dataclass

import numpy as np
import pandas as pd

from eda.constants import BAND, BANDS, GAP_COLUMNS, HOUR, LOAD
from src.pipeline.constants.columns import CODE


@dataclass(frozen=True)
class Gap:
    code: str
    period: tuple[pd.Timestamp, pd.Timestamp]

    @property
    def hours(self) -> int:
        start, end = self.period
        return (end - start) // HOUR + 1

    @property
    def band(self) -> str:
        return next(label for label, longest in BANDS.items() if self.hours <= longest)

    @classmethod
    def find_all(cls, partitions: dict[str, pd.DataFrame]) -> list["Gap"]:
        gaps = []
        for code, df in partitions.items():
            empty = (df[LOAD].isna() | df[LOAD].le(0).fillna(False)).to_numpy(dtype=bool)
            previous_empty = np.concatenate(([False], empty[:-1]))
            next_empty = np.concatenate((empty[1:], [False]))
            starts = df.index[empty & ~previous_empty]
            ends = df.index[empty & ~next_empty]
            gaps += [cls(code, period) for period in zip(starts, ends)]
        return gaps

    @classmethod
    def to_frame(cls, partitions: dict[str, pd.DataFrame]) -> pd.DataFrame:
        return pd.DataFrame(
            [(gap.code, gap.period, gap.hours, gap.band) for gap in cls.find_all(partitions)],
            columns=list(GAP_COLUMNS),
        )

    @staticmethod
    def count_per_band(gaps: pd.DataFrame) -> pd.DataFrame:
        counts = gaps.groupby([CODE, BAND]).size().unstack(fill_value=0)
        return counts.reindex(columns=list(BANDS), fill_value=0)
