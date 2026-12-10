"""The report of an experiment: `report.md` with its figures as PNG and PDF, and `results.csv`.

It is made from the results table (and the timings, if the experiment has them) alone, so it can be
remade without running anything.
`results.csv` is the whole table (one row per run and measure, every precision and recall
included) for analyses and figures of one's own, e.g. with polars.
"""

import re
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from streaming_evaluation.report.plots import (
    curves,
    heuristic_styles,
    label,
    log_styles,
    save,
    shapley_figure,
    sweep_figure,
    timing_figure,
)
from streaming_evaluation.results import read_timings
from streaming_evaluation.targets import target_for

THRESHOLD = 0.95
"""The value of a measure that counts as reached in the summary tables."""

TABLE_FRACTIONS = (0.1, 0.01, 0.005)
"""The budget fractions f of the precision and recall tables; all fractions of the experiment if
it has none of them."""

RECALL = {"structural": "recall", "footprint.control": "fitness", "footprint.multiplicity": "fitness"}
"""The name of the recall of every F1 measure (by its prefix); the footprint calls it fitness."""


def make_report(frame: pd.DataFrame, folder: Path) -> Path:
    """Writes `report.md`, `figures/` and `results.csv` into the folder and returns the path of the
    report."""
    frame.to_csv(folder / "results.csv", index=False)
    styles = log_styles(list(frame["log"]))
    by_heuristic = heuristic_styles(list(pd.unique(frame["heuristic"])))
    lines = [f"# Evaluation: {', '.join(pd.unique(frame['experiment']))}", "", *_overview(frame)]
    lines += _reference_memory(frame)
    for algorithm, rows in frame.groupby("algorithm", sort=False):
        key = str(rows["algorithm_key"].iloc[0])
        headline = [m for m in target_for(key).headline if m in set(rows["measure"])]
        lines += [f"## {algorithm} ({rows['model'].iloc[0]})", ""]
        lines += _unbounded(rows, headline)
        lines += _unbounded_precision_recall(rows, headline)
        if (rows["run"] == "shapley").any():
            lines += _beeswarm(rows, str(algorithm), styles, folder)
            lines += _mean_interactions(rows)
            lines += _shapley(rows, headline[0])
            continue
        for measure in headline:
            measured = rows[rows["measure"] == measure]
            name = f"{_slug(str(algorithm))}-{_slug(measure)}"
            save(sweep_figure(measured, measure, styles), folder / "figures" / name)
            save(sweep_figure(measured, measure, by_heuristic, "log"), folder / "figures" / f"{name}-by-log")
            lines += [
                f"### {label(measure)}",
                "",
                "Per log, one line per heuristic:",
                "",
                f"![{label(measure)} of {algorithm} per log](figures/{name}-by-log.png)",
                "",
                f"PDF: [figures/{name}-by-log.pdf](figures/{name}-by-log.pdf)",
                "",
                "Per heuristic, one line per log:",
                "",
                f"![{label(measure)} of {algorithm} per heuristic](figures/{name}.png)",
                "",
                f"PDF: [figures/{name}.pdf](figures/{name}.pdf)",
                "",
                *_reached(measured, measure),
                *_precision_recall(rows, measure),
            ]
    lines += _timings(read_timings(folder), frame, by_heuristic, folder)
    path = folder / "report.md"
    path.write_text("\n".join(lines))
    return path


def _reference_memory(frame: pd.DataFrame) -> list[str]:
    """M_H of every heuristic, per algorithm and log: the memory it needs to hold every peak."""
    budgeted = frame[frame["run"] == "budgeted"]
    if budgeted.empty:
        return []
    needs = budgeted.groupby(["algorithm", "log", "heuristic"], sort=False)["reference_memory"].first()
    unbounded = frame[frame["run"] == "unbounded"].groupby(["algorithm", "log"], sort=False)["reference_memory"].first()
    heuristics = list(pd.unique(budgeted["heuristic"]))
    keys = list(dict.fromkeys((str(a), str(log)) for a, log, _ in needs.index))
    body = [
        [
            algorithm,
            log,
            f"{unbounded.get((algorithm, log), float('nan')):.0f}",
            *(f"{needs[(algorithm, log, h)]:.0f}" if (algorithm, log, h) in needs.index else "–" for h in heuristics),
        ]
        for algorithm, log in sorted(keys)
    ]
    return [
        "## Memory needed by each heuristic",
        "",
        "M_H is the memory heuristic H needs to hold the peak of every buffer of the unbounded run: the capacities "
        "plus the private buffers of H (and of the fallback, for buffers H cannot serve). Σ peaks is the capacity "
        "alone, which is what random replacement needs. Every budgeted run of H has the memory f · M_H.",
        "",
        *_table(["Algorithm", "Log", "Σ peaks", *(f"M_H {h}" for h in heuristics)], body),
        "",
    ]


