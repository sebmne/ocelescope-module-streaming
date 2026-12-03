"""Footprint scores of OCPTs (rust4pm through tools/footprint)."""

from pathlib import Path

import pytest
from ocelescope_module_streaming.models import OCPT, OCPTNode
from ocelescope_module_streaming.offline_algorithms.df2 import offline_ocpt
from support import running_example

from streaming_evaluation.footprint import Footprint, FootprintError, compare_footprints, footprint_tool, to_rust4pm

needs_tool = pytest.mark.skipif(not footprint_tool().exists(), reason="tools/footprint is not built")


def leaf(activity: str, div: bool = False) -> OCPTNode:
    return OCPTNode(kind="activity", activity=activity, rel=["order"], div=["order"] if div else [])


def sequence(*children: OCPTNode) -> OCPT:
    return OCPT(root=OCPTNode(kind="sequence", children=list(children)))


# Footprints


def test_trees_are_converted_for_rust4pm() -> None:
    loop = OCPTNode(kind="loop", children=[leaf("a", div=True), OCPTNode(kind="tau")])
    operator = to_rust4pm(OCPT(root=loop))["root"]["Operator"]
    assert operator["operator_type"] == {"Loop": None}
    activity, tau = (child["Leaf"] for child in operator["children"])
    assert activity["activity_label"] == {"Activity": "a"}
    assert (activity["related_ob_types"], activity["divergent_ob_types"]) == (["order"], ["order"])
    assert tau["activity_label"] == "Tau"
    assert len({operator["uuid"], activity["uuid"], tau["uuid"]}) == 3


@needs_tool
def test_equal_trees_have_perfect_scores() -> None:
    ocpt = offline_ocpt(running_example())
    assert compare_footprints(ocpt, ocpt) == Footprint(1, 1, 1, 1)


@needs_tool
def test_the_direction_of_fitness_and_precision() -> None:
    # The concurrent tree also allows b before a, which the reference does not.
    reference = sequence(leaf("a"), leaf("b"))
    model = OCPT(root=OCPTNode(kind="concurrency", children=[leaf("a"), leaf("b")]))
    looser = compare_footprints(model, reference)
    assert looser.control_fitness == 1 and looser.control_precision < 1
    stricter = compare_footprints(reference, model)
    assert stricter.control_fitness < 1 and stricter.control_precision == 1


@needs_tool
def test_a_missing_divergence_lowers_the_fitness() -> None:
    scores = compare_footprints(sequence(leaf("a"), leaf("b")), sequence(leaf("a", div=True), leaf("b")))
    assert scores.multiplicity_fitness < 1


@needs_tool
def test_invalid_trees_are_rejected() -> None:
    # Two invalid trees would have perfect scores in rust4pm. The model class forbids such trees.
    invalid = OCPT.model_construct(root=OCPTNode.model_construct(kind="loop", children=[leaf("a")]))
    with pytest.raises(FootprintError, match="not valid"):
        compare_footprints(invalid, invalid)


def test_a_missing_tool_is_reported(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("OCPT_FOOTPRINT", str(tmp_path / "missing"))
    with pytest.raises(FootprintError, match="cargo build"):
        compare_footprints(sequence(leaf("a")), sequence(leaf("a")))
