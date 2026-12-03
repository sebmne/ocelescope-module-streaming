"""Runs an experiment: every workpiece, in parallel, skipping the finished ones."""

import logging
import os
import time
from collections.abc import Callable, Iterable, Iterator
from concurrent.futures import Executor, Future, ProcessPoolExecutor, as_completed
from itertools import product
from typing import Any

import ocelescope_module_streaming.algorithms  # noqa: F401  (registers the algorithms and heuristics)
import pandas as pd
from ocelescope_module_streaming.framework import (
    ALGORITHMS,
    HEURISTICS,
    algorithm_class,
    heuristic_class,
)

from streaming_evaluation.config import Experiment
from streaming_evaluation.logs import select_logs
from streaming_evaluation.pipeline import Workpiece, sweep
from streaming_evaluation.results import ResultStore, commit, to_frame, workpiece_key
from streaming_evaluation.targets import target_for

log = logging.getLogger(__name__)


class InvalidExperiment(ValueError):
    """Raised before any run if an experiment names something that does not exist or does not fit."""


class FailedWorkpieces(RuntimeError):
    """Raised after all other workpieces are stored if some of them failed."""


def validate(experiment: Experiment) -> None:
    """Checks every algorithm, heuristic and parameter before anything runs.

    Raises:
        InvalidExperiment: With all problems found.
    """
    problems: list[str] = []
    for spec in experiment.algorithms:
        if spec.key not in ALGORITHMS:
            problems.append(f"unknown algorithm {spec.key}")
            continue
        try:
            target_for(spec.key)
            algorithm_class(spec.key).Params.model_validate(spec.params)
        except (LookupError, ValueError) as error:
            problems.append(f"algorithm {spec.name}: {error}")
    configs = [config for spec in experiment.heuristics for _, config in spec.configs()]
    for config in [*configs, experiment.fallback]:
        try:
            heuristic_class(config.name).Params.model_validate(config.params)
        except (LookupError, ValueError) as error:
            problems.append(f"heuristic {config.name}: {error}")
    fallback = HEURISTICS.get(experiment.fallback.name)
    if fallback is not None and fallback.needs_lifecycle_values:
        problems.append("the fallback heuristic must serve every buffer")
    for kind, labels in (
        ("algorithm", [spec.name for spec in experiment.algorithms]),
        ("heuristic", [spec.title for spec in experiment.heuristics]),
    ):
        duplicates = {label for label in labels if labels.count(label) > 1}
        if duplicates:
            problems.append(f"{kind} labels must be unique: {', '.join(sorted(duplicates))}")
    if problems:
        raise InvalidExperiment("; ".join(problems))


def serves_some_buffer(workpiece: Workpiece) -> bool:
    """Whether the heuristic of the workpiece serves at least one buffer of its algorithm.

    Otherwise, every buffer would use the fallback and the runs would repeat those of the fallback.
    """
    if not heuristic_class(workpiece.heuristic.name).needs_lifecycle_values:
        return True
    return any(spec.lifecycle_values for spec in algorithm_class(workpiece.algorithm.key).buffer_specs)


def workpieces(experiment: Experiment) -> Iterator[Workpiece]:
    logs = select_logs(experiment.catalog, experiment.logs)
    for entry, algorithm, heuristic in product(logs, experiment.algorithms, experiment.heuristics):
        workpiece = Workpiece(entry, algorithm, heuristic)
        if serves_some_buffer(workpiece):
            yield workpiece
        else:
            log.warning("Skipping %s: %s serves no buffer of %s", workpiece.name, heuristic.name, algorithm.key)


class _Inline(Executor):
    """Runs submitted work at once in this process, for one worker and for debugging."""

    def submit(self, fn: Callable[..., Any], /, *args: Any, **kwargs: Any) -> Future[Any]:
        future: Future[Any] = Future()
        try:
            future.set_result(fn(*args, **kwargs))
        except BaseException as error:  # noqa: BLE001  (handed to the caller through the future)
            future.set_exception(error)
        return future


def run_experiment(experiment: Experiment, workers: int | None = None, force: bool = False) -> pd.DataFrame:
    """Runs all workpieces that are not stored yet and combines the results of all of them.

    A failing workpiece does not stop the others; their results are stored first.

    Args:
        experiment: The resolved experiment.
        workers: The number of processes; all cores by default, 1 runs in this process.
        force: Runs every workpiece, also the stored ones.

    Raises:
        InvalidExperiment: Before anything runs.
        FailedWorkpieces: After all other workpieces are stored.
    """
    validate(experiment)
    store = ResultStore(experiment.output_folder)
    revision = commit()
    keyed = [
        (w, workpiece_key(w, experiment.fractions, experiment.fallback, experiment.split))
        for w in workpieces(experiment)
    ]
    pending = [(w, key) for w, key in keyed if force or not store.has(w, key)]
    log.info("%d workpieces, %d to run", len(keyed), len(pending))
    workers = workers or os.cpu_count() or 1
    executor: Executor = _Inline() if workers == 1 else ProcessPoolExecutor(max_workers=workers)
    started = time.perf_counter()
    failed: list[str] = []
    with executor:
        futures = {
            executor.submit(sweep, workpiece, experiment.fractions, experiment.fallback, experiment.split): (
                workpiece,
                key,
            )
            for workpiece, key in _by_baseline(pending)
        }
        for done, future in enumerate(as_completed(futures), start=1):
            workpiece, key = futures[future]
            try:
                results = future.result()
            except Exception:
                log.exception("[%d/%d] %s failed", done, len(pending), workpiece.name)
                failed.append(workpiece.name)
                continue
            store.write(workpiece, key, to_frame(experiment.name, workpiece, results, revision))
            log.info("[%d/%d] %s (%.0f s)", done, len(pending), workpiece.name, time.perf_counter() - started)
    if failed:
        raise FailedWorkpieces(f"{len(failed)} workpieces failed: {', '.join(failed)}")
    return store.combine(store.path(w, key) for w, key in keyed)


def _by_baseline(items: Iterable[tuple[Workpiece, str]]) -> list[tuple[Workpiece, str]]:
    """Workpieces with the same stream and algorithm next to each other, so that a process tends
    to reuse its cached baseline."""
    return sorted(items, key=lambda item: (item[0].log.key, item[0].algorithm.name, item[0].heuristic.title))
