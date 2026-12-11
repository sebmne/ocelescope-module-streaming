from itertools import pairwise, product

import pytest
from ocelescope_module_streaming.algorithms.helpers.inductive_miner import mine
from ocelescope_module_streaming.models import DF2Graph, Relations
from ocelescope_module_streaming.stream import Event, O2OUpdate, StreamItem, event, tobj
from oracles.ocpt import offline_df2, offline_ocpt
from support import ITEM, ORDER, random_stream, running_example

DOCTOR, PATIENT = "doctor", "patient"


def surgery(*events: tuple[str, ...]) -> list[StreamItem]:
    """Surgeries of the given objects; D.. are doctors, the others are patients."""
    return [
        event("surgery", [(o, DOCTOR if o.startswith("D") else PATIENT) for o in objects], position)
        for position, objects in enumerate(events, start=1)
    ]


SURGERY = surgery(("D1", "PatA"), ("D2", "PatB"), ("D2", "PatC"))
"""Table 1 of Mühlmeyer et al. (BPMW 2026)."""


def relations(stream: list[StreamItem]) -> Relations:
    return offline_df2(stream)[1]


def graph(stream: list[StreamItem]) -> DF2Graph:
    return offline_df2(stream)[0]


def place(*objects: str) -> StreamItem:
    return event("place", [(o, ORDER if o.startswith("o") else ITEM) for o in objects], 0)


# Directly-follows


def test_directly_follows_of_the_running_example() -> None:
    found = graph(running_example())
    assert found.edges == {("place", "pay"), ("pay", "ship"), ("place", "pick"), ("pick", "ship")}
    assert found.starts == {"place"}
    # o3 and i3 are still at "place".
    assert found.ends == {"ship", "place"}


def test_objects_are_distinguished_by_their_traces_not_by_their_events() -> None:
    stream = [place("o1"), place("o2"), event("pay", [("o1", ORDER)], 1)]
    assert graph(stream).edges == {("place", "pay")}


def test_repeated_relations_count_once() -> None:
    # The same object under two qualifiers takes part once, without a self-loop.
    stream = [event("place", [("o1", ORDER), ("o1", ORDER)], 1)]
    assert graph(stream).edges == frozenset()
    assert relations(stream).con == frozenset()


# Relations


def test_surgery_diverges_for_doctors_only() -> None:
    assert relations(SURGERY).div == {("surgery", DOCTOR)}
    assert relations(SURGERY[:2]).div == frozenset()


def test_divergence_needs_equal_sets_of_the_type() -> None:
    # D2 takes part twice, but {D2} and {D2, D5} are different sets of doctors.
    assert relations(surgery(("D2", "PatB"), ("D2", "D5", "PatC"))).div == frozenset()
    assert relations(surgery(("D2", "D5", "PatB"), ("D2", "D5", "PatC"))).div == {("surgery", DOCTOR)}


def test_repeating_the_same_objects_does_not_diverge() -> None:
    assert relations(surgery(("D2", "PatB"), ("D2", "PatB"))).div == frozenset()


def test_divergence_is_found_if_the_other_type_is_missing() -> None:
    assert relations(surgery(("D2", "PatB"), ("D2",))).div == {("surgery", DOCTOR)}


@pytest.mark.parametrize(
    "stream",
    [[place("o1", "i1"), place("o2")], [place("o2"), place("o1", "i1")]],
    ids=["missing later", "missing first"],
)
def test_deficiency_in_both_orders(stream: list[StreamItem]) -> None:
    assert relations(stream).deficient == {("place", ITEM)}


def test_convergence() -> None:
    assert relations([place("o1", "i1", "i2")]).con == {("place", ITEM)}


