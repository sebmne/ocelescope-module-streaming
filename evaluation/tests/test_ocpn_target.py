"""The OCPN target: its elements, its offline model and its gap to the unbounded run."""

from collections.abc import Sequence

import pytest
from ocelescope.resource.default.petri_net import Arc, ArcType, PetriNet, Place, Transition
from ocelescope_module_streaming.algorithms.helpers.inductive_miner import inductive_miner
from ocelescope_module_streaming.algorithms.liss_ocpn import MINER_PARAMETERS, LissOCPN
from ocelescope_module_streaming.framework import BufferConfig, HeuristicConfig
from ocelescope_module_streaming.framework.run import run
from ocelescope_module_streaming.models import OCPetriNet, build_ocpn
from ocelescope_module_streaming.stream import Event, StreamItem, tobj
from oracles import ocpn
from oracles.ocpn import offline_ocpn
from support import LOG_PATH, random_stream, running_example

from streaming_evaluation.config import AlgorithmSpec
from streaming_evaluation.logs import load_stream
from streaming_evaluation.pipeline import compute_baseline, create, evaluate
from streaming_evaluation.targets import target_for
from streaming_evaluation.targets.ocpn import compare_ocpns, ocpn_elements


def net(places: dict[str, str], transitions: dict[str, str | None], arcs: list[tuple[str, str, bool]]) -> PetriNet:
    result = PetriNet()
    for name, object_type in places.items():
        result.add_place(Place(name=name, object_type=object_type))
    for name, label in transitions.items():
        result.add_transition(Transition(name=name, label=label))
    for source, target, variable in arcs:
        result.add_arc(Arc(source=source, target=target, type=ArcType.VARIABLE if variable else ArcType.NORMAL))
    return result


def test_pairs_pass_through_silent_transitions_but_not_other_types() -> None:
    model = net(
        {"p1": "order", "p2": "order", "q": "item"},
        {"a": "A", "tau": None, "b": "B", "c": "C"},
        [
            ("a", "p1", True),
            ("p1", "tau", False),
            ("tau", "p2", False),
            ("p2", "b", False),
            ("b", "q", False),
            ("q", "c", False),
        ],
    )
    elements = ocpn_elements(model)
    assert elements["pairs"] == {("order", "A", "B"), ("item", "B", "C")}
    assert elements["variable"] == {("order", "A")}


def liss_net_with_object_starts_and_ends(stream: Sequence[StreamItem]) -> OCPetriNet:
    """The net of Liss et al. if their start and end activities were those of the objects."""
    algorithm = LissOCPN(None, None, unbounded=True)
    run(algorithm, stream)
    arcs, starts, last, types = set(), set(), {}, {}
    for item in stream:
        if isinstance(item.x, Event):
            for o in tobj(item):
                if o.id in last:
                    arcs.add((o.type, last[o.id], item.x.activity))
                else:
                    starts.add((o.type, item.x.activity))
                last[o.id], types[o.id] = item.x.activity, o.type
    ends = {(types[o], activity) for o, activity in last.items()}
    trees = {
        ot: inductive_miner(
            [(a, b) for t, a, b in arcs if t == ot],
            [a for t, a in starts if t == ot],
            [a for t, a in ends if t == ot],
            MINER_PARAMETERS,
        )
        for ot in {t for t, _ in starts}
    }
    return build_ocpn(trees, algorithm.variable())


def test_the_offline_pairs_are_those_of_the_liss_net_with_object_starts_and_ends(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Mined from the directly-follows graphs, as by Liss et al.; Ocelescope mines the logs.
    monkeypatch.setattr(ocpn, "MINER_VARIANT", "imd")
    for seed in range(5):
        stream = random_stream(seed)
        reference = ocpn_elements(offline_ocpn(stream, LissOCPN.Params()))
        assert ocpn_elements(liss_net_with_object_starts_and_ends(stream))["pairs"] == reference["pairs"]


@pytest.mark.skipif(not LOG_PATH.exists(), reason="the logistics log is missing")
def test_the_offline_net_is_the_liss_net_with_object_starts_and_ends_on_a_real_log() -> None:
    # All events of an activity have objects of the same types, so the variable arcs agree as well.
    stream = load_stream(LOG_PATH, LissOCPN.stream)
    measures = compare_ocpns(liss_net_with_object_starts_and_ends(stream), offline_ocpn(stream, LissOCPN.Params()))
    assert measures["structural.f1"] == 1.0


@pytest.mark.skipif(not LOG_PATH.exists(), reason="the logistics log is missing")
def test_the_variable_threshold_is_inclusive_as_for_liss() -> None:
    stream = load_stream(LOG_PATH, LissOCPN.stream)
    for threshold in (0.0, 0.5, 1.0):
        params = LissOCPN.Params(single_threshold=threshold)
        algorithm = LissOCPN(None, params, unbounded=True)
        run(algorithm, stream)
        assert ocpn_elements(offline_ocpn(stream, params))["variable"] == algorithm.variable()


def test_a_bounded_run_is_compared() -> None:
    stream = running_example()
    spec, target = AlgorithmSpec(key="liss_ocpn"), target_for("liss_ocpn")
    lru = HeuristicConfig(name="lru")
    buffers = {name: BufferConfig(capacity=2, heuristic=lru) for name in (spec.name for spec in LissOCPN.buffer_specs)}
    measures, _ = evaluate(create(spec, buffers), stream, target, compute_baseline(stream, spec).reference)
    assert set(measures) >= {"structural.f1", "precision.pairs", "recall.variable"}
    assert 0 <= measures["structural.f1"] <= 1
