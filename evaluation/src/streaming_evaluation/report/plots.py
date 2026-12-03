"""Figures: for each algorithm and measure, one panel per heuristic with one line per log.

The x-axis is the memory a run actually had relative to M_100 (log scale), so the logs share it.
Randomized heuristics show the mean over their seeds and a band from the minimum to the maximum.
Logs keep their color and marker in every figure; the marker makes them distinguishable without
color, e.g. in print.
"""

from collections.abc import Sequence
from math import ceil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

COLORS = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")
"""The categorical palette, in its fixed order (validated for color-vision deficiencies)."""

MARKERS = ("o", "s", "^", "D", "v", "P", "X", "*")

TEXT, GRID = "#191919", "#e0e0e0"

LABELS = {
    "structural.f1": "Structural F1",
    "structural.precision": "Structural precision",
    "structural.recall": "Structural recall",
    "footprint.control.f1": "Footprint F1 (control flow)",
    "footprint.multiplicity.f1": "Footprint F1 (multiplicity)",
}


def label(measure: str) -> str:
    return LABELS.get(measure, measure)


Style = tuple[str, str]
"""A color and a marker."""


def log_styles(logs: Sequence[str]) -> dict[str, Style]:
    """A fixed style per log, in the order of the sorted keys.

    Raises:
        ValueError: For more logs than the palette has colors; split them over several reports.
    """
    keys = sorted(set(logs))
    if len(keys) > len(COLORS):
        raise ValueError(f"At most {len(COLORS)} logs fit into one figure, not {len(keys)}")
    return {key: (COLORS[index], MARKERS[index]) for index, key in enumerate(keys)}


def curves(frame: pd.DataFrame) -> pd.DataFrame:
    """The budgeted runs of one measure aggregated over seeds: per heuristic, log and fraction,
    the memory fraction `x` and the mean `y`, minimum `low` and maximum `high` of the value."""
    budgeted = frame[frame["run"] == "budgeted"]
    grouped = budgeted.groupby(["heuristic", "log", "fraction"], sort=False)
    return grouped.agg(
        x=("memory_fraction", "mean"), y=("value", "mean"), low=("value", "min"), high=("value", "max")
    ).reset_index()


def sweep_figure(frame: pd.DataFrame, measure: str, styles: dict[str, Style]) -> Figure:
    """The figure of one measure of one algorithm.

    Args:
        frame: The rows of the algorithm and the measure.
        measure: The measure, for the axis label.
        styles: The style of every log.
    """
    data = curves(frame)
    heuristics = list(pd.unique(frame["heuristic"]))
    columns = min(len(heuristics), 3)
    rows = ceil(len(heuristics) / columns)
    figure, axes = plt.subplots(
        rows, columns, sharex=True, sharey=True, squeeze=False, figsize=(3.3 * columns, 2.6 * rows + 0.6)
    )
    for index, heuristic in enumerate(heuristics):
        ax = axes[index // columns][index % columns]
        for log, curve in data[data["heuristic"] == heuristic].groupby("log", sort=True):
            curve = curve.sort_values("x")
            color, marker = styles[str(log)]
            if (curve["high"] > curve["low"]).any():
                ax.fill_between(curve["x"], curve["low"], curve["high"], color=color, alpha=0.15, linewidth=0)
            ax.plot(curve["x"], curve["y"], color=color, marker=marker, markersize=4, linewidth=1.5, label=str(log))
        ax.axvline(1.0, color="#9c9c9c", linewidth=0.8, linestyle="--")
        ax.set_title(heuristic, fontsize=10, color=TEXT)
        _style_axes(ax)
    for index in range(len(heuristics), rows * columns):
        axes[index // columns][index % columns].set_visible(False)
    figure.supxlabel("Memory relative to $M_{100}$", fontsize=10, color=TEXT)
    figure.supylabel(label(measure), fontsize=10, color=TEXT)
    handles = [
        Line2D([], [], color=color, marker=marker, markersize=4, linewidth=1.5, label=log)
        for log, (color, marker) in styles.items()
        if log in set(frame["log"])
    ]
    # Above the panels, so that it never meets the axis label below them.
    legend_rows = ceil(len(handles) / 4)
    top = 1 - (0.05 + 0.03 * legend_rows) / rows
    figure.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.5, 1),
        ncol=min(len(handles), 4),
        frameon=False,
        fontsize=9,
    )
    figure.tight_layout(rect=(0, 0, 1, top))
    return figure


def _style_axes(ax: Axes) -> None:
    ax.set_xscale("log")
    ax.set_ylim(0, 1.03)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#9c9c9c")
    ax.tick_params(colors=TEXT, labelsize=8)


def save(figure: Figure, path: Path) -> list[Path]:
    """Saves the figure as PNG (for the report) and PDF (for the paper)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    paths = [path.with_suffix(".png"), path.with_suffix(".pdf")]
    figure.savefig(paths[0], dpi=200)
    figure.savefig(paths[1])
    plt.close(figure)
    return paths
