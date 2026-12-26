import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.container import BarContainer
from matplotlib.figure import Figure

def ax_properties(ax: plt.Axes, bars: BarContainer, values: pd.Series, title: str) -> None:
    ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=8)
    ax.set_title(title, loc="left")
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.set(xticks=[], ylim=(-0.6, len(values) - 0.4))

def bar_chart(values: pd.Series, title: str, labels: dict[str, str]) -> Figure | None:
    values = values[values.round(2) > 0].sort_values(kind="stable").rename(index=labels)
    if values.empty:
        return None

    fig, ax = plt.subplots(figsize=(8, 0.28 * len(values) + 1), layout="constrained")
    bars = ax.barh(values.index, values, color="#2a78d6", height=0.7)
    ax_properties(ax, bars, values, title)
    plt.close(fig)
    return fig