def _timings(
    timings: pd.DataFrame | None, frame: pd.DataFrame, styles: dict[str, tuple[str, str]], folder: Path
) -> list[str]:
    """The boxplots of the processing time per event, per algorithm, log and heuristic."""
    if timings is None or timings.empty:
        return []
    algorithms = [a for a in pd.unique(frame["algorithm"]) if a in set(timings["algorithm"])]
    save(timing_figure(timings, algorithms, styles), folder / "figures" / "time-per-event")
    return [
        "## Processing time per event",
        "",
        "![Processing time per event](figures/time-per-event.png)",
        "",
        "PDF: [figures/time-per-event.pdf](figures/time-per-event.pdf)",
        "",
        "The time of upd for every event of every budgeted run (all fractions f and seeds pooled), timed in a "
        "repetition of the run without monitors. Boxes span the quartiles with the median; whiskers reach the "
        "5th and 95th percentiles. Times are kept in bins about 4.7 % wide, so the quantiles are exact to that "
        "width. Other stream items (object changes) are not timed.",
        "",
    ]


def _overview(frame: pd.DataFrame) -> list[str]:
    fractions = ", ".join(f"{f:g}" for f in sorted(frame["fraction"].dropna().unique()))
    lines = [
        f"Generated {datetime.now(UTC):%Y-%m-%d %H:%M} UTC from commit(s) {', '.join(pd.unique(frame['commit']))}.",
        "",
        f"- Logs: {', '.join(sorted(pd.unique(frame['log'])))}",
        f"- Heuristics: {', '.join(pd.unique(frame['heuristic']))}",
    ]
    if (frame["run"] == "shapley").any():
        return [
            *lines,
            f"- Levels f: {fractions}",
            "",
            "In the loss game at the level f, every bounded stream-sized buffer keeps max(1, ⌊f · peak⌋) entries, "
            "relative to its own peak in the unbounded run; all other buffers never evict.",
            "",
        ]
    return [
        *lines,
        f"- Budget fractions f: {fractions}",
        "",
        "Each budgeted run of a heuristic H has the memory f · M_H, where M_H is the memory H needs to hold "
        "the peak of every buffer of the unbounded run (see the table below). Plots show the memory the run "
        "actually had relative to M_H; the dashed line marks M_H, at which nothing is evicted.",
        "",
    ]


def _unbounded(rows: pd.DataFrame, headline: list[str]) -> list[str]:
    """The unbounded run against the offline model: the error of the algorithm by design."""
    unbounded = rows[rows["run"] == "unbounded"].drop_duplicates(["log", "measure"])
    if unbounded.empty:
        return []
    values = {
        (str(log), str(measure)): float(value)
        for log, measure, value in zip(unbounded["log"], unbounded["measure"], unbounded["value"], strict=True)
    }
    memory = {str(log): int(m) for log, m in zip(unbounded["log"], unbounded["reference_memory"], strict=True)}
    peaks = sorted({measure for _, measure in values if measure.startswith("peak.")})
    header = ["Log", "Σ peaks", *(label(m) for m in headline), *(f"peak {m.removeprefix('peak.')}" for m in peaks)]
    body = [
        [
            log,
            str(memory[log]),
            *(_number(values.get((log, m), float("nan"))) for m in headline),
            *(f"{values.get((log, m), 0):.0f}" for m in peaks),
        ]
        for log in sorted(memory)
    ]
    return ["Unbounded run against the offline model:", "", *_table(header, body), ""]


def precision_recall(measure: str) -> tuple[str, str] | None:
    """The precision and recall measures of an F1 measure, or None if it is no F1."""
    prefix = measure.removesuffix(".f1")
    if prefix == measure or prefix not in RECALL:
        return None
    return f"{prefix}.precision", f"{prefix}.{RECALL[prefix]}"


