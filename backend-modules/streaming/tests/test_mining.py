import random

import pytest
from pm4py import discover_process_tree_inductive
from pm4py.objects.dfg.obj import DFG
from pm4py.objects.process_tree.obj import ProcessTree
from pydantic import ValidationError

from ocelescope_module_streaming.mining import build_ocpt, mine
from ocelescope_module_streaming.models import OCPT, DF2Graph, OCPTNode, Relations


def graph(edges: list[tuple[str, str]], starts: str, ends: str, activities: str = "") -> DF2Graph:
    names = {a for edge in edges for a in edge} | set(starts) | set(ends) | set(activities)
    return DF2Graph(frozenset(names), frozenset(edges), frozenset(starts), frozenset(ends))


def activities_of(node: OCPTNode) -> set[str]:
    return {leaf.activity for leaf in node.leaves() if leaf.activity is not None}


def notation(tree: ProcessTree) -> str:
    if tree.operator is None:
        return tree.label or "τ"
    symbol = {"->": "→", "X": "×", "+": "∧", "*": "↺"}[tree.operator.value]
    return f"{symbol}({', '.join(map(notation, tree.children))})"


# The inductive miner


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        (graph([("a", "b"), ("b", "c")], "a", "c"), "→(a, b, c)"),
        (graph([], "ab", "ab"), "×(a, b)"),
        (graph([("a", "b"), ("b", "a")], "ab", "ab"), "∧(a, b)"),
        (graph([("a", "b"), ("b", "a")], "a", "a"), "↺(a, b)"),
        (graph([("a", "b"), ("b", "c"), ("a", "c")], "a", "c"), "→(a, ×(τ, b), c)"),
        (graph([], "", ""), "τ"),
    ],
)
def test_cuts(given: DF2Graph, expected: str) -> None:
    assert mine(given).notation() == expected


def test_without_a_cut_the_result_is_a_flower() -> None:
    tree = mine(graph([("a", "b"), ("b", "c"), ("c", "a")], "abc", "abc"))
    assert tree.kind == "loop" and activities_of(tree) == {"a", "b", "c"}


@pytest.mark.parametrize(
    "given",
    [graph([], "", "x"), graph([("a", "b")], "a", "bx"), graph([("a", "b")], "", "b"), graph([("a", "b")], "", "")],
)
def test_activities_that_are_not_reached_by_a_start(given: DF2Graph) -> None:
    # Plain PM4Py fails on all of these with an IndexError.
    assert activities_of(mine(given)) == given.activities


def test_mining_never_fails_and_keeps_every_connected_activity() -> None:
    rng = random.Random(0)
    for _ in range(500):
        names = "abcdef"[: rng.randint(1, 6)]
        density = rng.choice([0.1, 0.25, 0.5])
        edges = [(a, b) for a in names for b in names if rng.random() < density]
        starts = "".join(a for a in names if rng.random() < rng.choice([0, 0.2, 0.5]))
        ends = "".join(a for a in names if rng.random() < rng.choice([0, 0.2, 0.5]))
        given = graph(edges, starts, ends)
        assert activities_of(mine(given)) == given.activities


def test_the_result_is_that_of_pm4py_wherever_pm4py_succeeds() -> None:
    rng, compared = random.Random(1), 0
    for _ in range(300):
        edges = sorted({(a, b) for a in "abcde" for b in "abcde" if rng.random() < 0.3})
        dfg = DFG(dict.fromkeys(edges, 1), {"a": 1}, {"e": 1})
        try:
            expected = discover_process_tree_inductive(dfg)
        except IndexError:
            continue
        compared += 1
        assert mine(graph(edges, "a", "e")).notation() == notation(expected)
    assert compared > 100


def test_activities_unknown_to_the_miner_are_left_out() -> None:
    assert activities_of(mine(graph([("a", "b")], "a", "b", activities="abx"))) == {"a", "b"}


# The OCPT


def test_leaves_are_annotated_with_all_related_types() -> None:
    relations = Relations(
        rel=frozenset({("place", "customer"), ("place", "item"), ("place", "order"), ("pay", "order")}),
        con=frozenset({("place", "item")}),
        div=frozenset({("place", "customer")}),
        deficient=frozenset({("pay", "order")}),
    )
    given = DF2Graph(frozenset({"place", "pay"}), frozenset({("place", "pay")}), frozenset({"place"}), frozenset())
    place, pay = build_ocpt(given, relations).root.leaves()
    # "order" is related to place without any further property.
    assert (place.rel, place.con, place.div) == (["customer", "item", "order"], ["item"], ["customer"])
    assert (pay.rel, pay.deficient, pay.div) == (["order"], ["order"], [])


def test_the_miner_can_be_exchanged() -> None:
    nothing = Relations(frozenset(), frozenset(), frozenset(), frozenset())
    ocpt = build_ocpt(graph([("a", "b")], "a", "b"), nothing, miner=lambda _: OCPTNode(kind="tau"))
    assert ocpt.root.notation() == "τ"


@pytest.mark.parametrize(
    "node",
    [
        {"kind": "activity"},
        {"kind": "tau", "activity": "a"},
        {"kind": "sequence"},
        {"kind": "loop", "children": [{"kind": "tau"}]},
        {"kind": "tau", "children": [{"kind": "tau"}]},
    ],
)
def test_malformed_nodes_are_rejected(node: dict) -> None:
    with pytest.raises(ValidationError):
        OCPTNode.model_validate(node)


def test_ocpts_are_serialized_and_drawn() -> None:
    leaf = OCPTNode(kind="activity", activity="a", rel=["item", "order"], div=["item"])
    ocpt = OCPT(root=OCPTNode(kind="sequence", children=[leaf, OCPTNode(kind="tau")]))
    assert OCPT.model_validate(ocpt.model_dump()) == ocpt
    drawn = ocpt.visualize()
    labels = [" ".join((node.label or "").split()) for node in drawn.nodes]
    assert labels == ["→", "a • item (div) • order", "τ"]
    assert len(drawn.edges) == 2


def test_leaves_list_one_object_type_per_line() -> None:
    leaf = OCPTNode(kind="activity", activity="place order", rel=["customer order", "item"], con=["item"])
    drawn = OCPT(root=leaf).visualize().nodes[0]
    # The viewer only wraps at ordinary spaces, so these separate the lines.
    lines = (drawn.label or "").split(" ")
    assert [" ".join(line.split()) for line in lines] == ["place order", "• customer order", "• item (con)"]
    assert len({len(line) for line in lines}) == 1
