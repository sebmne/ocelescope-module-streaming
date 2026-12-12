"""The figures and table numbers of the evaluation section of the paper (`paper/evaluation.tex`).

Reads the stored results of the experiments and writes the figures to `paper/paper_figures/`, the
folder that is copied into the paper. The numbers of the tables are printed.

    uv run --package ocelescope-streaming-evaluation python evaluation/scripts/paper_figures.py

Figures:
    budget-sweep.pdf   F1 of the final model against the memory, relative to the sum of the peaks of
                       the buffers (the same absolute memory for every heuristic), mean over the logs.
    shapley.pdf        The mean contributions of the stream-sized buffers to the loss, per algorithm.
    throughput.pdf     Boxplots of the processing time per event, per algorithm and log, if the
                       processing-time experiment (`throughput.py`, which calls `throughput`) has run.
"""

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from streaming_evaluation.report.plots import COLORS, GRID, MARKERS, TEXT

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "evaluation" / "results"
OUT = ROOT / "paper" / "paper_figures"

ALGORITHMS = ["A_ocpt", "OC-DFG (Liss)", "OCPN (Liss)", "TOTeM (Liss)"]
TITLES = {
    "A_ocpt": r"$A_{\mathit{ocpt}}$ (footprint $F_1$)",
    "OC-DFG (Liss)": r"OC-DFG (structural $F_1$)",
    "OCPN (Liss)": r"OCPN (structural $F_1$)",
    "TOTeM (Liss)": r"TOTeM (structural $F_1$)",
}
SHORT = {"A_ocpt": r"$A_{\mathit{ocpt}}$", "OC-DFG (Liss)": "OC-DFG", "OCPN (Liss)": "OCPN", "TOTeM (Liss)": "TOTeM"}
MEASURE = {
    "A_ocpt": "footprint.control.f1",
    "OC-DFG (Liss)": "structural.f1",
    "OCPN (Liss)": "structural.f1",
    "TOTeM (Liss)": "structural.f1",
}
HEURISTICS = ["FIFO", "LRU", "LFU", "LFU-DA", "Random", "Lifecycle"]
HSTYLE = {h: (COLORS[i], MARKERS[i]) for i, h in enumerate(HEURISTICS)}
LOGS = ["age-of-empires", "angular", "container-logistics", "hinge", "order-management", "procure-to-pay"]
LSTYLE = {log: (COLORS[i], MARKERS[i]) for i, log in enumerate(LOGS)}
BUFFERS = {  # paper name of every stream-sized buffer
    "obj": r"$B_{\mathit{obj}}$",
    "div": r"$B_{\mathit{div}}$",
    "objects": r"$B_{\mathit{obj}}$",
    "arcs": r"$B_{\mathit{arc}}$",
    "event_activity": r"$B_{\mathit{ea}}$",
    "lifespans": r"$B_{\mathit{life}}$",
    "log_cardinality": r"$B_{\mathit{lc}}$",
    "event_cardinality": r"$B_{\mathit{ec}}$",
}
WIDTH = 4.8  # LNCS text width in inches

mpl.rcParams.update(
    {
        "font.size": 7,
        "axes.titlesize": 7.5,
        "axes.labelsize": 7.5,
        "xtick.labelsize": 6.5,
        "ytick.labelsize": 6.5,
        "legend.fontsize": 7,
        "pdf.fonttype": 42,
        "mathtext.fontset": "cm",
        "axes.edgecolor": "#9c9c9c",
        "text.color": TEXT,
        "axes.labelcolor": TEXT,
        "xtick.color": TEXT,
        "ytick.color": TEXT,
    }
)


def _clean(ax: plt.Axes) -> None:
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_axisbelow(True)


