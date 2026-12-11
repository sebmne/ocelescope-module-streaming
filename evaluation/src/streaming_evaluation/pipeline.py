"""The budget sweep of one workpiece (S, A, H): a stream, an algorithm and a heuristic.

1. The unbounded run of A on S gives the peak of every buffer and the reference: its observation.
   Every budgeted run is compared with it, so a loss of quality is caused by evictions alone, and
   at the full budget, where nothing is evicted, the scores are 1.
2. For every budget fraction f (and every seed of a randomized heuristic), the budget f * M_H, a
   fraction of the memory M_H that H needs to hold every peak, is allocated to the buffers
   (`budget.allocate`), A runs on S, and its observation is compared with the reference.
3. The same run is repeated without monitors, timing every event (`timed_run`), so that the
   bookkeeping of the monitor does not count towards the processing time.

The baseline of step 1 depends only on (S, A), so it is shared by all heuristics: the last one is
cached per process, like the stream.
"""

import time
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from math import floor, log10
from typing import Any

from ocelescope_module_streaming.framework import (
    BufferConfig,
    BufferMonitor,
    HeuristicConfig,
    Run,
    StreamingAlgorithm,
    algorithm_class,
)
from ocelescope_module_streaming.stream import Event, StreamItem

from streaming_evaluation.budget import StreamFacts, allocate
from streaming_evaluation.config import AlgorithmSpec, HeuristicSpec
from streaming_evaluation.logs import LogEntry, load_stream
from streaming_evaluation.scores import Measures
from streaming_evaluation.targets import Target, target_for


@dataclass(frozen=True, slots=True)
class Workpiece:
    """A stream S, an algorithm A and a heuristic H that serves all buffers of A."""

    log: LogEntry
    algorithm: AlgorithmSpec
    heuristic: HeuristicSpec

    @property
    def name(self) -> str:
        return f"{self.log.key}__{self.algorithm.name}__{self.heuristic.title}"


@dataclass(frozen=True, slots=True)
class RunResult:
    """One run of a workpiece and its measures.

    Attributes:
        fraction: The budget fraction f, or None for the unbounded run.
        seed: The seed of a randomized heuristic.
        memory: mem(A), the memory the run actually had; None for the unbounded run.
        reference_memory: M_H for a budgeted run; the sum of the peaks for the unbounded run, which
            has no heuristic.
        capacities: The capacity of every buffer; empty for the unbounded run.
        measures: The comparison with the unbounded run and the counts of every buffer.
        seconds: The duration of the run and the comparison.
        coalition: The bounded buffers of a run of the loss game (`shapley`); None otherwise.
        kind: The kind of run if it is neither "unbounded" nor "budgeted", e.g. "coalition".
        timings: The processing time of the events of the run, as a histogram (`timing_bin`);
            None if the run was not timed.
    """

    fraction: float | None
    seed: int | None
    memory: float | None
    reference_memory: float
    capacities: dict[str, int]
    measures: Measures
    seconds: float
    coalition: tuple[str, ...] | None = None
    kind: str | None = None
    timings: Mapping[int, int] | None = None

    @property
    def run(self) -> str:
        """ "unbounded", "budgeted", or the kind of a run of the loss game."""
        if self.kind is not None:
            return self.kind
        return "unbounded" if self.fraction is None else "budgeted"

    @property
    def memory_fraction(self) -> float | None:
        """The memory relative to M_H, at which the run is plotted."""
        if self.memory is None:
            return None
        return self.memory / self.reference_memory if self.reference_memory else 0.0


@dataclass(frozen=True, slots=True)
class Baseline:
    """What the unbounded run of A on S yields.

    Attributes:
        peaks: The peak of every buffer of A.
        reference: The observation of the unbounded run, which all budgeted runs are compared with.
        facts: What budget rules need to know about S.
        unbounded: The result of the unbounded run.
    """

    peaks: dict[str, int]
    reference: Any
    facts: StreamFacts
    unbounded: RunResult = field(compare=False)

    @property
    def reference_memory(self) -> int:
        return sum(self.peaks.values())


def stream_of(log: LogEntry, algorithm: AlgorithmSpec) -> Sequence[StreamItem]:
    return load_stream(log.path, algorithm_class(algorithm.key).stream)


def create(algorithm: AlgorithmSpec, buffers: dict[str, BufferConfig] | None = None) -> StreamingAlgorithm[Any]:
    """A with the given buffers, or unbounded without them."""
    cls = algorithm_class(algorithm.key)
    return cls(buffers, algorithm.params, unbounded=buffers is None)


def evaluate(
    algorithm: StreamingAlgorithm[Any], stream: Sequence[StreamItem], target: Target[Any], reference: Any
) -> tuple[Measures, dict[str, int]]:
    """Runs the algorithm on the stream and compares its observation with the reference.

    Returns:
        The measures, including the evictions and premature evictions of every buffer of the
        algorithm (`evictions.<buffer>`, `premature.<buffer>`), and the peak of every buffer.
    """
    monitor = BufferMonitor(algorithm)
    Run(algorithm).feed(stream)
    measures = target.compare(target.observe(algorithm), reference)
    for name in algorithm.buffers:
        stats = monitor.stats[name]
        measures[f"evictions.{name}"] = stats.evictions
        measures[f"premature.{name}"] = stats.premature
    return measures, {name: monitor.stats[name].peak for name in algorithm.buffers}


