"""Results as a tidy table: one row per run and measure.

Each workpiece is stored in its own Parquet file under `runs/`, named after the workpiece and a
key that changes whenever anything that affects its runs changes. A finished workpiece is thus
skipped when an experiment is run again, and a changed one is run anew. `results.parquet` combines
the workpieces of the current experiment for the report.

The processing times of the events of the timed runs are histograms, kept apart from the measures in
`runs/<workpiece>-<key>.timings.parquet` and combined into `timings.parquet` (`TIMING_COLUMNS`).
"""

import hashlib
import json
import re
import subprocess
from collections.abc import Iterable, Sequence
from pathlib import Path

import pandas as pd
from ocelescope_module_streaming.framework import HeuristicConfig

from streaming_evaluation.config import Kind
from streaming_evaluation.pipeline import RunResult, Workpiece
from streaming_evaluation.targets import target_for

COLUMNS = (
    "experiment",
    "log",
    "algorithm",
    "algorithm_key",
    "model",
    "heuristic",
    "heuristic_name",
    "run",
    "coalition",
    "seed",
    "fraction",
    "memory",
    "memory_fraction",
    "reference_memory",
    "capacities",
    "seconds",
    "commit",
    "measure",
    "value",
)
"""The columns of the table. `run` is "unbounded" or "budgeted" for a sweep; a Shapley experiment
has "unbounded", "coalition" (with the bounded buffers in `coalition`, joined by "+") and
"shapley"."""

TIMING_COLUMNS = ("log", "algorithm", "heuristic", "seed", "fraction", "bin", "events")
"""The columns of the timing table: per run, the number of events whose processing time falls into
the bin (`pipeline.timing_bin`)."""


def workpiece_key(
    workpiece: Workpiece,
    fractions: Sequence[float],
    fallback: HeuristicConfig,
    kind: Kind = "sweep",
) -> str:
    """A short hash of everything that determines the runs of a workpiece.

    The budget split is always water-filling; it stays in the hash so that the runs stored when the
    split was a setting keep their keys. The sweep was the only kind before the Shapley values, so it
    is left out of the hash for the same reason. The loss game lowers every stream-sized buffer
    relative to its own peak (`game`); the runs of the earlier game, which split the budget over all
    buffers, have keys without it.
    """
    content = {
        "log": str(workpiece.log.path),
        "algorithm": workpiece.algorithm.model_dump(mode="json"),
        "heuristic": workpiece.heuristic.model_dump(mode="json"),
        "fractions": list(fractions),
        "fallback": fallback.model_dump(mode="json"),
    }
    content["split"] = "water"
    if kind == "sweep":
        # The budget is a fraction of the need of the heuristic (M_H), not of the sum of the peaks,
        # and every budgeted run is timed.
        content["reference"] = "heuristic-need"
        content["timed"] = True
    if kind != "sweep":
        content["kind"] = kind
    if kind == "shapley":
        content["game"] = "own-peak"
    return hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()[:12]


def commit() -> str:
    """The current commit, with "+dirty" if the working tree has changes; "unknown" outside git."""
    try:
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True)
        status = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return head.stdout.strip() + ("+dirty" if status.stdout.strip() else "")


def to_frame(experiment: str, workpiece: Workpiece, results: Iterable[RunResult], revision: str) -> pd.DataFrame:
    """The rows of the runs of a workpiece."""
    model = target_for(workpiece.algorithm.key).name
    rows = [
        {
            "experiment": experiment,
            "log": workpiece.log.key,
            "algorithm": workpiece.algorithm.name,
            "algorithm_key": workpiece.algorithm.key,
            "model": model,
            "heuristic": workpiece.heuristic.title,
            "heuristic_name": workpiece.heuristic.name,
            "run": result.run,
            "coalition": None if result.coalition is None else "+".join(result.coalition),
            "seed": result.seed,
            "fraction": result.fraction,
            "memory": result.memory,
            "memory_fraction": result.memory_fraction,
            "reference_memory": result.reference_memory,
            "capacities": json.dumps(result.capacities, sort_keys=True),
            "seconds": result.seconds,
            "commit": revision,
            "measure": measure,
            "value": float(value),
        }
        for result in results
        for measure, value in result.measures.items()
    ]
    frame = pd.DataFrame(rows, columns=list(COLUMNS))
    return frame.astype({"seed": "Int64", "fraction": "Float64", "memory": "Float64", "memory_fraction": "Float64"})


