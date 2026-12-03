from collections import Counter

import pytest
from support import EXAMPLE_KEY_ORDER, ITEM, ORDER, random_stream, running_example

from ocelescope_module_streaming.algorithms import DirectlyFollows, DirectlyFollowsPrime
from ocelescope_module_streaming.framework import BufferConfig, HeuristicConfig, Record, Run, run
from ocelescope_module_streaming.models import ocdfg_elements


def with_objects(capacity: int, heuristic: str = "lru") -> dict[str, BufferConfig]:
    """B_obj with the given capacity; the other buffers never evict."""
    others = {name: BufferConfig(capacity=1000) for name in ("arc", "start", "end")}
    return {**others, "obj": BufferConfig(capacity=capacity, heuristic=HeuristicConfig(name=heuristic))}


def test_without_evictions_there_are_no_end_activities() -> None:
    algorithm = DirectlyFollowsPrime(unbounded=True)
    model = ocdfg_elements(run(algorithm, running_example()))
    assert model["ends"] == set()
    assert model == {**ocdfg_elements(run(DirectlyFollows(unbounded=True), running_example())), "ends": set()}


def test_the_bounded_run_of_the_paper() -> None:
    # Example "Bounded Run": s7 evicts o2 (at "place") and o1 (at "ship"), s8 evicts i1 (at "ship").
    algorithm = DirectlyFollowsPrime(with_objects(4), key_order=EXAMPLE_KEY_ORDER)
    model = ocdfg_elements(run(algorithm, running_example()))
    assert dict(algorithm.buffers["end"].items()) == {(ORDER, "place"): 1, (ORDER, "ship"): 1, (ITEM, "ship"): 1}
    assert model["starts"] == {(ORDER, "place"), (ITEM, "place"), (ORDER, "pay")}


def test_the_end_buffer_is_written_exactly_on_evictions() -> None:
    algorithm = DirectlyFollowsPrime(with_objects(3))
    evicted: list[Record] = []
    ends: list[Record] = []
    algorithm.buffers["obj"].listeners.append(lambda r: evicted.append(r) if r.kind == "evict" else None)
    algorithm.buffers["end"].listeners.append(ends.append)
    run(algorithm, random_stream(0))
    assert evicted
    assert [r.kind for r in ends] == ["ins"] * len(evicted)
    assert [r.key for r in ends] == [(r.value.object_type, r.value.activity) for r in evicted]


@pytest.mark.parametrize("heuristic", ["fifo", "lru", "lfu", "lifecycle"])
@pytest.mark.parametrize("capacity", [1, 3, 6])
def test_the_relation_to_a_df(heuristic: str, capacity: int) -> None:
    # After every item, A_df equals A_df' with the last activities of the buffered objects added.
    for seed in range(10):
        df = Run(DirectlyFollows(with_objects(capacity, heuristic)))
        prime = Run(DirectlyFollowsPrime(with_objects(capacity, heuristic)))
        for item in random_stream(seed):
            df.step(item)
            prime.step(item)
            expected, actual = df.algorithm.buffers, prime.algorithm.buffers
            for name in ("obj", "arc", "start"):
                assert actual[name].content == expected[name].content
            unfinished = Counter(tuple(entry) for entry in actual["obj"].values())
            assert Counter(actual["end"].content) + unfinished == Counter(expected["end"].content)


def test_an_event_with_more_objects_than_fit() -> None:
    algorithm = DirectlyFollowsPrime(with_objects(1))
    run(algorithm, running_example()[:1])  # place o1, i1
    assert list(algorithm.buffers["obj"].keys()) == ["i1"]
    assert dict(algorithm.buffers["end"].items()) == {(ORDER, "place"): 1}