def test_relations_agree_with_the_definitions_on_all_small_logs() -> None:
    # Every log of two or three events of one activity over two orders and two items.
    universe = [(), ("o1",), ("o2",), ("i1",), ("o1", "i1"), ("o1", "i2"), ("o2", "i1"), ("o1", "i1", "i2")]
    for size in (2, 3):
        for objects in product([o for o in universe if o], repeat=size):
            found = relations([place(*o) for o in objects])
            for prefix, object_type in (("o", ORDER), ("i", ITEM)):
                pair = ("place", object_type)
                typed = [frozenset(o for o in event if o.startswith(prefix)) for event in objects]
                related = any(typed)
                diverges = any(
                    typed[i] and typed[i] == typed[j] and set(objects[i]) != set(objects[j])
                    for i in range(size)
                    for j in range(size)
                )
                assert (pair in found.rel) == related
                assert (pair in found.con) == any(len(t) > 1 for t in typed)
                assert (pair in found.deficient) == (related and not all(typed))
                assert (pair in found.div) == diverges


# DF² graph and OCPT


def test_divergent_edges_are_left_out_of_the_graph() -> None:
    # D2 performs surgery twice in a row, but surgery diverges for doctors.
    found = graph(SURGERY)
    assert found.edges == frozenset()
    assert found.starts == found.ends == found.activities == {"surgery"}


def test_an_edge_stays_if_the_type_diverges_for_one_of_its_activities() -> None:
    stream = [*SURGERY, event("report", [("D2", DOCTOR)], 4)]
    assert graph(stream).edges == {("surgery", "report")}


def test_an_edge_stays_if_another_type_supports_it() -> None:
    stream = [*SURGERY, event("surgery", [("D2", DOCTOR), ("PatC", PATIENT)], 4)]
    assert graph(stream).edges == {("surgery", "surgery")}


def test_every_object_contributes_its_first_and_last_activity() -> None:
    # The forklift is first and last seen at "weigh". By ICPM 2024, "weigh" would be neither a start
    # nor an end, since the container connects it to the other events.
    stream = [
        event("load", [("c1", "container")], 1),
        event("weigh", [("c1", "container"), ("f1", "forklift")], 2),
        event("store", [("c1", "container")], 3),
    ]
    assert (graph(stream).starts, graph(stream).ends) == ({"load", "weigh"}, {"weigh", "store"})


def test_an_end_without_edges_is_mined() -> None:
    # Resources and sites diverge for a and b, so there is no edge, and b is an end but no start.
    # Plain PM4Py fails on this graph with an IndexError.
    pairs = list(product(("r1", "r2"), ("s1", "s2")))
    stream = [event(a, [(r, "resource"), (s, "site")], i) for i, (a, (r, s)) in enumerate(product("ab", pairs))]
    assert graph(stream) == DF2Graph(frozenset("ab"), frozenset(), frozenset("a"), frozenset("b"))
    assert mine(graph(stream)).notation() == "×(a, b)"


@pytest.mark.parametrize("seed", range(60))
def test_the_graph_agrees_with_its_definition(seed: int) -> None:
    stream = random_stream(seed)
    found, relations = offline_df2(stream)
    log = [(item.x.activity, {(o.id, o.type) for o in tobj(item)}) for item in stream if isinstance(item.x, Event)]
    traces = {o: [a for a, objects in log if o in objects] for _, all_objects in log for o in all_objects}
    assert found.activities == {a for a, _ in log}
    assert found.starts == {trace[0] for trace in traces.values()}
    assert found.ends == {trace[-1] for trace in traces.values()}
    assert found.edges == {
        (a, b)
        for (_, ot), trace in traces.items()
        for a, b in pairwise(trace)
        if (a, ot) not in relations.div or (b, ot) not in relations.div
    }


def test_ocpt_of_the_running_example() -> None:
    ocpt = offline_ocpt(running_example()).tree
    leaves = {leaf.activity: leaf for leaf in ocpt.root.leaves() if leaf.activity}
    assert set(leaves) == {"place", "pick", "pay", "ship"}
    assert leaves["place"].rel == [ITEM, ORDER]
    assert leaves["pick"].rel == [ITEM]


def test_items_other_than_events_are_ignored() -> None:
    update = StreamItem(O2OUpdate("o1", ORDER, "contains", "i1", ITEM), 0)
    assert offline_df2([update, *running_example()]) == offline_df2(running_example())
    assert offline_df2([event("idle", [], 0), *running_example()]) == offline_df2(running_example())


def test_the_empty_log() -> None:
    assert offline_ocpt([]).tree.root.notation() == "τ"
