"""Memory, the largest capacity within a budget, and the allocation of a budget to the buffers."""

import pytest
from ocelescope_module_streaming.algorithms import DirectlyFollows, LissOCDFG
from ocelescope_module_streaming.framework import HeuristicConfig
from support import running_example

from streaming_evaluation.budget import (
    StreamFacts,
    allocate,
    largest_capacity,
    memory_of,
    need_of,
    reference_memory,
    water_level,
)

RANDOM, LRU = HeuristicConfig(name="random"), HeuristicConfig(name="lru")
FACTS = StreamFacts(type_activity_pairs=7)


@pytest.mark.parametrize(
    ("name", "expected"),
    [("random", 10), ("fifo", 20), ("lru", 20), ("lfu", 20), ("lfu_da", 20)],
)
def test_memory_of_the_cache_heuristics(name: str, expected: int) -> None:
    # Definition "Memory": the capacity plus a private buffer of the same capacity, except for random.
    assert memory_of(HeuristicConfig(name=name), 10) == expected


def test_memory_of_the_lifecycle_heuristic() -> None:
    # 2c for B and P_last, 2 c_hist for the histogram and the private buffer of its LFU.
    assert memory_of(HeuristicConfig(name="lifecycle", params={"c_hist": 3}), 10) == 26


@pytest.mark.parametrize("budget", [1, 2, 3, 7, 40, 41, 1000])
def test_the_largest_capacity_fits_and_one_more_does_not(budget: int) -> None:
    capacity = largest_capacity(LRU, budget)
    assert capacity == max(1, budget // 2)
    if memory_of(LRU, capacity) <= budget:
        assert memory_of(LRU, capacity + 1) > budget


def test_the_capacity_is_one_if_nothing_fits() -> None:
    assert largest_capacity(LRU, 0) == 1


def test_random_replacement_reaches_the_peaks_at_the_full_budget() -> None:
    peaks = {"objects": 13, "arcs": 70}
    allocation = allocate(LissOCDFG.buffer_specs, RANDOM, LRU, peaks, 1.0, FACTS)
    assert {name: b.capacity for name, b in allocation.buffers.items()} == peaks


def test_buffers_the_heuristic_cannot_serve_use_the_fallback() -> None:
    lifecycle = HeuristicConfig(name="lifecycle")
    peaks = {"objects": 100, "arcs": 100}
    allocation = allocate(LissOCDFG.buffer_specs, lifecycle, LRU, peaks, 1.0, FACTS)
    assert allocation.buffers["objects"].heuristic.name == "lifecycle"
    assert allocation.buffers["arcs"].heuristic == LRU


def test_the_histogram_gets_all_pairs_or_a_quarter_of_the_budget() -> None:
    lifecycle = HeuristicConfig(name="lifecycle")
    # M_H = 2 * 1000 + 2 * 7 + 2 = 2016 and M = 1001; the arcs hold their need 2, the objects get 999.
    large = allocate(LissOCDFG.buffer_specs, lifecycle, LRU, {"objects": 1000, "arcs": 1}, 1001 / 2016, FACTS)
    assert large.buffers["objects"].heuristic.params["c_hist"] == 7
    # 2c + 2 * 7 <= 999
    assert large.buffers["objects"].capacity == 492
    # M_H = 2 * 20 + 2 * 7 + 2 = 56 and M = 21: the objects get 19, and the histogram a quarter of it.
    small = allocate(LissOCDFG.buffer_specs, lifecycle, LRU, {"objects": 20, "arcs": 1}, 21 / 56, FACTS)
    assert small.buffers["objects"].heuristic.params["c_hist"] == 4
    # 2c + 2 * 4 <= 19
    assert small.buffers["objects"].capacity == 5


@pytest.mark.parametrize(
    ("needs", "budget", "level"),
    [
        ([10, 100, 1000], 300, 190),
        ([10, 100, 1000], 30, 10),
        ([10, 100, 1000], 9, 3),
        ([10, 100], 500, 100),
        ([], 5, 0),
    ],
)
def test_the_water_level(needs: list[float], budget: float, level: float) -> None:
    assert water_level(needs, budget) == pytest.approx(level)
    if needs and level < max(needs):
        assert sum(min(need, level) for need in needs) == pytest.approx(budget)


def test_water_filling_gives_small_buffers_their_peaks_first() -> None:
    # Random replacement needs its peak, so M_H = 156 and M = 0.5 * 156 = 78: start and end are full (16), and arc and
    # obj share the remaining 62.
    peaks = {"obj": 100, "arc": 40, "start": 6, "end": 10}
    allocation = allocate(DirectlyFollows.buffer_specs, RANDOM, LRU, peaks, 0.5, FACTS)
    assert allocation.budgets == pytest.approx({"obj": 31, "arc": 31, "start": 6, "end": 10})
    assert {name: b.capacity for name, b in allocation.buffers.items()} == {"obj": 31, "arc": 31, "start": 6, "end": 10}


@pytest.mark.parametrize("heuristic", [RANDOM, LRU])
def test_every_heuristic_reaches_the_peaks_at_its_full_budget(heuristic: HeuristicConfig) -> None:
    # The budget is a fraction of the need of the heuristic, so all needs fit at f = 1.
    peaks = {"obj": 100, "arc": 40, "start": 6, "end": 10}
    allocation = allocate(DirectlyFollows.buffer_specs, heuristic, LRU, peaks, 1.0, FACTS)
    assert {name: b.capacity for name, b in allocation.buffers.items()} == peaks
    assert sum(allocation.budgets.values()) == allocation.reference


def test_the_reference_memory_is_the_need_of_the_heuristic() -> None:
    peaks = {"obj": 100, "arc": 40, "start": 6, "end": 10}
    specs = DirectlyFollows.buffer_specs
    # Random replacement has no private buffer; LRU keeps one of the capacity of the buffer.
    assert reference_memory(specs, RANDOM, LRU, peaks, FACTS) == 156
    assert reference_memory(specs, LRU, LRU, peaks, FACTS) == 2 * 156
    assert allocate(specs, LRU, LRU, peaks, 0.1, FACTS).reference == 2 * 156


def test_no_buffer_loses_memory_when_the_budget_grows() -> None:
    peaks = {"obj": 13882, "arc": 45, "start": 7, "end": 28}
    fractions = [0.005, 0.01, 0.1, 0.5, 1, 1.5]
    allocations = [allocate(DirectlyFollows.buffer_specs, LRU, LRU, peaks, f, FACTS) for f in fractions]
    for smaller, larger in zip(allocations, allocations[1:], strict=False):
        assert all(larger.budgets[name] >= smaller.budgets[name] for name in peaks)
    for fraction, allocation in zip(fractions, allocations, strict=True):
        assert sum(allocation.budgets.values()) <= fraction * allocation.reference + 1e-9


def test_the_need_of_the_lifecycle_heuristic_holds_all_pairs() -> None:
    # 2 * 100 for B and P_last, 2 * eta for the histogram.
    assert need_of(HeuristicConfig(name="lifecycle"), 100, FACTS) == 2 * 100 + 2 * 7


def test_stream_facts() -> None:
    # (order, place), (item, place), (item, pick), (order, pay), (order, ship), (item, ship)
    assert StreamFacts.of(running_example()) == StreamFacts(type_activity_pairs=6)
