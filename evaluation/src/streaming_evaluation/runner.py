"""Runs an experiment: every workpiece, in parallel, skipping the finished ones."""

import logging
import os
import time
from collections.abc import Callable, Iterable, Iterator
from concurrent.futures import Future, ProcessPoolExecutor, as_completed
from contextlib import nullcontext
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
from streaming_evaluation.results import ResultStore, commit, timings_frame, to_frame, workpiece_key
from streaming_evaluation.shapley import shapley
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


def _call(fn: Callable[..., Any], /, *args: Any) -> Future[Any]:
    """Runs fn in this process and hands its result or exception over in a future."""
    future: Future[Any] = Future()
    try:
        future.set_result(fn(*args))
    except BaseException as error:  # noqa: BLE001  (handed to the caller through the future)
        future.set_exception(error)
    return future


def run_experiment(experiment: Experiment, workers: int | None = None, force: bool = False) -> pd.DataFrame:
    """Runs all workpieces that are not stored yet and combines the results of all of them.

    A failing workpiece does not stop the others; their results are stored first.

    Args:
        experiment: The resolved experiment.
        workers: The number of processes; that of the experiment by default, else all cores. 1 runs
            in this process.
        force: Runs every workpiece, also the stored ones.

    Raises:
        InvalidExperiment: Before anything runs.
        FailedWorkpieces: After all other workpieces are stored.
    """
    validate(experiment)
    store = ResultStore(experiment.output_folder)
    revision = commit()
    keyed = [
        (w, workpiece_key(w, experiment.fractions, experiment.fallback, experiment.kind))
        for w in workpieces(experiment)
    ]
    pending = [(w, key) for w, key in keyed if force or not store.has(w, key)]
    log.info("%d workpieces, %d to run", len(keyed), len(pending))
    workers = workers or experiment.workers or os.cpu_count() or 1
    started = time.perf_counter()
    failed: list[str] = []
    task = sweep if experiment.kind == "sweep" else shapley
    settings = (experiment.fractions, experiment.fallback)
    ordered = _by_baseline(pending)
    with ProcessPoolExecutor(max_workers=workers) if workers > 1 else nullcontext() as pool:
        # Each workpiece is stored as soon as it is done. With one worker, the next one only runs
        # after that, so a long experiment stores its results one by one and holds only one.
        outcomes: Iterator[tuple[Workpiece, str, Future[Any]]]
        if pool is None:
            outcomes = ((w, key, _call(task, w, *settings)) for w, key in ordered)
        else:
            futures = {pool.submit(task, w, *settings): (w, key) for w, key in ordered}
            outcomes = ((*futures[future], future) for future in as_completed(futures))
        for done, (workpiece, key, future) in enumerate(outcomes, start=1):
            try:
                results = future.result()
            except Exception:
                log.exception("[%d/%d] %s failed", done, len(pending), workpiece.name)
                failed.append(workpiece.name)
                continue
            frame = to_frame(experiment.name, workpiece, results, revision)
            store.write(workpiece, key, frame, timings_frame(workpiece, results))
            log.info("[%d/%d] %s (%.0f s)", done, len(pending), workpiece.name, time.perf_counter() - started)
    if failed:
        raise FailedWorkpieces(f"{len(failed)} workpieces failed: {', '.join(failed)}")
    return store.combine(store.path(w, key) for w, key in keyed)


def _by_baseline(items: Iterable[tuple[Workpiece, str]]) -> list[tuple[Workpiece, str]]:
    """Workpieces with the same stream and algorithm next to each other, so that a process tends
    to reuse its cached baseline."""
    return sorted(items, key=lambda item: (item[0].log.key, item[0].algorithm.name, item[0].heuristic.title))