def compute_baseline(stream: Sequence[StreamItem], algorithm: AlgorithmSpec) -> Baseline:
    """The baseline of (S, A)."""
    target = target_for(algorithm.key)
    started = time.perf_counter()
    unbounded = create(algorithm)
    monitor = BufferMonitor(unbounded)
    Run(unbounded).feed(stream)
    reference = target.observe(unbounded)
    peaks = {name: monitor.stats[name].peak for name in unbounded.buffers}
    measures = target.compare(reference, reference)
    measures |= {f"peak.{name}": peak for name, peak in peaks.items()}
    result = RunResult(None, None, None, sum(peaks.values()), {}, measures, time.perf_counter() - started)
    return Baseline(peaks, reference, StreamFacts.of(stream), result)


TIMING_BINS_PER_DECADE = 50
"""The resolution of the timing histograms: bin i holds the times t (in ns) with
floor(50 * log10(t)) = i, so a bin is about 4.7 % wide."""


def timing_bin(nanoseconds: int) -> int:
    """The bin of a processing time in the histogram of a run."""
    return floor(TIMING_BINS_PER_DECADE * log10(max(nanoseconds, 1)))


def bin_center(index: int) -> float:
    """The geometric center of a bin, in nanoseconds."""
    return 10 ** ((index + 0.5) / TIMING_BINS_PER_DECADE)


@dataclass(frozen=True, slots=True)
class Timings:
    """The processing times of the events of a run.

    Attributes:
        histogram: The number of events per bin (`timing_bin`).
        events: The number of events.
        nanoseconds: Their total processing time.
    """

    histogram: dict[int, int]
    events: int
    nanoseconds: int

    @property
    def mean_microseconds(self) -> float:
        return self.nanoseconds / self.events / 1000 if self.events else 0.0


def timed_run(algorithm: StreamingAlgorithm[Any], stream: Sequence[StreamItem]) -> Timings:
    """Runs the algorithm on the stream and times upd for every event.

    Other stream items (e.g. object changes) are processed but not timed. The algorithm must have
    no monitor, whose listeners would count towards the time.
    """
    step = Run(algorithm).step
    histogram: Counter[int] = Counter()
    total = 0
    clock = time.perf_counter_ns
    for item in stream:
        started = clock()
        step(item)
        elapsed = clock() - started
        if isinstance(item.x, Event):
            histogram[timing_bin(elapsed)] += 1
            total += elapsed
    return Timings(dict(histogram), sum(histogram.values()), total)


@lru_cache(maxsize=1)
def _baseline(log: LogEntry, algorithm: str) -> Baseline:
    spec = AlgorithmSpec.model_validate_json(algorithm)
    return compute_baseline(stream_of(log, spec), spec)


def baseline(log: LogEntry, algorithm: AlgorithmSpec) -> Baseline:
    """The baseline of (S, A) for a log; the last one is cached per process."""
    return _baseline(log, algorithm.model_dump_json())


def budgeted_runs(
    stream: Sequence[StreamItem],
    algorithm: AlgorithmSpec,
    heuristic: HeuristicSpec,
    base: Baseline,
    fractions: Sequence[float],
    fallback: HeuristicConfig,
) -> Iterator[RunResult]:
    """One run per budget fraction and seed."""
    target = target_for(algorithm.key)
    specs = algorithm_class(algorithm.key).buffer_specs
    for seed, config in heuristic.configs():
        for fraction in fractions:
            started = time.perf_counter()
            allocation = allocate(specs, config, fallback, base.peaks, fraction, base.facts)
            run = create(algorithm, allocation.buffers)
            measures, _ = evaluate(run, stream, target, base.reference)
            seconds = time.perf_counter() - started
            timings = timed_run(create(algorithm, allocation.buffers), stream)
            measures["time.event.mean_us"] = timings.mean_microseconds
            yield RunResult(
                fraction=fraction,
                seed=seed,
                memory=run.memory,
                reference_memory=allocation.reference,
                capacities={name: buffer.capacity for name, buffer in allocation.buffers.items()},
                measures=measures,
                seconds=seconds,
                timings=timings.histogram,
            )


def sweep(workpiece: Workpiece, fractions: Sequence[float], fallback: HeuristicConfig) -> list[RunResult]:
    """The unbounded run of the workpiece, then one run per budget fraction and seed."""
    base = baseline(workpiece.log, workpiece.algorithm)
    stream = stream_of(workpiece.log, workpiece.algorithm)
    runs = budgeted_runs(stream, workpiece.algorithm, workpiece.heuristic, base, fractions, fallback)
    return [base.unbounded, *runs]
