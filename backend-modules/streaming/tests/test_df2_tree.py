import random

import pytest
from pm4py import discover_process_tree_inductive
from pm4py.objects.dfg.obj import DFG
from pm4py.objects.process_tree.obj import ProcessTree

from ocelescope_module_streaming.models import OCPTNode
from ocelescope_module_streaming.offline_algorithms.df2 import DF2Graph, Relations, build_ocpt, mine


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


def test_the_example_of_icpm_2024() -> None:
    # The DF² graph of Fig. 6 leads to the OCPT of Fig. 3.
    request, charge, reorder, send = "Request", "Charge", "Reorder", "Send Out"
    edges = {(request, charge), (request, reorder), (request, send), (reorder, send)}
    edges |= {(charge, reorder), (reorder, charge), (charge, send), (send, charge)}
    activities = frozenset({request, charge, reorder, send})
    given = DF2Graph(activities, frozenset(edges), frozenset({request}), frozenset({charge, send}))
    assert mine(given).notation() == "→(Request, ∧(Charge, →(×(τ, Reorder), Send Out)))"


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


# From the graph to the OCPT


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
