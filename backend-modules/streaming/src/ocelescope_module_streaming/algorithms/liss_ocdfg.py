"""The streaming OC-DFG of Liss et al. (2025), Section 5.1 "OC-DFG Buffers".

Two buffers:
    objects  object -> (object type, last activity, last seen)
    arcs     row id -> (source activity or None, target activity, object, object type,
             target-activity frequency 1/|objects of the event|, duration since the previous event)

For each event, the previous state of each of its objects is read from the object buffer, the
object buffer is updated, and one arc row per object is inserted: from the last activity to the
event's activity, or from None if the object is not buffered (its first occurrence, as far as the
buffer knows). Rows are never written twice, so each has a fresh key (position, index), and a full
arc buffer forgets old behaviour.

The OC-DFG groups the rows per arc and object type. The arc frequency is the number of rows, so it
is bounded by the capacity of the arc buffer. The start activities are the targets of the rows
without a source. Liss et al. do not define further start and end activities, so they follow the
implementation of Liss et al.: activities without an incoming (outgoing) arc are start (end)
activities, and so is the most frequent activity of a cycle that no arc enters (leaves) and that
has no start (end) activity yet. This is the same as adding a start (end) activity to each strongly
connected component that no arc enters (leaves), if it has none. Unlike their implementation, this
also covers components without a cycle through all their activities, and it takes linear time.
Arcs are kept if their source is no longer the target of a row, as Liss et al. define it.

The rows also hold the frequencies and durations with which Liss et al. annotate the OC-DFG, but
Ocelescope's OC-DFG has no fields for them, so they are not part of the model.

Optional buffer synchronization (coupled removal) of Liss et al.: with `coupled_removal` set to
"objects" or "object_types", every eviction is handed to a `CoupledRemoval`. After the item, an
object (or object type) that no longer occurs in the buffer it was evicted from is deleted from the
other buffer. The object-centric priority policies are not implemented.
"""

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from typing import Any, NamedTuple

import networkx as nx

from ocelescope_module_streaming.algorithms.helpers.liss_coupling import CouplingMode, CouplingParams, synchronized
from ocelescope_module_streaming.framework import (
    Buffer,
    BufferSpec,
    CoupledRemoval,
    Members,
    StreamingAlgorithm,
    register_algorithm,
)
from ocelescope_module_streaming.models import DFG, Arc, Endpoint, build_ocdfg
from ocelescope_module_streaming.stream import Event, StreamItem, StreamOptions, Timestamp, seconds_between, tobj


class ObjectState(NamedTuple):
    """An entry of the object buffer."""

    object_type: str
    activity: str
    last_seen: Timestamp


class ArcRow(NamedTuple):
    """An entry of the arc buffer."""

    source: str | None
    target: str
    obj: str
    object_type: str
    frequency: float
    duration: float | None


def ocdfg_members(buffers: Mapping[str, Buffer], mode: CouplingMode) -> dict[str, tuple[Buffer, Members]]:
    """The buffers of the OC-DFG that the buffer synchronization couples in the given mode, each
    with the function giving the objects (or object types) of its entries."""
    objects, arcs = buffers["objects"], buffers["arcs"]
    if mode == "objects":
        return {"objects": (objects, lambda key, _: (key,)), "arcs": (arcs, lambda _, row: (row.obj,))}
    if mode == "object_types":
        return {
            "objects": (objects, lambda _, state: (state.object_type,)),
            "arcs": (arcs, lambda _, row: (row.object_type,)),
        }
    return {}


def upd_ocdfg(buffers: Mapping[str, Buffer], item: StreamItem, position: int) -> list[tuple[str, Any]]:
    """Updates the object and the arc buffer for an event.

    Returns:
        For each insertion, the name of the buffer and the evicted entry (None if there is none).
    """
    assert isinstance(item.x, Event)
    objects, arcs = buffers["objects"], buffers["arcs"]
    activity, typed = item.x.activity, tobj(item)
    previous: list[ObjectState | None] = [objects.get(o.id) for o in typed]
    evictions: list[tuple[str, Any]] = []
    for o in typed:
        evictions.append(("objects", objects.ins(o.id, ObjectState(o.type, activity, item.t))))
    for index, (o, before) in enumerate(zip(typed, previous, strict=True)):
        row = ArcRow(
            source=None if before is None else before.activity,
            target=activity,
            obj=o.id,
            object_type=o.type,
            frequency=1 / len(typed),
            duration=None if before is None else seconds_between(before.last_seen, item.t),
        )
        evictions.append(("arcs", arcs.ins((position, index), row)))
    return evictions


