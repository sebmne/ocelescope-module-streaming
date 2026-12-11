"""Buffers, heuristics and runs against the definitions of the paper.

Each heuristic is compared with a reference that evaluates its formula on all records of the
buffer, stored explicitly, and breaks ties by the natural order of the keys.
"""

import random
from collections import Counter
from collections.abc import Mapping
from typing import Any, NamedTuple

import pytest
from pydantic import ValidationError
from support import EXAMPLE_KEY_ORDER, running_example

import ocelescope_module_streaming.heuristics  # noqa: F401  (registers the heuristics)
from ocelescope_module_streaming.framework import (
    Buffer,
    BufferConfig,
    BufferMonitor,
    BufferSpec,
    Clock,
    CoupledRemoval,
    FillSeries,
    HeuristicConfig,
    InvalidConfig,
    Run,
    StreamingAlgorithm,
    make_heuristic,
    natural_order,
)
from ocelescope_module_streaming.heuristics import LifecycleParams, expected_lifetime
from ocelescope_module_streaming.heuristics.cache import RandomReplacement
from ocelescope_module_streaming.stream import Event, StreamItem, tobj


def make_buffer(name: str, capacity: int | None, clock: Clock | None = None, **params: Any) -> Buffer[Any, Any]:
    clock = clock or Clock()
    heuristic = make_heuristic(HeuristicConfig(name=name, params=params), capacity, clock)
    return Buffer("b", capacity, heuristic, clock)


def scanned_selection(name: str, buffer: Buffer[Any, Any]) -> Any:
    """The key the definition of the heuristic selects, by scanning all candidates: what FIFO, LRU and
    the lifecycle heuristic computed before they indexed their keys."""
    h: Any = buffer.heuristic
    if name in ("fifo", "lru"):
        positions = h.first if name == "fifo" else h.last
        return min(positions.leading(), key=h.order)
    totals: Counter[str] = Counter()
    for (object_type, _), count in h.histogram.items():
        totals[object_type] += count
    scores = {}
    for key, value in buffer.items():
        pair = (str(value[0]), str(value[1]))
        life = expected_lifetime(h.histogram.get(pair, 0), totals[pair[0]], h.lifecycle_params.end_lifetime)
        scores[key] = (buffer.clock.position - h.last[key]) / life
    best = max(scores.values())
    return min((key for key, score in scores.items() if score == best), key=h.order)


@pytest.mark.parametrize("name", ["fifo", "lru", "lifecycle"])
@pytest.mark.parametrize("seed", range(20))
def test_indexed_selection_equals_scanning_all_candidates(name: str, seed: int) -> None:
    # Many insertions per position, as an event inserts many keys, re-insertions, deletions and
    # changing values: the indexed heuristics must still select what the scan selects.
    rng, clock = random.Random(seed), Clock()
    buffer = make_buffer(name, rng.randint(1, 12), clock)
    compared = 0
    for _ in range(600):
        if rng.random() < 0.3:
            clock.advance()
        key = (rng.randint(0, 3), f"k{rng.randint(0, 25)}")
        if rng.random() < 0.1:
            buffer.delete(key)
            continue
        value = (f"t{rng.randint(0, 2)}", f"a{rng.randint(0, 3)}")
        if key not in buffer.content and buffer.full:
            expected = scanned_selection(name, buffer)
            evicted = buffer.content[expected]
            assert buffer.heuristic.select(buffer.content, clock.position) == expected
            assert buffer.ins(key, value) == (expected, evicted)
            compared += 1
        else:
            buffer.ins(key, value)
    assert compared > 50


# Buffer semantics


def test_ins_sets_values_until_the_capacity_is_reached() -> None:
    buffer = make_buffer("fifo", 2)
    assert buffer.ins("a", 1) is None
    assert buffer.ins("b", 2) is None
    assert buffer.ins("a", 3) is None  # a buffered key never evicts
    assert dict(buffer.items()) == {"a": 3, "b": 2}