def sweep_points(results: pd.DataFrame) -> pd.DataFrame:
    """Per algorithm, log, heuristic and fraction: the mean value over the seeds of the headline
    measure and the memory relative to the sum of the peaks (M_Random, the same for every heuristic)."""
    budgeted = results[results["run"] == "budgeted"]
    frames = []
    for algorithm in ALGORITHMS:
        rows = budgeted[(budgeted["algorithm"] == algorithm) & (budgeted["measure"] == MEASURE[algorithm])]
        frames.append(rows)
    rows = pd.concat(frames)
    # M_Random is the sum of the peaks: random replacement has no private buffers.
    sums = (
        budgeted[budgeted["heuristic"] == "Random"]
        .groupby(["algorithm", "log"])["reference_memory"]
        .first()
        .rename("peaks")
    )
    rows = rows.join(sums, on=["algorithm", "log"])
    rows = rows.assign(absolute=rows["memory"] / rows["peaks"])
    return (
        rows.groupby(["algorithm", "log", "heuristic", "fraction"])
        .agg(value=("value", "mean"), absolute=("absolute", "mean"))
        .reset_index()
    )


def budget_figure(points: pd.DataFrame) -> plt.Figure:
    figure, axes = plt.subplots(2, 2, figsize=(WIDTH, 3.15), sharex=True, sharey=True)
    for ax, algorithm in zip(axes.flat, ALGORITHMS, strict=True):
        data = points[points["algorithm"] == algorithm]
        for heuristic in HEURISTICS:
            curve = data[data["heuristic"] == heuristic].groupby("fraction")[["absolute", "value"]].mean()
            color, marker = HSTYLE[heuristic]
            ax.plot(
                curve["absolute"],
                curve["value"],
                color=color,
                marker=marker,
                markersize=3.2,
                linewidth=1.1,
                markeredgecolor="white",
                markeredgewidth=0.4,
                label=heuristic,
                zorder=3 if heuristic == "Random" else 2,
            )
        ax.set_xscale("log")
        ax.set_ylim(0, 1.03)
        ax.set_title(TITLES[algorithm], color=TEXT)
        ax.grid(which="major", color=GRID, linewidth=0.5)
        _clean(ax)
    figure.supxlabel(r"Memory relative to the sum of the peaks $\Sigma_b\,\pi_b$ (log scale)", fontsize=7.5, y=0.035)
    figure.supylabel(r"$F_1$, mean over the six logs", fontsize=7.5, x=0.02)
    handles = [
        Line2D([], [], color=c, marker=m, markersize=3.5, linewidth=1.1, label=h) for h, (c, m) in HSTYLE.items()
    ]
    figure.legend(handles=handles, loc="upper center", ncol=6, frameon=False, bbox_to_anchor=(0.5, 1.0))
    figure.tight_layout(rect=(0.02, 0.03, 1, 0.94), h_pad=0.8, w_pad=0.6)
    return figure


def budget_tables(points: pd.DataFrame) -> None:
    """Difference of the F1 of every heuristic to FIFO in percentage points.

    Equal capacity: at the same fraction f of the own reference M_H (f < 1), mean over the logs and
    the fractions. Equal memory: Random at the absolute memory f * sum of peaks against FIFO at
    f/2 * M_FIFO, which is the same memory, at the fractions where both were run."""
    print("\n== Table: Delta F1 to FIFO (pp); [better/worse logs, |d|>0.5pp]")
    lines = {}
    for algorithm in ALGORITHMS:
        data = points[(points["algorithm"] == algorithm) & (points["fraction"] < 1)]
        wide = data.pivot_table(index=["log", "fraction"], columns="heuristic", values="value")
        for heuristic in HEURISTICS[1:]:
            diff = wide[heuristic] - wide["FIFO"]
            per_log = diff.groupby("log").mean()
            lines.setdefault(heuristic, []).append(
                (100 * diff.mean(), int((per_log > 0.005).sum()), int((per_log < -0.005).sum()))
            )
        random = data[data["heuristic"] == "Random"].set_index(["log", "fraction"])["value"]
        fifo = data[data["heuristic"] == "FIFO"].copy()
        fifo["fraction"] = (fifo["fraction"] * 2).round(4)
        fifo = fifo.set_index(["log", "fraction"])["value"]
        joined = pd.concat([random.rename("r"), fifo.rename("f")], axis=1, join="inner")
        diff = joined["r"] - joined["f"]
        per_log = diff.groupby("log").mean()
        lines.setdefault("Random (equal memory)", []).append(
            (100 * diff.mean(), int((per_log > 0.005).sum()), int((per_log < -0.005).sum()))
        )
        print(algorithm, "matched fractions for equal memory:", sorted(set(joined.index.get_level_values(1))))
    for heuristic, cells in lines.items():
        print(f"{heuristic:24s} & " + " & ".join(f"${d:+.1f}$ & {b}/{w}" for d, b, w in cells) + r" \\")


