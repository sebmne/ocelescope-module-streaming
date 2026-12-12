"""The contribution of the buffers to the loss of quality (paper, Definition "Loss Game").

For a workpiece (S, A, H) and a level f, the players N are the stream-sized buffers of A (paper,
Definition "Model-Sized and Stream-Sized Buffers"). A coalition T is bounded: every buffer B_b in T
gets the capacity c_b = max(1, floor(f * pi_b)) relative to its own peak pi_b, together with the
private buffers of its heuristic; the histogram of the lifecycle heuristic is model-sized and gets
eta. All other buffers, and all model-sized ones, have a capacity they never reach. The loss of T is

    L_f(T) = q(A^f_empty, S) - q(A^f_T, S),

for the quality q, the first headline measure of the target of A. The contribution of a buffer is
its Shapley value in this game; the contributions add up to L_f(N). The interaction of two players
is I_f(a, b) = L_f({a, b}) - L_f({a}) - L_f({b}).

All 2^|N| coalitions are run, at most 8 for the algorithms. For a randomized heuristic, the quality
of a coalition is the mean over the seeds.
"""

import time
from collections.abc import Hashable, Iterator, Mapping, Sequence
from itertools import combinations
from math import factorial, floor, inf
from statistics import fmean
from typing import TypeVar

from ocelescope_module_streaming.framework import BufferConfig, BufferSpec, HeuristicConfig, algorithm_class
from ocelescope_module_streaming.stream import StreamItem

from streaming_evaluation.budget import StreamFacts, budgeted, heuristic_for
from streaming_evaluation.config import AlgorithmSpec, HeuristicSpec
from streaming_evaluation.pipeline import Baseline, RunResult, Workpiece, baseline, create, evaluate, stream_of
from streaming_evaluation.targets import target_for

P = TypeVar("P", bound=Hashable)

NEVER_EVICTS = 2**62
"""The capacity of a buffer outside the coalition: more entries than any stream inserts."""


def coalitions(players: Sequence[P]) -> list[frozenset[P]]:
    """All subsets of the players, the empty one first."""
    return [frozenset(chosen) for size in range(len(players) + 1) for chosen in combinations(players, size)]


def shapley_values(players: Sequence[P], value: Mapping[frozenset[P], float]) -> dict[P, float]:
    """The exact Shapley value of every player of the game `value`, which maps every coalition to
    its value."""
    n = len(players)
    weights = [factorial(size) * factorial(n - size - 1) / factorial(n) for size in range(n)]
    result: dict[P, float] = {}
    for player in players:
        others = [p for p in players if p != player]
        result[player] = sum(
            weights[len(coalition)] * (value[coalition | {player}] - value[coalition])
            for coalition in coalitions(others)
        )
    return result


def interactions(players: Sequence[P], value: Mapping[frozenset[P], float]) -> dict[tuple[P, P], float]:
    """I(a, b) = v({a, b}) - v({a}) - v({b}) for every pair of players, in the order of `players`."""
    return {
        (a, b): value[frozenset((a, b))] - value[frozenset((a,))] - value[frozenset((b,))]
        for a, b in combinations(players, 2)
    }


def players_of(specs: Sequence[BufferSpec]) -> list[str]:
    """The stream-sized buffers, the players of the loss game."""
    return [spec.name for spec in specs if not spec.model_sized]


def level_capacity(peak: int, level: float) -> int:
    """c_b = max(1, floor(f * pi_b))."""
    return max(1, floor(level * peak))


def coalition_buffers(
    specs: Sequence[BufferSpec],
    heuristic: HeuristicConfig,
    fallback: HeuristicConfig,
    peaks: Mapping[str, int],
    level: float,
    facts: StreamFacts,
    coalition: frozenset[str],
) -> dict[str, BufferConfig]:
    """The buffers of A^f_T: those in T at their level capacity, the others with a capacity they never
    reach. Every heuristic has the parameters of an unlimited budget, so that the histogram of the
    lifecycle heuristic has the capacity eta."""
    return {
        spec.name: BufferConfig(
            capacity=level_capacity(peaks[spec.name], level) if spec.name in coalition else NEVER_EVICTS,
            heuristic=budgeted(heuristic_for(spec, heuristic, fallback), inf, facts),
        )
        for spec in specs
    }


def loss_game(
    stream: Sequence[StreamItem],
    algorithm: AlgorithmSpec,
    heuristic: HeuristicSpec,
    base: Baseline,
    level: float,
    fallback: HeuristicConfig,
) -> list[RunResult]:
    """The runs of all non-empty coalitions at one level, then the Shapley values.

    Returns:
        One result per coalition and seed (run "coalition"), and one with the measures
        `shapley.<buffer>`, `interaction.<a>.<b>` and `loss` = L_f(N) (run "shapley").
    """
    target = target_for(algorithm.key)
    quality_measure = target.headline[0]
    specs = algorithm_class(algorithm.key).buffer_specs
    players = players_of(specs)
    full = frozenset(players)
    capacities = {name: level_capacity(base.peaks[name], level) for name in players}
    results: list[RunResult] = []
    qualities: dict[frozenset[str], list[float]] = {}
    memories: list[float] = []
    for seed, config in heuristic.configs():
        for coalition in coalitions(players)[1:]:
            started = time.perf_counter()
            buffers = coalition_buffers(specs, config, fallback, base.peaks, level, base.facts, coalition)
            run = create(algorithm, buffers)
            measures, _ = evaluate(run, stream, target, base.reference)
            qualities.setdefault(coalition, []).append(measures[quality_measure])
            memory = sum(run.buffers[name].memory for name in coalition)
            if coalition == full:
                memories.append(memory)
            results.append(
                RunResult(
                    fraction=level,
                    seed=seed,
                    memory=memory,
                    reference_memory=base.reference_memory,
                    capacities={name: capacities[name] for name in sorted(coalition)},
                    measures=measures,
                    seconds=time.perf_counter() - started,
                    coalition=tuple(sorted(coalition)),
                    kind="coalition",
                )
            )
    # A^f_empty never evicts, so its quality is that of the unbounded run.
    unbounded = base.unbounded.measures[quality_measure]
    loss = {coalition: unbounded - fmean(values) for coalition, values in qualities.items()}
    loss[frozenset()] = 0.0
    measures = {f"shapley.{name}": value for name, value in shapley_values(players, loss).items()}
    measures |= {f"interaction.{a}.{b}": value for (a, b), value in interactions(players, loss).items()}
    measures["loss"] = loss[full]
    results.append(
        RunResult(
            fraction=level,
            seed=None,
            memory=fmean(memories),
            reference_memory=base.reference_memory,
            capacities=capacities,
            measures=measures,
            seconds=sum(r.seconds for r in results),
            kind="shapley",
        )
    )
    return results


def shapley(workpiece: Workpiece, fractions: Sequence[float], fallback: HeuristicConfig) -> list[RunResult]:
    """The unbounded run of the workpiece, then the loss game at every level; the fractions of the
    experiment are the levels."""
    base = baseline(workpiece.log, workpiece.algorithm)
    stream = stream_of(workpiece.log, workpiece.algorithm)
    return [base.unbounded, *games(stream, workpiece, base, fractions, fallback)]


def games(
    stream: Sequence[StreamItem],
    workpiece: Workpiece,
    base: Baseline,
    levels: Sequence[float],
    fallback: HeuristicConfig,
) -> Iterator[RunResult]:
    for level in levels:
        yield from loss_game(stream, workpiece.algorithm, workpiece.heuristic, base, level, fallback)
