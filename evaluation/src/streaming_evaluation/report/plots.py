"""Figures: for each algorithm and measure, one panel per heuristic with one line per log, and one
panel per log with one line per heuristic; and the boxplots of the processing time per event.

The x-axis is the memory a run actually had relative to M_H, the memory the heuristic needs to hold
every peak (log scale), so the logs and heuristics share it. It
runs from the full memory on the left to the smallest budget on the right, so a curve reads as the
quality lost while the memory shrinks.
Randomized heuristics show the mean over their seeds and a band from the minimum to the maximum.
Logs keep their color and marker in every figure, and so do heuristics; the marker makes them
distinguishable without color, e.g. in print.
"""

from collections.abc import Sequence
from math import ceil
from pathlib import Path
from typing import Literal

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from streaming_evaluation.pipeline import bin_center  # noqa: E402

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
    "footprint.control.precision": "Footprint precision (control flow)",
    "footprint.control.fitness": "Footprint fitness (control flow)",
    "footprint.multiplicity.precision": "Footprint precision (multiplicity)",
    "footprint.multiplicity.fitness": "Footprint fitness (multiplicity)",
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


def heuristic_styles(heuristics: Sequence[str]) -> dict[str, Style]:
    """A fixed style per heuristic, in the order of the experiment.

    Raises:
        ValueError: For more heuristics than the palette has colors.
    """
    keys = list(dict.fromkeys(heuristics))
    if len(keys) > len(COLORS):
        raise ValueError(f"At most {len(COLORS)} heuristics fit into one figure, not {len(keys)}")
    return {key: (COLORS[index], MARKERS[index]) for index, key in enumerate(keys)}


def curves(frame: pd.DataFrame) -> pd.DataFrame:
    """The budgeted runs of one measure aggregated over seeds: per heuristic, log and fraction,
    the memory fraction `x` and the mean `y`, minimum `low` and maximum `high` of the value."""
    budgeted = frame[frame["run"] == "budgeted"]
    grouped = budgeted.groupby(["heuristic", "log", "fraction"], sort=False)
    return grouped.agg(
        x=("memory_fraction", "mean"), y=("value", "mean"), low=("value", "min"), high=("value", "max")
    ).reset_index()


