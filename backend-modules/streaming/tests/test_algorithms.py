import time

import pytest
from ocelescope import OCEL
from ocelescope.resource.default.petri_net import ArcType
from support import EXAMPLE_KEY_ORDER, ITEM, LOG_PATH, ORDER, random_stream, running_example, totem_edge_cases

from ocelescope_module_streaming.algorithms import (
    DirectlyFollows,
    DirectlyFollowsPrime,
    LissOCDFG,
    LissOCPN,
    LissTotem,
    OnlineOCPT,
)
from ocelescope_module_streaming.framework import (
    ALGORITHMS,
    HEURISTICS,
    BufferConfig,
    HeuristicConfig,
    InvalidConfig,
    Run,
    StreamingAlgorithm,
    run,
)
from ocelescope_module_streaming.models import OCPetriNet, Totem, ocdfg_elements
from ocelescope_module_streaming.stream import O2OUpdate, StreamItem, event
from ocelescope_module_streaming.stream.ocel import ocel_stream


def running_example_df() -> dict[str, set[tuple[str, ...]]]:
    """The directly-follows model of S_ex: the arcs, first and last activities of its objects."""
    return {
        "arcs": {("place", "pay", ORDER), ("pay", "ship", ORDER), ("place", "pick", ITEM), ("pick", "ship", ITEM)},
        "starts": {(ORDER, "place"), (ITEM, "place")},
        "ends": {(ORDER, "ship"), (ORDER, "place"), (ITEM, "ship"), (ITEM, "place")},
    }


def lru(capacity: int) -> BufferConfig:
    return BufferConfig(capacity=capacity, heuristic=HeuristicConfig(name="lru"))


def test_algorithms_are_registered() -> None:
    assert set(ALGORITHMS) == {"liss_ocdfg", "liss_ocpn", "liss_totem", "ocpt"}
    assert {"fifo", "lru", "lfu", "lfu_da", "random", "lifecycle"} <= set(HEURISTICS)


# A_df


def test_unbounded_df_run_yields_the_model_of_the_example() -> None:
    model = run(DirectlyFollows(unbounded=True), running_example())
    assert ocdfg_elements(model) == running_example_df()


def test_df_bounded_run_of_the_paper() -> None:
    # Example "Bounded Run": capacity 4 and LRU for B_obj, 10 and LRU for the others.
    buffers = {"obj": lru(4), "arc": lru(10), "start": lru(10), "end": lru(10)}
    algorithm = DirectlyFollows(buffers, key_order=EXAMPLE_KEY_ORDER)
    model = run(algorithm, running_example())
    expected = running_example_df()
    expected["starts"].add((ORDER, "pay"))  # the false start activity of o2
    assert ocdfg_elements(model) == expected


def test_df_with_lifecycle_yields_the_same_model() -> None:
    lifecycle = HeuristicConfig(name="lifecycle", params={"end_lifetime": 0.1, "c_hist": 10})
    buffers = {"obj": BufferConfig(capacity=4, heuristic=lifecycle), "arc": lru(10), "start": lru(10), "end": lru(10)}
    lru_model = run(DirectlyFollows({**buffers, "obj": lru(4)}), running_example())
    assert ocdfg_elements(run(DirectlyFollows(buffers), running_example())) == ocdfg_elements(lru_model)


def test_lifecycle_needs_a_buffer_with_activities() -> None:
    with pytest.raises(InvalidConfig):
        DirectlyFollows({"arc": BufferConfig(capacity=4, heuristic=HeuristicConfig(name="lifecycle"))})


# OC-DFG of Liss et al.


def test_liss_arc_rows_of_the_first_event() -> None:
    # Table 2 of Liss et al.: one row per object with frequency 1/4 and no duration.
    algorithm = LissOCDFG()
    current = Run(algorithm)
    current.step(event("Place order", [("c1", "Customer"), ("o1", "Order"), ("i1", "Item"), ("i2", "Item")], 1))
    rows = list(algorithm.buffers["arcs"].values())
    assert [(r.source, r.target, r.obj, r.frequency, r.duration) for r in rows] == [
        (None, "Place order", o, 0.25, None) for o in ("c1", "o1", "i1", "i2")
    ]


