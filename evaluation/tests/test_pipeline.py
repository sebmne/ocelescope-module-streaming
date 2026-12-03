"""The sweep of one workpiece."""

import pytest
from ocelescope_module_streaming.framework import HeuristicConfig
from support import random_stream
from test_targets import without_footprints

from streaming_evaluation.config import AlgorithmSpec, HeuristicSpec
from streaming_evaluation.pipeline import budgeted_runs, compute_baseline

LRU = HeuristicConfig(name="lru")


def runs(key: str, heuristic: HeuristicSpec, fractions: list[float]):
    stream = random_stream(3, length=120, objects=30)
    algorithm = AlgorithmSpec(key=key)
    return list(budgeted_runs(stream, algorithm, heuristic, compute_baseline(stream, algorithm), fractions, LRU))


@pytest.mark.parametrize("key", ["liss_ocdfg", "liss_totem", "ocpt"])
def test_random_replacement_does_not_evict_at_the_full_budget(key: str, monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    (run,) = runs(key, HeuristicSpec(name="random"), [1.0])
    assert run.memory_fraction == 1.0
    assert all(value == 0 for name, value in run.measures.items() if name.startswith("evictions."))
    assert run.measures["structural.f1"] == 1.0


def test_heuristics_with_state_need_twice_the_budget(monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    at_full, at_double = runs("ocpt", HeuristicSpec(name="lru"), [1.0, 2.0])
    assert at_full.measures["evictions.obj"] > 0
    assert all(value == 0 for name, value in at_double.measures.items() if name.startswith("evictions."))
    assert at_double.measures["structural.f1"] == 1.0


@pytest.mark.parametrize("name", ["fifo", "lru", "lfu", "lfu_da", "random", "lifecycle"])
def test_runs_stay_within_their_budget(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    for run in runs("ocpt", HeuristicSpec(name=name), [0.05, 0.2, 0.5]):
        assert run.fraction is not None and run.memory is not None
        # A buffer whose budget is too small for capacity 1 gets it anyway, with a memory of at most
        # 4 (lifecycle with c = c_hist = 1).
        assert run.memory <= run.fraction * run.reference_memory + 4 * len(run.capacities)


def test_seeds_are_separate_runs(monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    results = runs("liss_ocdfg", HeuristicSpec(name="random", seeds=(0, 1, 2)), [0.1, 0.5])
    assert [(r.seed, r.fraction) for r in results] == [(s, f) for s in (0, 1, 2) for f in (0.1, 0.5)]


def test_smaller_budgets_do_not_improve_much(monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    small, large = runs("liss_ocdfg", HeuristicSpec(name="fifo"), [0.05, 1.0])
    assert small.measures["structural.f1"] < large.measures["structural.f1"]