def test_ins_into_a_full_buffer_evicts_the_selected_key() -> None:
    buffer = make_buffer("fifo", 2)
    buffer.ins("a", 1)
    buffer.ins("b", 2)
    assert buffer.ins("c", 3) == ("a", 1)
    assert dict(buffer.items()) == {"b": 2, "c": 3}


def test_the_capacity_is_never_exceeded() -> None:
    clock = Clock()
    buffer = make_buffer("lru", 5, clock)
    rng = random.Random(1)
    for _ in range(500):
        clock.advance()
        buffer.ins(rng.randrange(20), 0)
        assert len(buffer) <= 5


def test_unbounded_buffers_never_evict() -> None:
    buffer = make_buffer("fifo", None)
    for key in range(100):
        assert buffer.ins(key, key) is None
    assert len(buffer) == 100


def test_capacity_must_be_positive() -> None:
    with pytest.raises(ValueError):
        make_buffer("fifo", 0)
    with pytest.raises(ValidationError):
        BufferConfig(capacity=0)


def test_memory_counts_private_buffers() -> None:
    assert make_buffer("fifo", 10).memory == 20
    # The lifecycle heuristic has the per-key buffer and the histogram, whose LFU has its own.
    assert make_buffer("lifecycle", 10, c_hist=5).memory == 10 + 10 + 5 + 5


# Heuristics against their definitions


class Records:
    """All records of a buffer, stored explicitly, from which the reference computes p(k)."""

    def __init__(self) -> None:
        self.records: list[tuple[str, Any, Any, int]] = []

    def listen(self, record: Any) -> None:
        self.records.append((record.kind, record.key, record.value, record.position))

    def insertions(self) -> dict[Any, list[tuple[int, Any]]]:
        """The insertions (position, value) of each buffered key since it entered."""
        result: dict[Any, list[tuple[int, Any]]] = {}
        for kind, key, value, position in self.records:
            if kind in ("evict", "del"):
                result.pop(key, None)
            else:
                result.setdefault(key, []).append((position, value))
        return result


def _norm(values: Mapping[Any, float]) -> dict[Any, float]:
    low, high = min(values.values()), max(values.values())
    return {k: 0.0 if high == low else (v - low) / (high - low) for k, v in values.items()}


def reference(name: str, insertions: dict[Any, list[tuple[int, Any]]]) -> Any:
    first = {k: r[0][0] for k, r in insertions.items()}
    last = {k: r[-1][0] for k, r in insertions.items()}
    count = {k: len(r) for k, r in insertions.items()}
    if name == "fifo":
        return min(insertions, key=lambda k: (first[k], natural_order(k)))
    if name == "lru":
        return min(insertions, key=lambda k: (last[k], natural_order(k)))
    if name == "lfu":
        return min(insertions, key=lambda k: (count[k], natural_order(k)))
    if name == "lfu_da":
        nf, nc = _norm(first), _norm(count)
        return min(insertions, key=lambda k: (nf[k] + nc[k], natural_order(k)))
    raise ValueError(name)


@pytest.mark.parametrize("name", ["fifo", "lru", "lfu", "lfu_da"])
@pytest.mark.parametrize("seed", range(5))
def test_cache_heuristics_match_their_definition(name: str, seed: int) -> None:
    clock = Clock()
    buffer = make_buffer(name, 8, clock)
    records = Records()
    buffer.listeners.append(records.listen)
    rng = random.Random(seed)
    for _ in range(300):
        clock.advance()
        for _ in range(rng.randrange(1, 4)):
            key = rng.randrange(25)
            expected = None
            if key not in buffer and buffer.full:
                expected = reference(name, records.insertions())
            evicted = buffer.ins(key, None)
            assert (evicted[0] if evicted else None) == expected


