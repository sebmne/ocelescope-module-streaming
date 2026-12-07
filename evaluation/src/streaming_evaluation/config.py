"""Experiments as TOML files.

An experiment names the logs, algorithms and heuristics to combine, and the budget fractions f at
which every combination is run. Every combination (S, A, H) of a log, an algorithm and a heuristic
is a workpiece. Example:

    name = "budget_sweep"
    logs = ["container-logistics"]          # keys of the log catalog, or "all"
    fractions = [0.01, 0.1, 1.0, 2.0]
    kind = "sweep"                          # or "shapley"
    workers = 2                             # processes; all cores by default

    [[algorithms]]
    key = "ocpt"
    params = { coupled_removal = true }

    [[heuristics]]
    name = "random"
    seeds = [0, 1, 2]

Paths are relative to the experiment file.
"""

import tomllib
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Literal

from ocelescope_module_streaming.framework import HeuristicConfig
from pydantic import BaseModel, ConfigDict, Field, field_validator

Kind = Literal["sweep", "shapley"]
"""What an experiment runs: the budget sweep, or the loss game at every level (`shapley`)."""


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class AlgorithmSpec(_Strict):
    """A registered streaming algorithm with its parameters.

    Attributes:
        key: The key of the algorithm in `ocelescope_module_streaming.framework.ALGORITHMS`.
        params: The parameters of the algorithm, validated by its `Params`.
        label: The name in results and plots; the key by default.
    """

    key: str
    params: dict[str, Any] = Field(default_factory=dict)
    label: str | None = None

    @property
    def name(self) -> str:
        return self.label or self.key


class HeuristicSpec(_Strict):
    """A registered heuristic that serves every buffer of an algorithm.

    Attributes:
        name: The name of the heuristic in `ocelescope_module_streaming.framework.HEURISTICS`.
        params: The parameters of the heuristic, validated by its `Params`.
        seeds: For a randomized heuristic, the values of its parameter `seed`; each seed is a run.
        label: The name in results and plots; the name by default.
    """

    name: str
    params: dict[str, Any] = Field(default_factory=dict)
    seeds: tuple[int, ...] | None = None
    label: str | None = None

    @property
    def title(self) -> str:
        return self.label or self.name

    def configs(self) -> Iterator[tuple[int | None, HeuristicConfig]]:
        """The configuration of every run: one per seed, or a single one without seeds."""
        if self.seeds is None:
            yield None, HeuristicConfig(name=self.name, params=self.params)
            return
        for seed in self.seeds:
            yield seed, HeuristicConfig(name=self.name, params={**self.params, "seed": seed})


class Experiment(_Strict):
    """An experiment: which workpieces to run, and at which budget fractions.

    Attributes:
        name: The name of the experiment, used for the output folder.
        catalog: The log catalog (`data/event_logs.json`).
        output: The folder for results and the report.
        logs: The keys of the logs in the catalog, or "all".
        algorithms: The algorithms.
        heuristics: The heuristics; each serves all buffers of an algorithm it applies to.
        fallback: The heuristic of buffers that the heuristic of a workpiece cannot serve, e.g.
            buffers without object types and activities for the lifecycle heuristic.
        fractions: The budget fractions f, with M = f * M_100; for "shapley", the levels f, at
            which every bounded buffer keeps the fraction f of its own peak.
        kind: "sweep" runs every fraction; "shapley" runs every coalition of bounded stream-sized
            buffers at every level and computes the contributions of the buffers to the loss.
        workers: The number of processes, for logs whose streams do not fit into memory once per
            core; all cores by default. `--workers` overrides it. It does not change the results.
    """

    name: str
    catalog: Path = Path("../../data/event_logs.json")
    output: Path | None = None
    logs: list[str] | Literal["all"] = "all"
    algorithms: list[AlgorithmSpec] = Field(min_length=1)
    heuristics: list[HeuristicSpec] = Field(min_length=1)
    fallback: HeuristicConfig = Field(default_factory=lambda: HeuristicConfig(name="lru"))
    fractions: list[float] = Field(min_length=1)
    kind: Kind = "sweep"
    workers: int | None = Field(default=None, ge=1)

    @field_validator("fractions")
    @classmethod
    def _positive(cls, fractions: list[float]) -> list[float]:
        if any(f <= 0 for f in fractions):
            raise ValueError("budget fractions must be positive")
        return sorted(set(fractions))

    def resolve(self, folder: Path) -> "Experiment":
        """The experiment with paths relative to `folder` made absolute."""
        output = self.output or Path("../results") / self.name
        return self.model_copy(
            update={"catalog": (folder / self.catalog).resolve(), "output": (folder / output).resolve()}
        )

    @property
    def output_folder(self) -> Path:
        if self.output is None:
            raise ValueError("The experiment is not resolved")
        return self.output


def load_experiment(path: Path) -> Experiment:
    """Reads an experiment file and resolves its paths."""
    with path.open("rb") as file:
        experiment = Experiment.model_validate(tomllib.load(file))
    return experiment.resolve(path.resolve().parent)
