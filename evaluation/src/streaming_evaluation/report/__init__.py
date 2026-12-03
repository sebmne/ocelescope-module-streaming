"""The report of an experiment: `report.md` with its figures as PNG and PDF.

It is made from the results table alone, so it can be remade without running anything.
"""

import re
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from streaming_evaluation.report.plots import curves, label, log_styles, save, sweep_figure
from streaming_evaluation.targets import target_for

THRESHOLD = 0.95
"""The value of a measure that counts as reached in the summary tables."""


def make_report(frame: pd.DataFrame, folder: Path) -> Path:
    """Writes `report.md` and `figures/` into the folder and returns the path of the report."""
    styles = log_styles(list(frame["log"]))
    lines = [f"# Evaluation: {', '.join(pd.unique(frame['experiment']))}", "", *_overview(frame)]
    for algorithm, rows in frame.groupby("algorithm", sort=False):
        key = str(rows["algorithm_key"].iloc[0])
        headline = [m for m in target_for(key).headline if m in set(rows["measure"])]
        lines += [f"## {algorithm} ({rows['model'].iloc[0]})", ""]
        lines += _unbounded(rows, headline)
        for measure in headline:
            measured = rows[rows["measure"] == measure]
            name = f"{_slug(str(algorithm))}-{_slug(measure)}"
            save(sweep_figure(measured, measure, styles), folder / "figures" / name)
            lines += [
                f"### {label(measure)}",
                "",
                f"![{label(measure)} of {algorithm}](figures/{name}.png)",
                "",
                f"PDF: [figures/{name}.pdf](figures/{name}.pdf)",
                "",
                *_reached(measured, measure),
            ]
    path = folder / "report.md"
    path.write_text("\n".join(lines))
    return path


def _overview(frame: pd.DataFrame) -> list[str]:
    fractions = sorted(frame["fraction"].dropna().unique())
    return [
        f"Generated {datetime.now(UTC):%Y-%m-%d %H:%M} UTC from commit(s) {', '.join(pd.unique(frame['commit']))}.",
        "",
        f"- Logs: {', '.join(sorted(pd.unique(frame['log'])))}",
        f"- Heuristics: {', '.join(pd.unique(frame['heuristic']))}",
        f"- Budget fractions f: {', '.join(f'{f:g}' for f in fractions)}",
        "",
        "Each budgeted run has the memory f · M_100, where M_100 is the sum of the buffer peaks of the "
        "unbounded run. Plots show the memory the run actually had relative to M_100; the dashed line "
        "marks M_100.",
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
    header = ["Log", "M_100", *(label(m) for m in headline), *(f"peak {m.removeprefix('peak.')}" for m in peaks)]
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
    caption = f"Smallest memory relative to M_100 with {label(measure)} ≥ {THRESHOLD}:"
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


__all__ = ["make_report"]