def shapley_figure(results: pd.DataFrame, peaks: pd.DataFrame) -> plt.Figure:
    games = results[(results["run"] == "shapley") & results["measure"].str.startswith("shapley.")]
    # Mean over the levels per algorithm, log, heuristic and buffer, then over the heuristics.
    mean = games.groupby(["algorithm", "log", "heuristic", "measure"])["value"].mean().reset_index()
    per_log = mean.groupby(["algorithm", "log", "measure"])["value"].agg(["mean", "min", "max"]).reset_index()
    rows: list[tuple[str, str]] = []
    for algorithm in ALGORITHMS:
        buffers = per_log[per_log["algorithm"] == algorithm].groupby("measure")["mean"].mean().sort_values()
        rows += [(algorithm, b) for b in buffers.index[::-1]]
    figure, ax = plt.subplots(figsize=(WIDTH, 0.235 * len(rows) + 0.75))
    labels = []
    y = len(rows) - 1
    positions = {}
    for algorithm, buffer in rows:
        positions[(algorithm, buffer)] = y
        name = buffer.removeprefix("shapley.")
        share = peaks.loc[(algorithm, name)] if (algorithm, name) in peaks.index else np.nan
        labels.append((y, f"{SHORT[algorithm]}: {BUFFERS[name]} ({share:.0%})"))
        y -= 1
    for (algorithm, buffer), y in positions.items():
        data = per_log[(per_log["algorithm"] == algorithm) & (per_log["measure"] == buffer)]
        offsets = np.linspace(-0.22, 0.22, len(LOGS))
        for offset, log in zip(offsets, LOGS, strict=True):
            point = data[data["log"] == log]
            if point.empty:
                continue
            color, marker = LSTYLE[log]
            low, mid, high = float(point["min"].iloc[0]), float(point["mean"].iloc[0]), float(point["max"].iloc[0])
            ax.plot([low, high], [y + offset] * 2, color=color, linewidth=0.7, alpha=0.6, zorder=2)
            ax.scatter(mid, y + offset, color=color, marker=marker, s=13, linewidths=0.4, edgecolors="white", zorder=3)
        overall = float(data["mean"].mean())
        ax.plot([overall, overall], [y - 0.36, y + 0.36], color=TEXT, linewidth=1.4, zorder=4)
    for boundary in np.cumsum([sum(1 for a, _ in rows if a == alg) for alg in ALGORITHMS])[:-1]:
        ax.axhline(len(rows) - boundary - 0.5, color="#9c9c9c", linewidth=0.5)
    ax.axvline(0, color="#9c9c9c", linewidth=0.7, zorder=1)
    ax.set_yticks([y for y, _ in labels], [label for _, label in labels])
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel(r"Mean contribution $\bar\varphi_b$ to the loss of $F_1$", fontsize=7.5)
    ax.grid(axis="x", color=GRID, linewidth=0.5)
    _clean(ax)
    handles = [
        Line2D([], [], color=c, marker=m, linestyle="", markersize=3.8, label=log) for log, (c, m) in LSTYLE.items()
    ]
    handles.append(Line2D([], [], color=TEXT, linewidth=1.4, label="mean"))
    figure.legend(
        handles=handles,
        loc="upper center",
        ncol=7,
        frameon=False,
        fontsize=6.3,
        columnspacing=0.9,
        handletextpad=0.2,
        bbox_to_anchor=(0.5, 1.0),
    )
    figure.tight_layout(rect=(0, 0, 1, 1 - 0.22 / figure.get_figheight()))
    return figure