def sweep_figure(
    frame: pd.DataFrame, measure: str, styles: dict[str, Style], panels: Literal["heuristic", "log"] = "heuristic"
) -> Figure:
    """The figure of one measure of one algorithm: one panel per heuristic with one line per log,
    or one panel per log with one line per heuristic.

    Args:
        frame: The rows of the algorithm and the measure.
        measure: The measure, for the axis label.
        styles: The style of every line: of every log, or of every heuristic for panels per log.
        panels: What a panel shows.
    """
    lines = "log" if panels == "heuristic" else "heuristic"
    data = curves(frame)
    names = list(pd.unique(frame[panels])) if panels == "heuristic" else sorted(pd.unique(frame[panels]))
    columns = min(len(names), 3)
    rows = ceil(len(names) / columns)
    figure, axes = plt.subplots(
        rows, columns, sharex=True, sharey=True, squeeze=False, figsize=(3.3 * columns, 2.6 * rows + 0.6)
    )
    for index, name in enumerate(names):
        ax = axes[index // columns][index % columns]
        shown = data[data[panels] == name]
        for line in (key for key in styles if key in set(shown[lines])):
            curve = shown[shown[lines] == line].sort_values("x")
            color, marker = styles[line]
            if (curve["high"] > curve["low"]).any():
                ax.fill_between(curve["x"], curve["low"], curve["high"], color=color, alpha=0.15, linewidth=0)
            ax.plot(curve["x"], curve["y"], color=color, marker=marker, markersize=4, linewidth=1.5, label=line)
        ax.axvline(1.0, color="#9c9c9c", linewidth=0.8, linestyle="--")
        ax.set_title(str(name), fontsize=10, color=TEXT)
        _style_axes(ax)
    for index in range(len(names), rows * columns):
        axes[index // columns][index % columns].set_visible(False)
    # The panels share the x-axis, so inverting one inverts all; inverting each would undo it.
    axes[0][0].invert_xaxis()
    figure.supxlabel("Memory relative to $M_H$", fontsize=10, color=TEXT)
    figure.supylabel(label(measure), fontsize=10, color=TEXT)
    handles = [
        Line2D([], [], color=color, marker=marker, markersize=4, linewidth=1.5, label=line)
        for line, (color, marker) in styles.items()
        if line in set(frame[lines])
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


def box_stats(bins: pd.Series, events: pd.Series) -> dict[str, float]:
    """Boxplot statistics of a timing histogram, in microseconds: quartiles, median, and whiskers at
    the 5th and 95th percentiles. A quantile is the center of the bin that holds it."""
    histogram = events.groupby(bins.to_numpy()).sum().sort_index()
    cumulative = histogram.cumsum() / histogram.sum()

    def quantile(q: float) -> float:
        index = int(cumulative.index[cumulative.to_numpy() >= q][0])
        return bin_center(index) / 1000

    return {
        "whislo": quantile(0.05),
        "q1": quantile(0.25),
        "med": quantile(0.5),
        "q3": quantile(0.75),
        "whishi": quantile(0.95),
    }


def timing_figure(timings: pd.DataFrame, algorithms: Sequence[str], styles: dict[str, Style]) -> Figure:
    """Boxplots of the processing time per event: a panel per algorithm, a group per log and a box
    per heuristic, pooling the events of all budgeted runs of the heuristic on the log.

    Args:
        timings: The timing histograms (`results.TIMING_COLUMNS`).
        algorithms: The algorithms, in the order of the panels.
        styles: The style of every heuristic.
    """
    logs = sorted(pd.unique(timings["log"]))
    heuristics = [h for h in styles if h in set(timings["heuristic"])]
    columns = min(len(algorithms), 2)
    rows = ceil(len(algorithms) / columns)
    figure, axes = plt.subplots(rows, columns, squeeze=False, figsize=(5.2 * columns, 3.0 * rows + 0.6))
    width = 0.8 / len(heuristics)
    for index, algorithm in enumerate(algorithms):
        ax = axes[index // columns][index % columns]
        shown = timings[timings["algorithm"] == algorithm]
        for position, log in enumerate(logs):
            for slot, heuristic in enumerate(heuristics):
                cell = shown[(shown["log"] == log) & (shown["heuristic"] == heuristic)]
                if cell.empty:
                    continue
                color, _ = styles[heuristic]
                ax.bxp(
                    [box_stats(cell["bin"], cell["events"])],
                    positions=[position - 0.4 + width * (slot + 0.5)],
                    widths=width * 0.8,
                    showfliers=False,
                    patch_artist=True,
                    boxprops={"facecolor": color, "edgecolor": color, "alpha": 0.85, "linewidth": 0.8},
                    medianprops={"color": "white", "linewidth": 1.4},
                    whiskerprops={"color": color, "linewidth": 1.0},
                    capprops={"color": color, "linewidth": 1.0},
                )
        ax.set_xticks(range(len(logs)), logs)
        ax.set_xlim(-0.5, len(logs) - 0.5)
        ax.set_yscale("log")
        ax.set_title(str(algorithm), fontsize=10, color=TEXT)
        ax.grid(axis="y", which="major", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color("#9c9c9c")
        ax.tick_params(colors=TEXT, labelsize=8)
    for index in range(len(algorithms), rows * columns):
        axes[index // columns][index % columns].set_visible(False)
    figure.supylabel("Processing time per event (µs)", fontsize=10, color=TEXT)
    handles = [Patch(facecolor=styles[h][0], edgecolor=styles[h][0], alpha=0.85, label=h) for h in heuristics]
    legend_rows = ceil(len(handles) / 6)
    figure.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.5, 1),
        ncol=min(len(handles), 6),
        frameon=False,
        fontsize=9,
    )
    figure.tight_layout(rect=(0, 0, 1, 1 - (0.05 + 0.03 * legend_rows) / rows))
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


def swarm_offsets(values: Sequence[float], width: float, step: float) -> list[float]:
    """Vertical offsets that keep dots apart: every value, in ascending order, takes the offset
    nearest to 0 (0, +step, -step, +2 step, ...) that no earlier value closer than `width` holds."""
    offsets = [0.0] * len(values)
    placed: list[tuple[float, float]] = []
    for index in sorted(range(len(values)), key=lambda i: values[i]):
        value = values[index]
        taken = {offset for other, offset in placed if abs(other - value) < width}
        candidate = 0
        while candidate * step in taken:
            candidate = -candidate if candidate > 0 else -candidate + 1
        offsets[index] = candidate * step
        placed.append((value, candidate * step))
    return offsets


def shapley_figure(frame: pd.DataFrame, styles: dict[str, Style]) -> Figure:
    """The beeswarm of the mean contributions of the buffers of one algorithm: a row per buffer,
    the most important (largest mean absolute value) on top, and a dot per heuristic and log.

    Args:
        frame: The mean contributions, one row per heuristic, log and `shapley.<buffer>`.
        styles: The style of every log.
    """
    data = frame.assign(buffer=frame["measure"].str.removeprefix("shapley."))
    order = data.groupby("buffer")["value"].apply(lambda v: v.abs().mean()).sort_values(ascending=False).index
    low, high = float(data["value"].min()), float(data["value"].max())
    span = max(high - low, 1e-9)
    figure, ax = plt.subplots(figsize=(6.4, 0.55 * len(order) + 1.3))
    rows = [data[data["buffer"] == buffer] for buffer in order]
    swarms = [swarm_offsets(list(points["value"]), width=span / 70, step=0.09) for points in rows]
    # Squeeze all swarms alike, so that the highest stack stays within its row.
    highest = max((abs(o) for offsets in swarms for o in offsets), default=0.0)
    scale = 0.42 / highest if highest > 0.42 else 1.0
    for row, (points, offsets) in enumerate(zip(rows, swarms, strict=True)):
        y = [len(order) - 1 - row + scale * offset for offset in offsets]
        for (log, value), position in zip(zip(points["log"], points["value"], strict=True), y, strict=True):
            color, marker = styles[str(log)]
            ax.scatter(value, position, color=color, marker=marker, s=22, linewidths=0.6, edgecolors="white", zorder=3)
    ax.axvline(0, color="#9c9c9c", linewidth=0.8, zorder=1)
    ax.set_yticks(range(len(order)), list(reversed(order)))
    ax.set_ylim(-0.6, len(order) - 0.4)
    ax.set_xlabel("Mean contribution to the loss", fontsize=10, color=TEXT)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#9c9c9c")
    ax.tick_params(colors=TEXT, labelsize=8)
    handles = [
        Line2D([], [], color=color, marker=marker, linestyle="", markersize=5, label=log)
        for log, (color, marker) in styles.items()
        if log in set(frame["log"])
    ]
    figure.legend(handles=handles, loc="upper center", ncol=min(len(handles), 4), frameon=False, fontsize=9)
    figure.tight_layout(rect=(0, 0, 1, 1 - 0.35 / figure.get_figheight()))
    return figure