def _unbounded_precision_recall(rows: pd.DataFrame, headline: list[str]) -> list[str]:
    """Precision and recall of the unbounded run against the offline model, as Liss et al. and
    Löseke report them."""
    unbounded = rows[rows["run"] == "unbounded"].drop_duplicates(["log", "measure"])
    pairs = [pair for m in headline if (pair := precision_recall(m)) is not None]
    if unbounded.empty or not pairs:
        return []
    values = unbounded.set_index(["log", "measure"])["value"]
    header = ["Log", *(label(m) for pair in pairs for m in pair)]
    body = [
        [str(log), *(_number(values.get((log, m), float("nan"))) for pair in pairs for m in pair)]
        for log in sorted(pd.unique(unbounded["log"]))
    ]
    return ["Precision and recall of the unbounded run against the offline model:", "", *_table(header, body), ""]


def _precision_recall(rows: pd.DataFrame, measure: str) -> list[str]:
    """Precision and recall of the budgeted runs at the fractions of the tables, per heuristic and
    log; the mean over the seeds of a randomized heuristic."""
    pair = precision_recall(measure)
    budgeted = rows[rows["run"] == "budgeted"]
    if pair is None or budgeted.empty:
        return []
    available = sorted(budgeted["fraction"].dropna().unique(), reverse=True)
    fractions = [f for f in available if any(abs(f - t) < 1e-12 for t in TABLE_FRACTIONS)] or available
    chosen = budgeted[budgeted["measure"].isin(pair) & budgeted["fraction"].isin(fractions)]
    means = chosen.groupby(["heuristic", "log", "fraction", "measure"], sort=False)["value"].mean()
    precision, recall = pair
    header = ["Heuristic", "Log", *(f"f = {f:g}" for f in fractions)]
    body = [
        [
            str(heuristic),
            str(log),
            *(
                f"{_number(means.get((heuristic, log, f, precision), float('nan')))} / "
                f"{_number(means.get((heuristic, log, f, recall), float('nan')))}"
                for f in fractions
            ),
        ]
        for heuristic in pd.unique(chosen["heuristic"])
        for log in sorted(pd.unique(chosen["log"]))
    ]
    caption = (
        f"{label(precision)} / {label(recall)} of the budgeted runs at the budget f · M_H "
        "(mean over the seeds of a randomized heuristic):"
    )
    return [caption, "", *_table(header, body), ""]


def mean_contributions(games: pd.DataFrame) -> pd.DataFrame:
    """The mean contributions of the buffers (paper, Definition "Mean Loss Game"): per heuristic,
    log and measure, the mean over the levels F of the experiment. By the linearity of the Shapley
    value, the mean of the `shapley.<buffer>` rows is the Shapley value of the mean loss over F; the
    mean of the `interaction.<a>.<b>` rows is the mean interaction.

    Args:
        games: Rows of the games (run "shapley"), e.g. those of the measures `shapley.<buffer>`.

    Returns:
        The rows with `value` the mean, one per heuristic, log and measure, for the heuristics and
        logs whose games cover every level of F.
    """
    fractions = games["fraction"].nunique()
    keys = ["heuristic", "log", "measure"]
    grouped = games.groupby(keys, sort=False)
    means = grouped["value"].mean().where(grouped["fraction"].nunique() == fractions).dropna()
    return means.reset_index()


def _beeswarm(rows: pd.DataFrame, algorithm: str, styles: dict[str, tuple[str, str]], folder: Path) -> list[str]:
    """The figure of the mean contributions of the stream-sized buffers over the levels."""
    games = rows[(rows["run"] == "shapley") & rows["measure"].str.startswith("shapley.")]
    if games.empty:
        return []
    fractions = ", ".join(f"{f:g}" for f in sorted(games["fraction"].dropna().unique()))
    name = f"{_slug(algorithm)}-shapley"
    save(shapley_figure(mean_contributions(games), styles), folder / "figures" / name)
    return [
        f"### Mean contributions of the buffers over f ∈ {{{fractions}}}",
        "",
        f"![Mean contributions of the buffers of {algorithm}](figures/{name}.png)",
        "",
        f"PDF: [figures/{name}.pdf](figures/{name}.pdf)",
        "",
        "The Shapley values of the mean loss over the levels, i.e., the mean of the contributions at the single "
        "levels; for a heuristic and log, they add up to the mean loss when all stream-sized buffers are bounded. "
        "One dot per heuristic and log; buffers ordered by their mean absolute contribution. A value below 0 means "
        "that bounding the buffer lowers the loss caused by bounding others.",
        "",
    ]