def test_unbounded_liss_ocdfg_has_the_arcs_and_starts_of_the_example() -> None:
    model = ocdfg_elements(run(LissOCDFG(unbounded=True), running_example()))
    expected = running_example_df()
    assert model["arcs"] == expected["arcs"]
    assert model["starts"] == expected["starts"]
    assert model["ends"] == {(ORDER, "ship"), (ITEM, "ship")}


def test_liss_arc_frequencies_are_bounded_by_the_arc_buffer() -> None:
    model = run(LissOCDFG({"arcs": BufferConfig(capacity=3)}), running_example())
    assert sum(e.count for e in model.edges if e.source is not None and e.target is not None) <= 3


def orders(*activities: str) -> list[StreamItem]:
    """The events of a single order."""
    return [event(activity, [("o1", ORDER)], position) for position, activity in enumerate(activities, start=1)]


def endpoints(stream: list[StreamItem], arc_rows: int | None = None) -> tuple[set[str], set[str]]:
    """The start and end activities, if the arc buffer keeps the given number of rows."""
    buffers = {} if arc_rows is None else {"arcs": BufferConfig(capacity=arc_rows)}
    elements = ocdfg_elements(run(LissOCDFG(buffers), stream))
    return {a for _, a in elements["starts"]}, {a for _, a in elements["ends"]}


def test_liss_activities_without_incoming_arcs_are_starts() -> None:
    # Only b -> c and c -> d are buffered, and the row of the first activity a is evicted.
    assert endpoints(orders("a", "b", "c", "d"), arc_rows=2) == ({"b"}, {"d"})


def test_liss_cycles_have_a_start_and_an_end() -> None:
    # a starts, but the cycle of a and b is never left. Its most frequent activity is the end.
    assert endpoints(orders("a", "b", "a", "b", "a")) == ({"a"}, {"a"})
    assert endpoints(orders("a", "a")) == ({"a"}, {"a"})
    # Without the row of the first activity, the cycle is not entered either. b is more frequent.
    assert endpoints(orders("a", "b", "a", "b"), arc_rows=3) == ({"b"}, {"b"})


def test_liss_cycles_that_are_entered_or_left_need_no_endpoint_there() -> None:
    assert endpoints(orders("s", "a", "b", "a", "b", "e")) == ({"s"}, {"e"})


def test_liss_cyclic_parts_without_a_cycle_through_all_activities_have_an_end() -> None:
    # No simple cycle contains a, b and c, as a is visited in between.
    assert endpoints(orders("s", "a", "b", "a", "c", "a")) == ({"s"}, {"a"})


# OCPN of Liss et al.


def connected(net: OCPetriNet) -> set[tuple[str, str, str]]:
    """The triples (object type, a, b) of activities that are connected by a place."""
    labels = {t.name: t.label for t in net.transitions}
    triples = set()
    for place in net.places:
        before = [labels[arc.source] for arc in net.arcs if arc.target == place.name]
        after = [labels[arc.target] for arc in net.arcs if arc.source == place.name]
        triples |= {(place.object_type, a, b) for a in before for b in after if a and b}
    return triples


def variable_arcs(net: OCPetriNet) -> set[tuple[str, str]]:
    """The pairs (object type, activity) with variable arcs; each has only variable arcs."""
    types, labels = {p.name: p.object_type for p in net.places}, {t.name: t.label for t in net.transitions}
    kinds: dict[tuple[str, str], set[ArcType]] = {}
    for arc in net.arcs:
        place, transition = (arc.source, arc.target) if arc.source in types else (arc.target, arc.source)
        if label := labels[transition]:
            kinds.setdefault((types[place], label), set()).add(arc.type)
    assert all(len(found) == 1 for found in kinds.values())
    return {pair for pair, found in kinds.items() if found == {ArcType.VARIABLE}}