@pytest.mark.parametrize("seed", range(4))
def test_lfu_da_matches_its_definition_with_deletions_and_many_counts(seed: int) -> None:
    # LFU-DA scores one key per count; this needs many counts, many keys entering at the same
    # position (ties on f_k), deletions, and enough steps for its heaps to be rebuilt.
    clock = Clock()
    buffer = make_buffer("lfu_da", 40, clock)
    records = Records()
    buffer.listeners.append(records.listen)
    rng = random.Random(seed)
    hot = list(range(12))
    for step in range(3000):
        clock.advance()
        for _ in range(rng.randrange(1, 7)):
            key = rng.choice(hot) if rng.random() < 0.5 else rng.randrange(200)
            if rng.random() < 0.08:
                buffer.delete(key)
                continue
            expected = None
            if key not in buffer and buffer.full:
                expected = reference("lfu_da", records.insertions())
            evicted = buffer.ins(key, None)
            assert (evicted[0] if evicted else None) == expected, step


def test_random_is_seeded_and_selects_buffered_keys() -> None:
    def evictions(seed: int) -> list[Any]:
        buffer = make_buffer("random", 4, seed=seed)
        return [buffer.ins(key, None) for key in range(50)]

    assert evictions(3) == evictions(3)
    assert evictions(3) != evictions(4)


@pytest.mark.parametrize("seed", range(4))
def test_random_evicts_a_buffered_key_with_deletions(seed: int) -> None:
    buffer = make_buffer("random", 30, seed=seed)
    rng = random.Random(seed)
    for _ in range(5000):
        key = rng.randrange(120)
        if rng.random() < 0.1:
            buffer.delete(key)
            continue
        before = set(buffer.keys())
        evicted = buffer.ins(key, None)
        if evicted is not None:
            assert evicted[0] in before and evicted[0] != key
        heuristic = buffer.heuristic
        assert isinstance(heuristic, RandomReplacement)
        assert sorted(heuristic._keys) == sorted(buffer.keys())


def test_random_evicts_every_key_equally_often() -> None:
    counts: Counter[str] = Counter()
    for seed in range(4000):
        buffer = make_buffer("random", 4, seed=seed)
        for key in "abcd":
            buffer.ins(key, None)
        buffer.delete("b")
        buffer.ins("b", None)
        evicted = buffer.ins("e", None)
        assert evicted is not None
        counts[evicted[0]] += 1
    assert set(counts) == set("abcd")
    assert all(900 < n < 1100 for n in counts.values())


class Seen(NamedTuple):
    object_type: str
    activity: str


def test_lifecycle_matches_its_definition() -> None:
    params = LifecycleParams(end_lifetime=0.1, c_hist=6)
    clock = Clock()
    buffer = make_buffer("lifecycle", 6, clock, **params.model_dump())
    records = Records()
    buffer.listeners.append(records.listen)
    rng = random.Random(7)
    for _ in range(400):
        clock.advance()
        key = rng.randrange(20)
        value = Seen("ab"[key % 2], rng.choice("xyz"))
        if key not in buffer and buffer.full:
            insertions = records.insertions()
            # The histogram: LFU-bounded counts of the (ot, a) values of the evict records.
            hist = Buffer(
                "h", params.c_hist, make_heuristic(HeuristicConfig(name="lfu"), params.c_hist, Clock()), Clock()
            )
            for kind, _, evicted, _ in records.records:
                if kind == "evict":
                    pair = (evicted.object_type, evicted.activity)
                    hist.ins(pair, hist.get(pair, 0) + 1)

            def life(v: Seen, hist: Buffer[Any, Any] = hist) -> float:
                n = sum(c for (ot, _), c in hist.items() if ot == v.object_type)
                return expected_lifetime(hist.get((v.object_type, v.activity), 0), n, params.end_lifetime)

            score = {k: (clock.position - r[-1][0]) / life(r[-1][1]) for k, r in insertions.items()}
            best = max(score.values())
            expected = min((k for k in insertions if score[k] == best), key=natural_order)
            evicted = buffer.ins(key, value)
            assert evicted is not None and evicted[0] == expected
        else:
            buffer.ins(key, value)


