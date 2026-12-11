from typing import Any

import pytest
from support import ITEM, ORDER, random_stream, running_example

from ocelescope_module_streaming.algorithms import OnlineOCPT
from ocelescope_module_streaming.framework import BufferConfig, BufferMonitor, HeuristicConfig, Run, run
from ocelescope_module_streaming.stream import StreamItem, event

DOCTOR, PATIENT = "doctor", "patient"


def surgery(*events: tuple[str, ...]) -> list[StreamItem]:
    """Surgeries of the given objects; D.. are doctors, the others are patients."""
    return [
        event("surgery", [(o, DOCTOR if o.startswith("D") else PATIENT) for o in objects], position)
        for position, objects in enumerate(events, start=1)
    ]


def lru(capacity: int) -> BufferConfig:
    return BufferConfig(capacity=capacity, heuristic=HeuristicConfig(name="lru"))


def bounded(obj: int, div: int = 1000, **params: Any) -> OnlineOCPT:
    """A_ocpt with LRU everywhere, where only B_obj and B_div can become full."""
    buffers = {**{spec.name: lru(1000) for spec in OnlineOCPT.buffer_specs}, "obj": lru(obj), "div": lru(div)}
    return OnlineOCPT(buffers, params)


def index(algorithm: OnlineOCPT, activity: str, object_type: str) -> set[tuple[str, ...]]:
    """The object sets in B_div for an activity and an object type."""
    return {objects for a, ot, objects in algorithm.buffers["div"].keys() if (a, ot) == (activity, object_type)}


def test_the_empty_stream() -> None:
    assert run(OnlineOCPT(), []).root.notation() == "τ"


# The divergence index


def test_the_divergence_index_of_the_surgery_example() -> None:
    algorithm = bounded(obj=10)
    current = Run(algorithm)
    stream = surgery(("D1", "PatA"), ("D2", "PatB"), ("D2", "PatC"))
    for item in stream[:2]:
        current.step(item)
    assert index(algorithm, "surgery", DOCTOR) == {("D1",), ("D2",)}
    assert algorithm.relations().div == frozenset()
    current.step(stream[2])
    assert algorithm.relations().div == {("surgery", DOCTOR)}
    assert index(algorithm, "surgery", DOCTOR) == set()  # not needed any more
    assert index(algorithm, "surgery", PATIENT) == {("PatA",), ("PatB",), ("PatC",)}


def test_divergence_is_never_revoked() -> None:
    algorithm = bounded(obj=10)
    run(algorithm, surgery(("D2", "PatB"), ("D2", "PatC"), ("D1", "PatA"), ("D1", "PatA")))
    assert algorithm.relations().div == {("surgery", DOCTOR)}
    assert index(algorithm, "surgery", DOCTOR) == set()


def test_object_sets_are_unordered() -> None:
    algorithm = bounded(obj=10)
    run(algorithm, surgery(("D2", "D5", "PatB"), ("PatC", "D5", "D2")))
    assert algorithm.relations().div == {("surgery", DOCTOR)}


def test_sets_with_objects_that_are_not_buffered_are_not_indexed() -> None:
    # The event has three doctors, but only two objects fit into B_obj.
    algorithm = bounded(obj=2)
    run(algorithm, surgery(("D1", "D2", "D3")))
    assert index(algorithm, "surgery", DOCTOR) == set()


def test_evictions_from_the_divergence_index_hide_divergence() -> None:
    stream = surgery(("D2", "PatB"), ("D1", "PatA"), ("D2", "PatC"))
    full, small = bounded(obj=10), bounded(obj=10, div=2)
    run(full, stream)
    run(small, stream)
    assert full.relations().div == {("surgery", DOCTOR)}
    assert small.relations().div == frozenset()


# Bounded runs


@pytest.mark.parametrize("capacity", [1, 2, 5])
def test_every_capacity_yields_a_tree(capacity: int) -> None:
    for seed in range(10):
        algorithm = OnlineOCPT({spec.name: lru(capacity) for spec in OnlineOCPT.buffer_specs})
        current = Run(algorithm)
        for item in random_stream(seed):
            current.step(item)
            assert all(len(buffer) <= capacity for buffer in algorithm.buffers.values())
            graph = algorithm.graph()
            assert {a for edge in graph.edges for a in edge} | graph.starts | graph.ends <= graph.activities
            current.model()


# Coupled removal