def test_liss_event_activity_rows() -> None:
    # Table 3 of Liss et al., after the first two events.
    algorithm = LissOCPN()
    current = Run(algorithm)
    for item in liss_example()[:2]:
        current.step(item)
    assert list(algorithm.buffers["event_activity"].values()) == [
        ("Place order", "Customer", True),
        ("Place order", "Order", True),
        ("Place order", "Item", False),
        ("Pick item", "Order", True),
        ("Pick item", "Item", True),
    ]


def test_liss_ocpn_uses_the_buffers_of_the_ocdfg() -> None:
    for seed in range(10):
        ocdfg = LissOCDFG({"objects": lru(5), "arcs": lru(20)})
        ocpn = LissOCPN({"objects": lru(5), "arcs": lru(20)})
        run(ocdfg, random_stream(seed))
        run(ocpn, random_stream(seed))
        for name in ("objects", "arcs"):
            assert ocpn.buffers[name].content == ocdfg.buffers[name].content


def test_liss_ocpn_merges_the_nets_at_their_activities() -> None:
    stream = [
        event("place", [("o1", ORDER), ("i1", ITEM), ("i2", ITEM)], 1),
        event("pick", [("i1", ITEM)], 2),
        event("pick", [("i2", ITEM)], 3),
        event("ship", [("o1", ORDER), ("i1", ITEM), ("i2", ITEM)], 4),
    ]
    net = run(LissOCPN(unbounded=True), stream)
    assert sorted(t.label for t in net.transitions if t.label) == ["pick", "place", "ship"]
    assert connected(net) == {(ORDER, "place", "ship"), (ITEM, "place", "pick"), (ITEM, "pick", "ship")}
    assert variable_arcs(net) == {(ITEM, "place"), (ITEM, "ship")}
    types = {place.name: place.object_type for place in net.places}
    assert sorted(types[name] for name in net.initial_marking) == [ITEM, ORDER]
    assert sorted(types[name] for name in net.final_marking) == [ITEM, ORDER]


@pytest.mark.parametrize(("threshold", "is_variable"), [(0.4, False), (0.5, True), (1, True)])
def test_liss_variable_arcs_depend_on_the_share_of_single_objects(threshold: float, is_variable: bool) -> None:
    # One of two events has a single item. The share may be equal to the threshold, as in the
    # implementation of Liss et al.
    stream = [event("place", [("i1", ITEM)], 1), event("place", [("i2", ITEM), ("i3", ITEM)], 2)]
    net = run(LissOCPN(params={"single_threshold": threshold}), stream)
    assert variable_arcs(net) == ({(ITEM, "place")} if is_variable else set())


def test_liss_ocpn_of_the_empty_stream() -> None:
    net = run(LissOCPN(), [])
    assert (net.places, net.transitions, net.arcs) == ([], [], [])


@pytest.mark.parametrize("capacity", [1, 3, 10, 40])
def test_liss_ocpn_covers_every_buffered_activity(capacity: int) -> None:
    for seed in range(10):
        algorithm = LissOCPN({spec.name: lru(capacity) for spec in LissOCPN.buffer_specs})
        current = Run(algorithm)
        for item in random_stream(seed):
            current.step(item)
            rows = list(algorithm.buffers["arcs"].values())
            net = current.model()
            types = {place.name: place.object_type for place in net.places}
            labels = {t.name: t.label for t in net.transitions}
            found = {(types[a.source], labels[a.target]) for a in net.arcs if a.source in types}
            assert {pair for pair in found if pair[1]} == {
                (row.object_type, activity) for row in rows for activity in (row.source, row.target) if activity
            }
            assert len(net.initial_marking) == len(net.final_marking) == len({row.object_type for row in rows})


def test_liss_ocpn_is_deterministic(ocel: OCEL) -> None:
    with ocel_stream(ocel, LissOCPN.stream) as stream:
        items = [item for _, item in zip(range(2000), stream, strict=False)]
    models = [run(LissOCPN(), items) for _ in range(2)]
    assert models[0].visualize().nodes and models[0].arcs == models[1].arcs