def stream_sized_shares(sweep: pd.DataFrame) -> pd.Series:
    """Share of every stream-sized buffer in the sum of the peaks of the stream-sized buffers,
    mean over the logs."""
    stream_sized = {
        "A_ocpt": ["obj", "div"],
        "OC-DFG (Liss)": ["objects", "arcs"],
        "OCPN (Liss)": ["objects", "arcs", "event_activity"],
        "TOTeM (Liss)": ["lifespans", "log_cardinality", "event_cardinality"],
    }
    unbounded = sweep[(sweep["run"] == "unbounded") & sweep["measure"].str.startswith("peak.")]
    unbounded = unbounded.drop_duplicates(["algorithm", "log", "measure"])
    shares = {}
    for algorithm, buffers in stream_sized.items():
        rows = unbounded[unbounded["algorithm"] == algorithm].pivot_table(
            index="log", columns="measure", values="value"
        )
        rows = rows[[f"peak.{b}" for b in buffers]]
        share = rows.div(rows.sum(axis=1), axis=0).mean()
        for buffer in buffers:
            shares[(algorithm, buffer)] = share[f"peak.{buffer}"]
    print("\n== Share of the stream-sized peaks (mean over logs)")
    for key, value in shares.items():
        print(key, f"{value:.1%}")
    return pd.Series(shares)


def shapley_tables(results: pd.DataFrame) -> None:
    games = results[results["run"] == "shapley"]
    mean = games.groupby(["algorithm", "log", "heuristic", "measure"])["value"].mean().reset_index()
    summary = mean.groupby(["algorithm", "measure"])["value"].agg(["mean", "min", "max"])
    print("\n== Shapley: mean over levels, logs and heuristics")
    print(summary.round(3).to_string())
    by_heuristic = mean[mean["measure"].str.startswith("shapley.")].pivot_table(
        index=["algorithm", "measure"], columns="heuristic", values="value"
    )
    print(by_heuristic.round(3).to_string())


LOG_TITLES = {
    "age-of-empires": "Age of Empires",
    "angular": "Angular",
    "container-logistics": "Container Log.",
    "hinge": "Hinge",
    "order-management": "Order Mgmt.",
    "procure-to-pay": "Procure-to-Pay",
}
CONFIGURATIONS = ["Unbounded", *HEURISTICS]
CSTYLE = {"Unbounded": "#9c9c9c"} | {h: c for h, (c, _) in HSTYLE.items()}