@pytest.mark.parametrize("coupled", [True, False])
def test_evicting_an_object_deletes_every_set_that_contains_it(coupled: bool) -> None:
    algorithm = bounded(obj=3, coupled_removal=coupled)
    current = Run(algorithm)
    for item in surgery(("D2", "D5", "PatA"), ("D5", "PatB")):
        current.step(item)
    assert index(algorithm, "surgery", DOCTOR) == ({("D5",)} if coupled else {("D2", "D5"), ("D5",)})
    # Inserting PatB has evicted D2, which is as old as PatA but precedes it in the order.
    assert set(algorithm.buffers["obj"].keys()) == {"D5", "PatA", "PatB"}


def test_evicting_another_object_of_the_event_keeps_the_entry() -> None:
    # PatB is evicted by PatC, but {D2} stays: D2 with PatC is the divergence to be found.
    algorithm = bounded(obj=2)
    run(algorithm, surgery(("D2", "PatB"), ("D2", "PatC")))
    assert set(algorithm.buffers["obj"].keys()) == {"D2", "PatC"}
    assert algorithm.relations().div == {("surgery", DOCTOR)}


def test_the_other_buffers_keep_what_an_evicted_object_contributed() -> None:
    coupled, uncoupled = bounded(obj=4), bounded(obj=4, coupled_removal=False)
    run(coupled, running_example())
    run(uncoupled, running_example())
    for name in ("obj", "arc", "start", "end", "rel"):
        assert coupled.buffers[name].content == uncoupled.buffers[name].content


def test_evictions_from_the_divergence_index_delete_nothing() -> None:
    algorithm = bounded(obj=10, div=1)
    run(algorithm, surgery(("D1", "PatA"), ("D2", "PatB")))
    assert len(algorithm.buffers["div"]) == 1
    assert set(algorithm.buffers["obj"].keys()) == {"D1", "D2", "PatA", "PatB"}


@pytest.mark.parametrize("capacity", [1, 2, 4, 8])
def test_the_index_only_refers_to_buffered_objects(capacity: int) -> None:
    for seed in range(10):
        algorithm = bounded(obj=capacity)
        current = Run(algorithm)
        for item in random_stream(seed):
            current.step(item)
            referenced = {o for _, _, objects in algorithm.buffers["div"].keys() for o in objects}
            assert referenced <= set(algorithm.buffers["obj"].keys())


def test_without_premature_evictions_coupled_removal_does_not_change_the_model() -> None:
    compared = 0
    for seed in range(60):
        for capacity in (5, 6, 7, 8):
            coupled, uncoupled = bounded(obj=capacity), bounded(obj=capacity, coupled_removal=False)
            monitor = BufferMonitor(coupled)
            stream = random_stream(seed)
            run(coupled, stream)
            run(uncoupled, stream)
            stats = monitor.stats["obj"]
            if stats.evictions and not stats.premature:
                compared += 1
                assert coupled.relations() == uncoupled.relations()
                assert coupled.graph() == uncoupled.graph()
    assert compared >= 20


# Count filter


def orders(*activities: str) -> list[StreamItem]:
    """One order per activity, each with a single event."""
    return [event(activity, [(f"o{index}", ORDER)], index) for index, activity in enumerate(activities)]


@pytest.mark.parametrize(
    ("min_share", "starts"),
    [(0, {"a", "b"}), (0.1, {"a", "b"}), (0.11, {"a"}), (0.9, {"a"}), (0.91, set()), (1, set())],
)
def test_rare_starts_are_filtered(min_share: float, starts: set[str]) -> None:
    algorithm = bounded(obj=100, min_share=min_share)
    run(algorithm, orders(*"aaaaaaaaab"))
    assert algorithm.graph().starts == starts


def test_rare_ends_are_filtered() -> None:
    # "a" ends nine lifecycles, "b" and "c" one each. All objects but the last are evicted.
    algorithm = bounded(obj=1, min_share=0.2)
    run(algorithm, orders(*"aaaaaaaaabc"))
    assert algorithm.graph().ends == {"a"}


def test_shares_are_computed_per_object_type() -> None:
    # "b" is rare among all starts, but the only start of items.
    algorithm = bounded(obj=100, min_share=0.5)
    run(algorithm, [*orders(*"aaaaaaaaa"), event("b", [("i1", ITEM)], 10)])
    assert algorithm.graph().starts == {"a", "b"}


def test_filtered_activities_stay_in_the_graph() -> None:
    algorithm = bounded(obj=100, min_share=0.2)
    run(algorithm, orders(*"aaaaaaaaab"))
    assert algorithm.graph().activities == {"a", "b"}