def test_ocpn_coupled_removal_by_object_type() -> None:
    algorithm = LissOCPN({"event_activity": BufferConfig(capacity=1)}, params={"coupled_removal": "object_types"})
    run(algorithm, liss_example())
    # Only the row of Label is left in the event-activity buffer.
    assert {state.object_type for state in algorithm.buffers["objects"].values()} == {"Shipping label"}
    assert {row.object_type for row in algorithm.buffers["arcs"].values()} == {"Shipping label"}


# TOTeM of Liss et al.


def liss_example() -> list[StreamItem]:
    """The running example of Liss et al. (Table 1), with day d as timestamp d."""
    return [
        event("Place order", [("c1", "Customer"), ("o1", "Order"), ("i1", "Item"), ("i2", "Item")], 1),
        event("Pick item", [("o1", "Order"), ("i2", "Item")], 2),
        event("Pick item", [("o1", "Order"), ("i1", "Item")], 3),
        event("Package", [("o1", "Order"), ("p1", "Parcel")], 4),
        event("Label", [("l1", "Shipping label")], 5),
        StreamItem(O2OUpdate("l1", "Shipping label", "labeled", "p1", "Parcel"), 6),
    ]


def edges_of(model: Totem) -> dict[tuple[str, str], tuple[str | None, str | None, str | None]]:
    return {(e.source, e.target): (e.temporal, e.log_cardinality, e.event_cardinality) for e in model.edges}


def test_liss_log_and_event_cardinality_rows_of_the_first_event() -> None:
    # Table 5 of Liss et al.
    algorithm = LissTotem()
    Run(algorithm).step(liss_example()[0])
    log = sorted(r.types + r.objects for r in algorithm.buffers["log_cardinality"].values())
    assert log == [
        ("Customer", "Item", "c1", "i1"),
        ("Customer", "Item", "c1", "i2"),
        ("Customer", "Order", "c1", "o1"),
        ("Item", "Order", "i1", "o1"),
        ("Item", "Order", "i2", "o1"),
    ]
    cards = {(r.source, r.target): r.cardinalities for r in algorithm.buffers["event_cardinality"].values()}
    assert cards[("Order", "Item")] == {"1..*", "0..*"}
    assert cards[("Order", "Customer")] == {"1", "0..1", "1..*", "0..*"}
    assert len(cards) == 6


def test_liss_totem_of_the_running_example() -> None:
    edges = edges_of(run(LissTotem(unbounded=True), liss_example()))
    assert edges[("Order", "Item")] == ("during_inv", "1..*", "0..*")
    assert edges[("Item", "Order")] == ("during", "1", "1")
    assert edges[("Shipping label", "Parcel")][1:] == ("1", "0")
    assert edges[("Parcel", "Shipping label")][0] == "precedes"
    assert ("Customer", "Parcel") not in edges


def test_tau_relaxes_the_relations() -> None:
    # Two of three orders have one item, so 1 holds for two thirds of them.
    stream = [
        event("place", [("o1", ORDER), ("i1", ITEM)], 1),
        event("place", [("o2", ORDER), ("i2", ITEM)], 2),
        event("place", [("o3", ORDER), ("i3", ITEM), ("i4", ITEM)], 3),
    ]
    strict = edges_of(run(LissTotem(unbounded=True), stream))
    relaxed = edges_of(run(LissTotem(params={"tau": 0.6}, unbounded=True), stream))
    assert strict[(ORDER, ITEM)][1] == "1..*"
    assert relaxed[(ORDER, ITEM)][1] == "1"


def test_totem_counts_an_object_once_per_relation() -> None:
    # As in Löseke's implementation, e1 counts twice, so the event has several employees.
    edges = edges_of(run(LissTotem(unbounded=True), totem_edge_cases()))
    assert edges[(ORDER, "employee")][2] == "0..*"
    assert edges[("employee", ORDER)][2] == "1"


