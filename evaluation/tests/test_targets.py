"""The offline miners agree with the unbounded runs, which see the whole stream as well.

The offline miners evaluate the model definitions on the whole stream, independently of the
buffers, so this checks both sides. A_df' is the exception: it only learns end activities from
evictions, so its unbounded run has none.
"""

import pytest
from ocelescope_module_streaming.algorithms import TotemParams
from ocelescope_module_streaming.framework import BufferConfig, HeuristicConfig, algorithm_class
from ocelescope_module_streaming.stream import StreamItem
from oracles.ocdfg import offline_liss_ocdfg
from oracles.ocpt import offline_ocpt
from oracles.totem import offline_totem
from support import LOG_PATH, random_stream, running_example, totem_edge_cases

from streaming_evaluation.config import AlgorithmSpec
from streaming_evaluation.logs import load_stream
from streaming_evaluation.pipeline import compute_baseline, create, evaluate
from streaming_evaluation.targets import TARGETS, UnknownTarget, target_for

ORACLES = {"liss_ocdfg": offline_liss_ocdfg, "liss_totem": offline_totem, "ocpt": offline_ocpt}
"""The offline miners that the unbounded runs must equal; the OCPN differs from its offline model by
design (see `oracles/ocpn.py`)."""
EXACT = list(ORACLES)


def without_footprints(monkeypatch: pytest.MonkeyPatch) -> None:
    """Replaces the footprint scores, which need the Rust tool, by perfect ones."""
    from streaming_evaluation.footprint import Footprint
    from streaming_evaluation.targets import ocpt

    monkeypatch.setattr(ocpt, "compare_footprints", lambda model, reference: Footprint(1, 1, 1, 1))


def structural(key: str, stream: list[StreamItem] | tuple[StreamItem, ...]) -> dict[str, float]:
    """The structural scores of the unbounded run against the offline miner."""
    spec, target = AlgorithmSpec(key=key), target_for(key)
    unbounded = create(spec)
    measures, _ = evaluate(unbounded, stream, target, ORACLES[key](stream, unbounded.params))
    return {name: value for name, value in measures.items() if name.startswith(("precision.", "recall."))}


@pytest.mark.parametrize("key", EXACT)
@pytest.mark.parametrize("seed", range(5))
def test_the_unbounded_run_equals_offline(key: str, seed: int, monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    assert set(structural(key, random_stream(seed)).values()) == {1.0}


def test_the_unbounded_totem_equals_offline_on_its_edge_cases() -> None:
    # An object under two qualifiers, and a related object that occurs in no event.
    assert set(structural("liss_totem", totem_edge_cases()).values()) == {1.0}


@pytest.mark.skipif(not LOG_PATH.exists(), reason="the container-logistics log is missing")
@pytest.mark.parametrize("key", EXACT)
def test_the_unbounded_run_equals_offline_on_a_real_log(key: str, monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    stream = load_stream(LOG_PATH, algorithm_class(key).stream)
    assert set(structural(key, stream).values()) == {1.0}


def test_evictions_are_measured(monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    stream = running_example()
    spec, target = AlgorithmSpec(key="ocpt"), target_for("ocpt")
    lru = HeuristicConfig(name="lru")
    buffers = {name: BufferConfig(capacity=100, heuristic=lru) for name in ("arc", "start", "end", "rel", "div")}
    buffers["obj"] = BufferConfig(capacity=4, heuristic=lru)
    reference = compute_baseline(stream, spec).reference
    measures, peaks = evaluate(create(spec, buffers), stream, target, reference)
    # The bounded example run: o2 is evicted prematurely, which adds the false start activity pay.
    assert measures["evictions.obj"] == 3 and measures["premature.obj"] == 1
    assert measures["precision.starts"] == 0.5 and measures["recall.starts"] == 1
    assert peaks["obj"] == 4


@pytest.mark.parametrize("key", ["liss_ocdfg", "liss_ocpn", "liss_totem", "ocpt"])
def test_the_unbounded_run_is_the_reference(key: str, monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    base = compute_baseline(random_stream(0), AlgorithmSpec(key=key))
    scores = {
        m: v for m, v in base.unbounded.measures.items() if m.startswith(("precision.", "recall.", "structural."))
    }
    assert set(scores.values()) == {1.0}


def test_the_offline_ocdfg_of_the_running_example() -> None:
    dfg = offline_liss_ocdfg(running_example())
    starts = {(e.object_type, e.target) for e in dfg.edges if e.source is None}
    ends = {(e.object_type, e.source) for e in dfg.edges if e.target is None}
    assert starts == {("order", "place"), ("item", "place")}
    # Activities without outgoing arcs; o3 and i3 ending with place do not make place an end.
    assert ends == {("order", "ship"), ("item", "ship")}


def test_the_offline_totem_of_the_running_example() -> None:
    totem = offline_totem(running_example(), TotemParams())
    edges = {(e.source, e.target): e for e in totem.edges}
    assert totem.object_types == ["item", "order"]
    # Every order has exactly one item and vice versa; o3 and i3 also start together.
    assert edges[("order", "item")].log_cardinality == "1"
    assert edges[("order", "item")].event_cardinality == "0..1"


def test_every_registered_algorithm_has_a_target() -> None:
    assert set(TARGETS) == {"liss_ocdfg", "liss_ocpn", "liss_totem", "ocpt"}
    with pytest.raises(UnknownTarget):
        target_for("nope")
