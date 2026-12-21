import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure


def bar_chart(values: pd.Series, title: str, labels: dict[str, str]) -> Figure | None:
    # drop what would read 0.00, smallest first so the largest bar ends up on top
    values = values[values.round(2) > 0].sort_values(kind="stable").rename(index=labels)
    if values.empty:
        return None

    fig, ax = plt.subplots(figsize=(8, 0.28 * len(values) + 1), layout="constrained")
    bars = ax.barh(values.index, values, color="#2a78d6", height=0.7)
    ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=8)
    ax.set_title(title, loc="left")
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.set(xticks=[], ylim=(-0.6, len(values) - 0.4))
    plt.close(fig)
    return fig
