"""A_ocpt against the offline DF² miner: without evictions, and without premature ones, its DF² graph
and activity-type relations equal those of the offline miner."""

from collections.abc import Iterator
from itertools import pairwise
from typing import Any

import pytest
from ocelescope import OCEL
from ocelescope_module_streaming.algorithms import OnlineOCPT
from ocelescope_module_streaming.framework import BufferConfig, BufferMonitor, HeuristicConfig, Run, run
from ocelescope_module_streaming.stream import Event, O2OUpdate, StreamItem, event, tobj
from ocelescope_module_streaming.stream.ocel import ocel_stream
from oracles.ocpt import offline_df2, offline_ocpt
from support import ITEM, LOG_PATH, ORDER, random_stream, running_example


def lru(capacity: int) -> BufferConfig:
    return BufferConfig(capacity=capacity, heuristic=HeuristicConfig(name="lru"))


def bounded(obj: int, div: int = 1000, **params: Any) -> OnlineOCPT:
    """A_ocpt with LRU everywhere, where only B_obj and B_div can become full."""
    buffers = {**{spec.name: lru(1000) for spec in OnlineOCPT.buffer_specs}, "obj": lru(obj), "div": lru(div)}
    return OnlineOCPT(buffers, params)


def object_traces(stream: list[StreamItem]) -> list[tuple[str, list[str]]]:
    """The object type and the activities of each object."""
    traces: dict[tuple[str, str], list[str]] = {}
    for item in stream:
        if isinstance(item.x, Event):
            for o in tobj(item):
                traces.setdefault((o.type, o.id), []).append(item.x.activity)
    return [(object_type, trace) for (object_type, _), trace in traces.items()]


def assert_equals_offline(algorithm: OnlineOCPT, prefix: list[StreamItem]) -> None:
    """The buffers equal the arcs, first and last activities of the object traces. The relations
    and the DF² graph equal those of the offline miner."""
    traces = object_traces(prefix)
    assert set(algorithm.buffers["arc"].keys()) == {(a, b, ot) for ot, t in traces for a, b in pairwise(t)}
    assert set(algorithm.buffers["start"].keys()) == {(ot, t[0]) for ot, t in traces}
    assert set(algorithm.buffers["end"].keys()) == {(ot, t[-1]) for ot, t in traces}
    assert (algorithm.graph(), algorithm.relations()) == offline_df2(prefix)


# Equality with the offline miner


@pytest.mark.parametrize("seed", range(20))
def test_the_unbounded_run_equals_the_offline_miner_after_every_item(seed: int) -> None:
    stream = random_stream(seed)
    current = Run(OnlineOCPT(unbounded=True))
    for position, item in enumerate(stream, start=1):
        current.step(item)
        assert_equals_offline(current.algorithm, stream[:position])  # type: ignore[arg-type]


@pytest.fixture(scope="module")
def log() -> Iterator[list[StreamItem]]:
    ocel = OCEL.read_duckdb(LOG_PATH, read_only=True)
    with ocel_stream(ocel, OnlineOCPT.stream) as items:
        yield list(items)
    ocel.close()


def test_the_unbounded_run_equals_the_offline_miner_on_prefixes_of_the_log(log: list[StreamItem]) -> None:
    algorithm = OnlineOCPT(unbounded=True)
    current = Run(algorithm)
    checked = {len(log) // 10, len(log) // 4, len(log) // 2, len(log)}
    for position, item in enumerate(log, start=1):
        current.step(item)
        if position in checked:
            assert_equals_offline(algorithm, log[:position])


def test_the_unbounded_run_yields_the_offline_tree(log: list[StreamItem]) -> None:
    assert run(OnlineOCPT(unbounded=True), log) == offline_ocpt(log).tree


@pytest.mark.parametrize("coupled", [True, False])
def test_without_premature_evictions_the_bounded_run_equals_the_offline_miner(coupled: bool) -> None:
    compared = 0
    for seed in range(60):
        for capacity in (5, 6, 7, 8):
            algorithm = bounded(obj=capacity, coupled_removal=coupled)
            monitor = BufferMonitor(algorithm)
            stream = random_stream(seed)
            run(algorithm, stream)
            stats = monitor.stats["obj"]
            if stats.evictions and not stats.premature:
                compared += 1
                assert_equals_offline(algorithm, stream)
    assert compared >= 20


def test_items_other_than_events_and_events_without_objects_are_ignored() -> None:
    ignored = [StreamItem(O2OUpdate("o1", ORDER, "contains", "i1", ITEM), 0), event("idle", [], 0)]
    algorithm = OnlineOCPT(unbounded=True)
    run(algorithm, [*ignored, *running_example()])
    assert_equals_offline(algorithm, running_example())