def test_expected_lifetime() -> None:
    assert expected_lifetime(0, 0, 0.1) == pytest.approx(0.9877, abs=1e-4)  # n = 0: pi = 1/2, kappa = 0.211
    assert expected_lifetime(0, 1000, 0.1) == pytest.approx(1)  # never seen as an end activity
    assert expected_lifetime(10_000, 10_000, 0.1) == pytest.approx(0.1)  # always an end activity
    for n_a in range(0, 50, 7):
        assert 0.1 < expected_lifetime(n_a, 50, 0.1) <= 1
        assert expected_lifetime(n_a, 50, 1) == 1


@pytest.mark.parametrize("n_a, n", [(0, 0), (0, 5), (3, 5), (90, 100), (500, 500)])
def test_only_the_ratio_of_the_thresholds_of_muehlmeyer_et_al_matters(n_a: int, n: int) -> None:
    # Their lifetime in items, T_hint + (T_max - T_hint) * 0.95^(kappa / (1 - kappa)), is T_max times ours.
    mean = (n_a + 1) / (n + 2)
    kappa = max(0.0, mean - ((n_a + 1) * (n - n_a + 1) / ((n + 2) ** 2 * (n + 3))) ** 0.5)
    for t_hint, t_max in ((20, 200), (200, 2000), (2000, 20000)):
        items = t_hint + (t_max - t_hint) * 0.95 ** (kappa / (1 - kappa))
        assert items / t_max == pytest.approx(expected_lifetime(n_a, n, 0.1))


