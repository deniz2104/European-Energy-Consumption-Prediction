import math
from collections.abc import Callable
from typing import Final

import pandas as pd

from src.pipeline.constants.columns import CODE

HOUR : Final[pd.Timedelta] = pd.Timedelta(hours=1)
HOURS_PER_DAY : Final[int] = 24
WEEK_HOURS : Final[int] = 168
LONG_GAP_HOURS : Final[int] = 12

LOAD : Final[str] = "Load"
NAME : Final[str] = "Name"
PERIOD : Final[str] = "Period"
HOURS : Final[str] = "Hours"
BAND : Final[str] = "Band"
GAP_COLUMNS : Final[tuple[str, ...]] = (CODE, PERIOD, HOURS, BAND)
IS_IMPUTED : Final[str] = "IsImputed"
DATE : Final[str] = "Date"
IS_PUBLIC : Final[str] = "IsPublic"

DAY : Final[pd.Timedelta] = pd.Timedelta(days=1)
SUNDAY : Final[int] = 6

BANDS : Final[dict[str, float]] = {
    "1-3h": 3,
    "4-23h": 23,
    "24h+": math.inf,
}

CHARTS : Final[dict[str, Callable[[pd.DataFrame], pd.Series]]] = {
    "Empty load hours (%)": lambda df: df[LOAD].isna(),
    "Zero load hours (%)": lambda df: df[LOAD].eq(0).fillna(False),
}
