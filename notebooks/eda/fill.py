from functools import partial

import numpy as np
import pandas as pd
from entsoe import Area

from eda.constants import DAY, HOUR, IS_IMPUTED, LOAD, SUNDAY
from eda.gaps import Gap
from src.pipeline.constants.columns import CODE


def linear(load: pd.Series, hours: slice) -> pd.Series:
    interpolated = load.interpolate(limit_area="inside")
    return interpolated.loc[hours]


def latest_same_day_type(load: pd.Series, day_type: np.ndarray, hour: pd.Index) -> pd.Series:
    same_day_type_and_hour = load.groupby([day_type, hour])
    return same_day_type_and_hour.transform(lambda history: history.ffill().shift())


def day_type_scaled(load: pd.Series, hours: slice, day_type: np.ndarray, hour: pd.Index) -> pd.Series:
    copy = latest_same_day_type(load, day_type, hour)

    day_before = slice(hours.start - DAY, hours.start - HOUR)
    actual_before = load.loc[day_before]
    copy_before = copy.loc[day_before]

    both_known = actual_before.notna() & copy_before.notna()
    level = actual_before[both_known].sum() / copy_before[both_known].sum()

    return copy.loc[hours] * level


def day_types(times: pd.DatetimeIndex, holidays: pd.Series, timezone: str) -> np.ndarray:
    local = times.tz_convert(timezone)
    dates = local.tz_localize(None).normalize()
    return np.where(dates.isin(holidays), SUNDAY, local.dayofweek)


def fill(df: pd.DataFrame, gaps: list[Gap], holidays: pd.Series) -> pd.DataFrame:
    raw = df[LOAD].astype(float)
    load = raw.where(raw > 0)
    timezone = Area[df[CODE].iloc[0]].tz
    day_type = day_types(load.index, holidays, timezone)
    hour = load.index.tz_convert(timezone).hour
    methods = {
        "1-3h": linear,
        "4-23h": partial(day_type_scaled, day_type=day_type, hour=hour),
    }

    for gap in gaps:
        method = methods.get(gap.band)
        if method is None:
            continue

        hours = slice(*gap.period)
        load.loc[hours] = method(load, hours)

    was_empty = raw.fillna(0).le(0)
    is_imputed = was_empty & load.notna()

    return df.assign(**{
        LOAD: load.astype("Float64"),
        IS_IMPUTED: is_imputed.astype(bool),
    })