def _pairs(measures: Iterable[object]) -> list[str]:
    """The `interaction.<a>.<b>` measures, in order."""
    return sorted({str(m) for m in measures if str(m).startswith("interaction.")})


def _pair_label(measure: str) -> str:
    a, b = measure.removeprefix("interaction.").split(".")
    return f"{a} × {b}"


def _mean_interactions(rows: pd.DataFrame) -> list[str]:
    """The mean interaction of every pair of players over the levels, per heuristic and log."""
    games = rows[(rows["run"] == "shapley") & rows["measure"].str.startswith("interaction.")]
    if games.empty:
        return []
    means = mean_contributions(games).set_index(["heuristic", "log", "measure"])["value"]
    pairs = _pairs(games["measure"])
    keys = list(dict.fromkeys((str(h), str(log)) for h, log, _ in means.index))
    body = [[h, log, *(_number(means.get((h, log, m), float("nan"))) for m in pairs)] for h, log in keys]
    return [
        "Mean interaction Ī(a, b) over the levels, with I(a, b) = L({a, b}) − L({a}) − L({b}): above 0, bounding "
        "both buffers costs more than the sum of bounding each; below 0, the losses overlap or one bound mitigates "
        "the other.",
        "",
        *_table(["Heuristic", "Log", *(_pair_label(m) for m in pairs)], body),
        "",
    ]


def _shapley(rows: pd.DataFrame, quality: str) -> list[str]:
    """Per level, the loss when all players are bounded, the contribution of every player to it, and
    the interaction of every pair."""
    games = rows[rows["run"] == "shapley"]
    buffers = sorted({m.split(".", 1)[1] for m in games["measure"] if m.startswith("shapley.")})
    pairs = _pairs(games["measure"])
    lines = [
        f"Per level f: the loss L(N) of {label(quality)} when all stream-sized buffers are bounded, the contribution "
        "(Shapley value) of every buffer to it, which add up to L(N), and the interaction I(a, b) of every pair.",
        "",
    ]
    for level, at in games.groupby("fraction", sort=True):
        values = {
            (str(h), str(log), str(m)): float(v)
            for h, log, m, v in zip(at["heuristic"], at["log"], at["measure"], at["value"], strict=True)
        }
        keys = list(dict.fromkeys(zip(at["heuristic"].astype(str), at["log"].astype(str), strict=True)))
        header = ["Heuristic", "Log", "L(N)", *buffers, *(f"I({_pair_label(m)})" for m in pairs)]
        body = [
            [
                h,
                log,
                _number(values.get((h, log, "loss"), float("nan"))),
                *(_number(values.get((h, log, f"shapley.{b}"), float("nan"))) for b in buffers),
                *(_number(values.get((h, log, m), float("nan"))) for m in pairs),
            ]
            for h, log in keys
        ]
        lines += [f"### f = {level:g}", "", *_table(header, body), ""]
    return lines


def _reached(rows: pd.DataFrame, measure: str) -> list[str]:
    """The smallest memory fraction at which the mean of the measure reaches the threshold."""
    data = curves(rows)
    logs = sorted(pd.unique(data["log"]))
    body = []
    for heuristic in pd.unique(data["heuristic"]):
        cells = [str(heuristic)]
        for log in logs:
            curve = data[(data["heuristic"] == heuristic) & (data["log"] == log)]
            reached = curve[curve["y"] >= THRESHOLD]["x"]
            cells.append(f"{reached.min():.3g}" if not reached.empty else "–")
        body.append(cells)
    caption = f"Smallest memory relative to M_H with {label(measure)} ≥ {THRESHOLD}:"
    return [caption, "", *_table(["Heuristic", *logs], body), ""]


def _table(header: list[str], body: list[list[str]]) -> list[str]:
    return [
        "| " + " | ".join(header) + " |",
        "|" + "|".join("---" for _ in header) + "|",
        *("| " + " | ".join(row) + " |" for row in body),
    ]


def _number(value: float) -> str:
    return "–" if pd.isna(value) else f"{value:.3f}"


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


__all__ = ["make_report", "mean_contributions"]
