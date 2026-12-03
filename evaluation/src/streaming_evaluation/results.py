"""Results as a tidy table: one row per run and measure.

Each workpiece is stored in its own Parquet file under `runs/`, named after the workpiece and a
key that changes whenever anything that affects its runs changes. A finished workpiece is thus
skipped when an experiment is run again, and a changed one is run anew. `results.parquet` combines
the workpieces of the current experiment for the report.
"""

import hashlib
import json
import re
import subprocess
from collections.abc import Iterable, Sequence
from pathlib import Path

import pandas as pd
from ocelescope_module_streaming.framework import HeuristicConfig

from streaming_evaluation.budget import Split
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
"""The columns of the table. `run` is "unbounded" or "budgeted"."""


def workpiece_key(
    workpiece: Workpiece, fractions: Sequence[float], fallback: HeuristicConfig, split: Split = "water"
) -> str:
    """A short hash of everything that determines the runs of a workpiece.

    The proportional split was the only one before water-filling; it is left out of the hash, so
    that the runs stored then keep their keys.
    """
    content = {
        "log": str(workpiece.log.path),
        "algorithm": workpiece.algorithm.model_dump(mode="json"),
        "heuristic": workpiece.heuristic.model_dump(mode="json"),
        "fractions": list(fractions),
        "fallback": fallback.model_dump(mode="json"),
    }
    if split != "proportional":
        content["split"] = split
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
            "run": "unbounded" if result.fraction is None else "budgeted",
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


class ResultStore:
    """The results of an experiment in a folder."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.runs = folder / "runs"

    @property
    def combined(self) -> Path:
        return self.folder / "results.parquet"

    def path(self, workpiece: Workpiece, key: str) -> Path:
        return self.runs / f"{workpiece.name}-{key}.parquet"

    def has(self, workpiece: Workpiece, key: str) -> bool:
        return self.path(workpiece, key).exists()

    def write(self, workpiece: Workpiece, key: str, frame: pd.DataFrame) -> Path:
        """Stores the runs of a workpiece, replacing those of earlier versions of it."""
        self.runs.mkdir(parents=True, exist_ok=True)
        # Only a hash may follow the name: "…__LFU" must not match the files of "…__LFU-DA".
        version = re.compile(re.escape(workpiece.name) + r"-[0-9a-f]+\.parquet")
        for stale in self.runs.glob(f"{workpiece.name}-*.parquet"):
            if version.fullmatch(stale.name):
                stale.unlink()
        path = self.path(workpiece, key)
        frame.to_parquet(path, index=False)
        return path

    def combine(self, paths: Iterable[Path]) -> pd.DataFrame:
        """Writes `results.parquet` from the given workpiece files and returns it."""
        frame = pd.concat([pd.read_parquet(path) for path in paths], ignore_index=True)
        frame.to_parquet(self.combined, index=False)
        return frame


def read_results(path: Path) -> pd.DataFrame:
    """Reads a combined results file, or the `results.parquet` of an experiment folder."""
    return pd.read_parquet(path / "results.parquet" if path.is_dir() else path)