class GroupedRows(NamedTuple):
    """The OC-DFG of the arc buffer, as the arguments of `build_ocdfg`."""

    arcs: dict[Arc, int]
    starts: dict[Endpoint, int]
    ends: dict[Endpoint, int]
    object_counts: dict[Arc | Endpoint, int]


def group_rows(rows: Iterable[ArcRow]) -> GroupedRows:
    """Groups the rows of the arc buffer, and adds the start and end activities that they lack."""
    arcs: Counter[Arc] = Counter()
    starts: Counter[Endpoint] = Counter()
    sources: Counter[Endpoint] = Counter()
    targets: Counter[Endpoint] = Counter()
    frequency: defaultdict[Endpoint, float] = defaultdict(float)
    objects: defaultdict[Arc | Endpoint, set[str]] = defaultdict(set)
    graphs: defaultdict[str, nx.DiGraph] = defaultdict(nx.DiGraph)
    for row in rows:
        target = (row.object_type, row.target)
        targets[target] += 1
        frequency[target] += row.frequency
        graphs[row.object_type].add_node(row.target)
        if row.source is None:
            starts[target] += 1
            objects[target].add(row.obj)
        else:
            arc = (row.source, row.target, row.object_type)
            arcs[arc] += 1
            sources[(row.object_type, row.source)] += 1
            objects[arc].add(row.obj)
            graphs[row.object_type].add_edge(row.source, row.target)

    ends: dict[Endpoint, int] = {}
    for object_type, graph in graphs.items():
        components = nx.condensation(graph)
        for component, members in components.nodes(data="members"):
            endpoints = [(object_type, activity) for activity in sorted(members)]
            most_frequent = max(endpoints, key=lambda endpoint: frequency[endpoint])
            count = targets[most_frequent] or sources[most_frequent]
            if components.in_degree(component) == 0 and not any(e in starts for e in endpoints):
                starts[most_frequent] = count
            if components.out_degree(component) == 0:
                ends[most_frequent] = count
    return GroupedRows(arcs, starts, ends, {key: len(objs) for key, objs in objects.items()})


@register_algorithm
class LissOCDFG(StreamingAlgorithm[DFG]):
    key = "liss_ocdfg"
    label = "Object-centric DFG (Liss et al., 2025)"
    description = (
        "The streaming OC-DFG of Liss et al. (2025): an object buffer with the last activity of each object, "
        "and an arc buffer with one row per object and event. The model groups the buffered rows."
    )
    model_label = "OC-DFG"
    stream = StreamOptions(events=True, o2o_updates=False, attribute_updates=False)
    Params = CouplingParams
    couplings = (*synchronized("objects", "objects", "arcs"), *synchronized("object_types", "objects", "arcs"))
    buffer_specs = (
        BufferSpec(
            "objects",
            "Object buffer",
            "The type, last activity and last timestamp of every object seen.",
            key="object",
            value="(object type, last activity, last seen)",
            lifecycle_values=True,
            default_capacity=500,
        ),
        BufferSpec(
            "arcs",
            "Arc buffer",
            "One row per object of each event: the directly-follows step of the object, its share 1/n of the "
            "event, and the time since its previous event. The model is computed from these rows.",
            key="row (position, index)",
            value="(source, target, object, object type, frequency, duration)",
            default_capacity=1000,
            holds_model=True,
        ),
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        assert isinstance(self.params, CouplingParams)
        self.coupling = CoupledRemoval(ocdfg_members(self.buffers, self.params.coupled_removal))

    def upd(self, item: StreamItem) -> None:
        if not isinstance(item.x, Event):
            return
        for name, evicted in upd_ocdfg(self.buffers, item, self.clock.position):
            self.coupling.evicted(name, evicted)
        self.coupling.sync()

    def emit(self) -> DFG:
        return build_ocdfg(*group_rows(self.buffers["arcs"].values()))