@pytest.mark.parametrize("params", [{"z": 2}, {"t_int": 200}, {"end_lifetime": 0}, {"end_lifetime": 1.5}])
def test_lifecycle_rejects_unknown_and_invalid_parameters(params: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        LifecycleParams.model_validate(params)


def test_lifecycle_with_end_lifetime_1_is_lru() -> None:
    clock, rng = Clock(), random.Random(3)
    lifecycle, lru = make_buffer("lifecycle", 6, clock, end_lifetime=1), make_buffer("lru", 6, clock)
    for _ in range(400):
        clock.advance()
        key, value = rng.randrange(20), Seen("t", rng.choice("xyz"))
        assert lifecycle.ins(key, value) == lru.ins(key, value)


def test_lifecycle_rejects_buffers_without_activities() -> None:
    with pytest.raises(InvalidConfig):
        PlainObjectBuffer({"objects": BufferConfig(capacity=4, heuristic=HeuristicConfig(name="lifecycle"))})


# The bounded run of the paper's Example "Bounded Run" on B_obj


class ObjectBuffer(StreamingAlgorithm[dict[str, Seen]]):
    """B_obj of A_df: object -> (type, last activity), buffered objects first."""

    key = "test_objects"
    label = "Objects"
    description = ""
    model_label = ""
    buffer_specs = (BufferSpec("objects", "Objects", "", "object", "(type, activity)", lifecycle_values=True),)

    def __init__(self, buffers: Any) -> None:
        super().__init__(buffers, key_order=EXAMPLE_KEY_ORDER)
        self.evictions: list[tuple[int, str]] = []

    def upd(self, item: StreamItem) -> None:
        assert isinstance(item.x, Event)
        objects = self.buffers["objects"]
        typed = tobj(item)
        ordered = [o for o in typed if o.id in objects] + [o for o in typed if o.id not in objects]
        for o in ordered:
            evicted = objects.ins(o.id, Seen(o.type, item.x.activity))
            if evicted:
                self.evictions.append((self.clock.position, evicted[0]))

    def emit(self) -> dict[str, Seen]:
        return dict(self.buffers["objects"].items())


class PlainObjectBuffer(ObjectBuffer):
    buffer_specs = (BufferSpec("objects", "Objects", "", "object", "(type, activity)"),)


def _bounded_run(heuristic: HeuristicConfig) -> list[tuple[int, str]]:
    algorithm = ObjectBuffer({"objects": BufferConfig(capacity=4, heuristic=heuristic)})
    Run(algorithm).feed(running_example())
    return algorithm.evictions


def test_running_example_with_lru() -> None:
    # At s7, o3 evicts o2 and i3 evicts o1; at s8, o2 evicts i1.
    assert _bounded_run(HeuristicConfig(name="lru")) == [(7, "o2"), (7, "o1"), (8, "i1")]


def test_running_example_with_the_lifecycle_heuristic() -> None:
    # The lifecycle heuristic also evicts o2 first, then i1 at s7 and o1 at s8.
    config = HeuristicConfig(name="lifecycle", params={"end_lifetime": 0.1, "c_hist": 10})
    assert _bounded_run(config) == [(7, "o2"), (7, "i1"), (8, "o1")]


def test_monitor_finds_premature_evictions() -> None:
    algorithm = ObjectBuffer({"objects": BufferConfig(capacity=4, heuristic=HeuristicConfig(name="lru"))})
    monitor = BufferMonitor(algorithm)
    Run(algorithm).feed(running_example())
    stats = monitor.stats["objects"]
    assert (stats.evictions, stats.premature, stats.peak) == (3, 1, 4)  # o2 is evicted prematurely


def test_fill_series_stays_bounded() -> None:
    series = FillSeries(max_samples=10)
    for position in range(1, 1001):
        series.sample(position, {"b": position})
    assert len(series.positions) < 10
    assert series.sizes["b"] == series.positions
    assert series.positions[-1] > 850


def test_unknown_buffers_are_rejected() -> None:
    with pytest.raises(InvalidConfig):
        ObjectBuffer({"nope": BufferConfig(capacity=1)})


# del and coupled removal


@pytest.mark.parametrize("name", ["fifo", "lru", "lfu", "lfu_da", "random", "lifecycle"])
def test_delete_removes_keys_and_their_statistics(name: str) -> None:
    clock = Clock()
    buffer = make_buffer(name, 3, clock)
    for key in "abc":
        clock.advance()
        buffer.ins(key, Seen("t", "x"))
    assert buffer.delete("b") == Seen("t", "x")
    assert buffer.delete("b") is None
    assert "b" not in buffer
    clock.advance()
    assert buffer.ins("d", Seen("t", "y")) is None  # the freed slot is used without eviction
    evicted = buffer.ins("e", Seen("t", "z"))
    assert evicted is not None and evicted[0] in {"a", "c", "d"}


def test_deletions_do_not_teach_the_lifecycle_histogram() -> None:
    buffer = make_buffer("lifecycle", 2)
    buffer.ins("a", Seen("t", "x"))
    buffer.delete("a")
    assert len(buffer.heuristic.private_buffers()[1]) == 0  # type: ignore[arg-type]


def test_monitor_counts_deletions() -> None:
    algorithm = ObjectBuffer({"objects": BufferConfig(capacity=4)})
    monitor = BufferMonitor(algorithm)
    current = Run(algorithm)
    current.feed(running_example()[:2])
    algorithm.buffers["objects"].delete("o1")
    assert monitor.stats["objects"].deletions == 1


def test_coupled_removal_deletes_members_that_left_their_buffer() -> None:
    clock = Clock()
    objects = make_buffer("fifo", 2, clock)
    rows = make_buffer("fifo", 10, clock)
    coupling = CoupledRemoval({"objects": (objects, lambda k, _: (k,)), "rows": (rows, lambda _, v: (v,))})
    for index, obj in enumerate(["o1", "o2", "o1"]):
        rows.ins(index, obj)
    objects.ins("o1", None)
    objects.ins("o2", None)
    coupling.evicted("objects", objects.ins("o3", None))  # evicts o1
    assert coupling.sync() == 2
    assert list(rows.values()) == ["o2"]
    # A member that is still buffered elsewhere in its own buffer is kept.
    rows.ins(3, "o2")
    coupling.evicted("rows", (1, "o2"))
    assert coupling.sync() == 0
    assert "o2" in objects
