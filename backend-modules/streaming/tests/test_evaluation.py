import sys
from pathlib import Path

import pytest
from support import LOG_PATH, random_stream, running_example

from ocelescope_module_streaming.algorithms import OnlineOCPT
from ocelescope_module_streaming.evaluation import (
    Footprint,
    FootprintError,
    Score,
    compare_footprints,
    compare_online,
    to_rust4pm,
)
from ocelescope_module_streaming.evaluation.__main__ import main
from ocelescope_module_streaming.evaluation.footprint import footprint_tool
from ocelescope_module_streaming.framework import BufferConfig, Run
from ocelescope_module_streaming.models import OCPT, OCPTNode
from ocelescope_module_streaming.offline import offline_ocpt

needs_tool = pytest.mark.skipif(not footprint_tool().exists(), reason="tools/footprint is not built")


def leaf(activity: str, div: bool = False) -> OCPTNode:
    return OCPTNode(kind="activity", activity=activity, rel=["order"], div=["order"] if div else [])


def sequence(*children: OCPTNode) -> OCPT:
    return OCPT(root=OCPTNode(kind="sequence", children=list(children)))


# Precision and recall


def test_scores() -> None:
    score = Score.of({1, 2, 3}, {2, 3, 4, 5})
    assert score == Score(correct=2, extra=1, missing=2)
    assert (score.precision, score.recall) == (2 / 3, 1 / 2)


def test_scores_of_empty_sets() -> None:
    nothing, something = frozenset[int](), {1}
    assert (Score.of(nothing, nothing).precision, Score.of(nothing, nothing).recall) == (1, 1)
    assert (Score.of(nothing, something).precision, Score.of(nothing, something).recall) == (1, 0)
    assert (Score.of(something, nothing).precision, Score.of(something, nothing).recall) == (0, 1)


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


# Online vs. offline


def test_the_unbounded_run_differs_from_offline_only_in_the_ends() -> None:
    comparison = compare_online(OnlineOCPT(unbounded=True), random_stream(1), footprints=False)
    for name, score in comparison.scores.items():
        assert score.extra == 0
        assert (score.missing > 0) == (name == "ends")
    assert comparison.footprint is None


def test_the_peak_number_of_object_references() -> None:
    algorithm = OnlineOCPT({"obj": BufferConfig(capacity=4), "div": BufferConfig(capacity=5)})
    stream, expected = random_stream(2), 0
    probe = Run(OnlineOCPT({"obj": BufferConfig(capacity=4), "div": BufferConfig(capacity=5)}))
    for item in stream:
        probe.step(item)
        references = sum(len(objects) for _, _, objects in probe.algorithm.buffers["div"].keys())
        expected = max(expected, references)
    comparison = compare_online(algorithm, stream, footprints=False)
    # The listener also sees the states within an item.
    assert expected <= comparison.peak_references <= expected + 4
    assert comparison.buffers["div"].peak <= 5


@needs_tool
def test_online_and_offline_trees_are_compared() -> None:
    comparison = compare_online(OnlineOCPT(unbounded=True), running_example())
    # Without end activities the miner finds fewer skips, so the online tree allows less.
    assert comparison.footprint is not None
    assert comparison.footprint.control_precision == comparison.footprint.multiplicity_precision == 1
    assert comparison.footprint.control_fitness < 1


def test_the_command_line(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(sys, "argv", ["evaluation", str(LOG_PATH), "--obj", "300", "--no-footprints"])
    main()
    output = capsys.readouterr().out
    # The numbers of issue #5 for container logistics.
    assert "c_obj = 300" in output
    assert "B_obj: 13693 evictions (111 premature), peak 300 entries" in output
    assert "div    precision 1.000  recall 1.000" in output
