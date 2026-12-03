"""Memory, the largest capacity within a budget, and the allocation of a budget to the buffers."""

import pytest
from ocelescope_module_streaming.algorithms import DirectlyFollows, LissOCDFG
from ocelescope_module_streaming.framework import HeuristicConfig
from support import running_example

from streaming_evaluation.budget import StreamFacts, allocate, largest_capacity, memory_of, need_of, water_level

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


def test_the_budget_is_split_in_proportion_to_the_peaks() -> None:
    peaks = {"obj": 100, "arc": 40, "start": 6, "end": 10}
    allocation = allocate(DirectlyFollows.buffer_specs, RANDOM, LRU, peaks, 0.5, FACTS, "proportional")
    assert allocation.budgets == {"obj": 50, "arc": 20, "start": 3, "end": 5}
    assert {name: b.capacity for name, b in allocation.buffers.items()} == {"obj": 50, "arc": 20, "start": 3, "end": 5}
    with_state = allocate(DirectlyFollows.buffer_specs, LRU, LRU, peaks, 0.5, FACTS, "proportional")
    assert {name: b.capacity for name, b in with_state.buffers.items()} == {"obj": 25, "arc": 10, "start": 1, "end": 2}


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
    large = allocate(LissOCDFG.buffer_specs, lifecycle, LRU, {"objects": 1000, "arcs": 1}, 1.0, FACTS, "proportional")
    assert large.buffers["objects"].heuristic.params["c_hist"] == 7
    # 2c + 2 * 7 <= 1000
    assert large.buffers["objects"].capacity == 493
    small = allocate(LissOCDFG.buffer_specs, lifecycle, LRU, {"objects": 20, "arcs": 1}, 1.0, FACTS, "proportional")
    assert small.buffers["objects"].heuristic.params["c_hist"] == 5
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
    # Random replacement needs its peak. M = 0.5 * 156 = 78: start and end are full (16), and arc and
    # obj share the remaining 62.
    peaks = {"obj": 100, "arc": 40, "start": 6, "end": 10}
    allocation = allocate(DirectlyFollows.buffer_specs, RANDOM, LRU, peaks, 0.5, FACTS)
    assert allocation.budgets == pytest.approx({"obj": 31, "arc": 31, "start": 6, "end": 10})
    assert {name: b.capacity for name, b in allocation.buffers.items()} == {"obj": 31, "arc": 31, "start": 6, "end": 10}


def test_water_filling_reaches_the_peaks_once_all_needs_fit() -> None:
    # LRU needs 2 * peak, so all needs fit at f = 2.
    peaks = {"obj": 100, "arc": 40, "start": 6, "end": 10}
    allocation = allocate(DirectlyFollows.buffer_specs, LRU, LRU, peaks, 2.0, FACTS)
    assert {name: b.capacity for name, b in allocation.buffers.items()} == peaks


def test_no_buffer_loses_memory_when_the_budget_grows() -> None:
    peaks = {"obj": 13882, "arc": 45, "start": 7, "end": 28}
    fractions = [0.005, 0.01, 0.1, 0.5, 1, 1.5, 2, 3]
    allocations = [allocate(DirectlyFollows.buffer_specs, LRU, LRU, peaks, f, FACTS) for f in fractions]
    for smaller, larger in zip(allocations, allocations[1:], strict=False):
        assert all(larger.budgets[name] >= smaller.budgets[name] for name in peaks)
        assert sum(larger.budgets.values()) <= max(fractions) * sum(peaks.values())


def test_the_need_of_the_lifecycle_heuristic_holds_all_pairs() -> None:
    # 2 * 100 for B and P_last, 2 * eta for the histogram.
    assert need_of(HeuristicConfig(name="lifecycle"), 100, FACTS) == 2 * 100 + 2 * 7


def test_stream_facts() -> None:
    # (order, place), (item, place), (item, pick), (order, pay), (order, ship), (item, ship)
    assert StreamFacts.of(running_example()) == StreamFacts(type_activity_pairs=6)