def timings_frame(workpiece: Workpiece, results: Iterable[RunResult]) -> pd.DataFrame:
    """The timing histograms of the runs of a workpiece."""
    rows = [
        {
            "log": workpiece.log.key,
            "algorithm": workpiece.algorithm.name,
            "heuristic": workpiece.heuristic.title,
            "seed": result.seed,
            "fraction": result.fraction,
            "bin": index,
            "events": count,
        }
        for result in results
        if result.timings is not None
        for index, count in sorted(result.timings.items())
    ]
    frame = pd.DataFrame(rows, columns=list(TIMING_COLUMNS))
    return frame.astype({"seed": "Int64", "fraction": "Float64", "bin": "int64", "events": "int64"})


class ResultStore:
    """The results of an experiment in a folder."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.runs = folder / "runs"

    @property
    def combined(self) -> Path:
        return self.folder / "results.parquet"

    @property
    def combined_timings(self) -> Path:
        return self.folder / "timings.parquet"

    def path(self, workpiece: Workpiece, key: str) -> Path:
        return self.runs / f"{workpiece.name}-{key}.parquet"

    @staticmethod
    def timings_path(path: Path) -> Path:
        """The timings that belong to the runs stored in `path`."""
        return path.with_suffix(".timings.parquet")

    def has(self, workpiece: Workpiece, key: str) -> bool:
        return self.path(workpiece, key).exists()

    def write(self, workpiece: Workpiece, key: str, frame: pd.DataFrame, timings: pd.DataFrame | None = None) -> Path:
        """Stores the runs of a workpiece and their timings, replacing those of earlier versions of
        it."""
        self.runs.mkdir(parents=True, exist_ok=True)
        # Only a hash may follow the name: "…__LFU" must not match the files of "…__LFU-DA".
        version = re.compile(re.escape(workpiece.name) + r"-[0-9a-f]+(\.timings)?\.parquet")
        for stale in self.runs.glob(f"{workpiece.name}-*.parquet"):
            if version.fullmatch(stale.name):
                stale.unlink()
        path = self.path(workpiece, key)
        frame.to_parquet(path, index=False)
        if timings is not None and not timings.empty:
            timings.to_parquet(self.timings_path(path), index=False)
        return path

    def combine(self, paths: Iterable[Path]) -> pd.DataFrame:
        """Writes `results.parquet` and `timings.parquet` from the given workpiece files and returns
        the results."""
        paths = list(paths)
        frame = pd.concat([pd.read_parquet(path) for path in paths], ignore_index=True)
        frame.to_parquet(self.combined, index=False)
        timings = [self.timings_path(path) for path in paths if self.timings_path(path).exists()]
        if timings:
            pd.concat([pd.read_parquet(path) for path in timings], ignore_index=True).to_parquet(
                self.combined_timings, index=False
            )
        else:
            self.combined_timings.unlink(missing_ok=True)
        return frame


def read_results(path: Path) -> pd.DataFrame:
    """Reads a combined results file, or the `results.parquet` of an experiment folder."""
    return pd.read_parquet(path / "results.parquet" if path.is_dir() else path)


def read_timings(folder: Path) -> pd.DataFrame | None:
    """Reads the `timings.parquet` of an experiment folder, or None if it has none."""
    path = folder / "timings.parquet"
    return pd.read_parquet(path) if path.exists() else None