def test_totem_pairs_without_lifespans_only_satisfy_parallel() -> None:
    # i1 lies within o1, but i2 occurs in no event, so during holds for half of the pairs only.
    edges = edges_of(run(LissTotem(unbounded=True), totem_edge_cases()))
    assert edges[(ITEM, ORDER)][0] == "parallel"
    relaxed = edges_of(run(LissTotem(params={"tau": 0.5}, unbounded=True), totem_edge_cases()))
    assert relaxed[(ITEM, ORDER)][0] == "during"


# Replays of the bundled log


@pytest.fixture(scope="module")
def ocel():
    log = OCEL.read_duckdb(LOG_PATH, read_only=True)
    yield log
    log.close()


@pytest.mark.parametrize(
    "cls", [DirectlyFollows, DirectlyFollowsPrime, LissOCDFG, LissOCPN, LissTotem, OnlineOCPT], ids=lambda c: c.key
)
@pytest.mark.parametrize("heuristic", ["fifo", "lru", "lfu", "lfu_da", "random", "lifecycle"])
def test_replays_stay_within_their_capacities(ocel: OCEL, cls: type[StreamingAlgorithm], heuristic: str) -> None:
    buffers = {}
    for spec in cls.buffer_specs:
        name = heuristic if spec.lifecycle_values or heuristic != "lifecycle" else "lru"
        buffers[spec.name] = BufferConfig(capacity=100, heuristic=HeuristicConfig(name=name))
    algorithm = cls(buffers)
    current = Run(algorithm)
    started = time.perf_counter()
    with ocel_stream(ocel, cls.stream) as stream:
        for item in stream:
            current.step(item)
            if current.position % 5000 == 0:
                assert all(len(b) <= 100 for b in algorithm.buffers.values())
                current.model()
    assert time.perf_counter() - started < 60
    assert current.model() is not None


# Coupled removal (buffer synchronization of Liss et al.)


def test_ocdfg_coupled_removal_by_object() -> None:
    algorithm = LissOCDFG(
        {"objects": BufferConfig(capacity=2), "arcs": BufferConfig(capacity=100)},
        params={"coupled_removal": "objects"},
    )
    run(algorithm, running_example())
    objects = set(algorithm.buffers["objects"].keys())
    assert {row.obj for row in algorithm.buffers["arcs"].values()} <= objects


def test_ocdfg_without_coupled_removal_keeps_rows_of_evicted_objects() -> None:
    algorithm = LissOCDFG({"objects": BufferConfig(capacity=2), "arcs": BufferConfig(capacity=100)})
    run(algorithm, running_example())
    assert len(algorithm.buffers["arcs"]) == 14


def test_totem_coupled_removal_by_object_type() -> None:
    algorithm = LissTotem(
        {
            "lifespans": BufferConfig(capacity=100),
            "log_cardinality": BufferConfig(capacity=100),
            "event_cardinality": BufferConfig(capacity=1),
        },
        params={"coupled_removal": "object_types"},
    )
    run(algorithm, liss_example())
    # The last event (Label) leaves only Shipping label in the event-cardinality buffer, so the
    # other types are deleted from the other buffers.
    types = {span.object_type for span in algorithm.buffers["lifespans"].values()}
    assert types <= {"Shipping label"}
    assert all(set(row.types) <= {"Shipping label", "Parcel"} for row in algorithm.buffers["log_cardinality"].values())


def test_coupled_removal_keeps_capacities(ocel: OCEL) -> None:
    for key, mode in [
        ("liss_ocdfg", "objects"),
        ("liss_ocpn", "objects"),
        ("liss_ocpn", "object_types"),
        ("liss_totem", "objects"),
        ("liss_totem", "object_types"),
    ]:
        cls = ALGORITHMS[key]
        algorithm = cls({spec.name: BufferConfig(capacity=100) for spec in cls.buffer_specs}, {"coupled_removal": mode})
        with ocel_stream(ocel, cls.stream) as stream:
            for _, item in zip(range(5000), stream, strict=False):
                Run(algorithm).step(item)
        assert all(len(buffer) <= 100 for buffer in algorithm.buffers.values())