def throughput_figure(runs: pd.DataFrame) -> plt.Figure:
    """One panel per algorithm (row) and log (column) with a Tukey boxplot of the time per event of
    every configuration; outliers are not drawn, the dot is the mean."""
    logs = [log for log in LOGS if log in set(runs["log"])]
    algorithms = [a for a in ALGORITHMS if a in set(runs["algorithm"])]
    figure, axes = plt.subplots(
        len(algorithms), len(logs), figsize=(WIDTH, 0.8 * len(algorithms) + 0.45), sharey="row", squeeze=False
    )
    for i, algorithm in enumerate(algorithms):
        for j, log in enumerate(logs):
            ax = axes[i, j]
            data = runs[(runs["algorithm"] == algorithm) & (runs["log"] == log)].set_index("heuristic")
            names = [c for c in CONFIGURATIONS if c in data.index]
            stats = [
                {
                    "med": data.at[c, "median_us"],
                    "q1": data.at[c, "q1_us"],
                    "q3": data.at[c, "q3_us"],
                    "whislo": data.at[c, "whislo_us"],
                    "whishi": data.at[c, "whishi_us"],
                    "mean": data.at[c, "mean_us"],
                    "label": c,
                }
                for c in names
            ]
            boxes = ax.bxp(
                stats,
                positions=range(len(stats)),
                widths=0.7,
                showfliers=False,
                showmeans=True,
                patch_artist=True,
                boxprops={"linewidth": 0},
                whiskerprops={"linewidth": 0.6, "color": TEXT},
                capprops={"linewidth": 0},
                medianprops={"linewidth": 0.9, "color": TEXT},
                meanprops={
                    "marker": "o",
                    "markersize": 2.2,
                    "markerfacecolor": "white",
                    "markeredgecolor": TEXT,
                    "markeredgewidth": 0.4,
                },
            )
            for patch, name in zip(boxes["boxes"], names, strict=True):
                patch.set_facecolor(CSTYLE[name])
            ax.set_yscale("log")
            ax.set_xticks([])
            ax.set_xlim(-0.7, len(CONFIGURATIONS) - 0.3)
            ax.grid(axis="y", which="major", color=GRID, linewidth=0.5)
            ax.tick_params(axis="y", which="minor", left=False)
            _clean(ax)
            if i == 0:
                ax.set_title(LOG_TITLES.get(log, log), fontsize=6.8)
            if j == 0:
                ax.set_ylabel(SHORT[algorithm], fontsize=7)
    figure.supylabel(r"Time per event in $\mu$s (log scale)", fontsize=7.5, x=0.01)
    handles = [Patch(facecolor=CSTYLE[c], label="unbounded" if c == "Unbounded" else c) for c in CONFIGURATIONS]
    figure.legend(
        handles=handles,
        loc="upper center",
        ncol=len(handles),
        frameon=False,
        fontsize=6.5,
        handlelength=1.2,
        columnspacing=1.0,
        bbox_to_anchor=(0.5, 1.0),
    )
    figure.tight_layout(rect=(0.02, 0, 1, 1 - 0.2 / figure.get_figheight()), h_pad=0.5, w_pad=0.3)
    return figure


def throughput_tables(runs: pd.DataFrame) -> None:
    """Mean and 99th percentile of the time per event relative to FIFO, geometric mean over the logs."""
    print("\n== Processing time per event relative to FIFO (geometric mean over the logs)")
    for column in ("mean_us", "median_us", "p99_us"):
        wide = runs.pivot_table(index=["algorithm", "log"], columns="heuristic", values=column)
        ratio = np.log(wide.div(wide["FIFO"], axis=0)).groupby("algorithm").mean().map(np.exp)
        print(f"-- {column}")
        print(ratio[[c for c in CONFIGURATIONS if c in ratio.columns]].round(2).to_string())


def throughput(path: Path = RESULTS / "throughput" / "runs.csv") -> None:
    """Writes throughput.pdf (and a png preview) from the runs of the processing-time experiment."""
    OUT.mkdir(parents=True, exist_ok=True)
    runs = pd.read_csv(path)
    for suffix, options in (("pdf", {}), ("png", {"dpi": 200})):
        throughput_figure(runs).savefig(OUT / f"throughput.{suffix}", bbox_inches="tight", pad_inches=0.02, **options)
    plt.close("all")
    throughput_tables(runs)
    print(f"wrote {OUT / 'throughput.pdf'}")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sweep = pd.read_csv(RESULTS / "budget_sweep" / "results.csv")
    points = sweep_points(sweep)
    budget_figure(points).savefig(OUT / "budget-sweep.pdf", bbox_inches="tight", pad_inches=0.02)
    budget_figure(points).savefig(OUT / "budget-sweep.png", dpi=200, bbox_inches="tight", pad_inches=0.02)
    budget_tables(points)

    shapley = pd.read_csv(RESULTS / "shapley" / "results.csv")
    shares = stream_sized_shares(sweep)
    shapley_figure(shapley, shares).savefig(OUT / "shapley.pdf", bbox_inches="tight", pad_inches=0.02)
    shapley_figure(shapley, shares).savefig(OUT / "shapley.png", dpi=200, bbox_inches="tight", pad_inches=0.02)
    shapley_tables(shapley)
    plt.close("all")

    if (RESULTS / "throughput" / "runs.csv").exists():
        throughput()


if __name__ == "__main__":
    main()
