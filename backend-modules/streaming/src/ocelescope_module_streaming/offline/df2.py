"""The offline DF² miner (van Detten et al., ICPM 2024; Mühlmeyer et al., BPMW 2026).

It reads all events of a finite stream at once and evaluates the definitions on them directly. It
shares no code with the streaming algorithms except the mining step.

Start and end activities are the first and last activities of all objects. ICPM 2024 restricts
them to events without a preceding or succeeding event that shares an object of a non-divergent
type; this miner does not.
"""

from collections.abc import Iterable
from dataclasses import dataclass

from ocelescope_module_streaming.mining import Miner, build_ocpt, mine
from ocelescope_module_streaming.models import OCPT, ActivityType, Arc, DF2Graph, Endpoint, Relations
from ocelescope_module_streaming.stream import Event, StreamItem, tobj

Objects = frozenset[tuple[str, str]]
"""A set of objects, as pairs (object, object type)."""


@dataclass(frozen=True, slots=True)
class OfflineDF2:
    """What the offline miner finds in a log.

    Attributes:
        arcs: The directly-follows arcs (a', a, ot) of each object type.
        starts: The start activities (ot, a) of each object type.
        ends: The end activities (ot, a) of each object type.
        relations: The activity-type relations.
    """

    arcs: frozenset[Arc]
    starts: frozenset[Endpoint]
    ends: frozenset[Endpoint]
    relations: Relations

    def graph(self) -> DF2Graph:
        """The DF² graph: arcs whose type diverges for both activities are left out."""
        div = self.relations.div
        return DF2Graph(
            activities=frozenset(a for a, _ in self.relations.rel),
            edges=frozenset((a, b) for a, b, ot in self.arcs if not ((a, ot) in div and (b, ot) in div)),
            starts=frozenset(a for _, a in self.starts),
            ends=frozenset(a for _, a in self.ends),
        )


def offline_df2(stream: Iterable[StreamItem]) -> OfflineDF2:
    """Evaluates the definitions on the events of a finite stream.

    Items other than events, and events without objects, are ignored.
    """
    log = _events(stream)
    traces = _traces(log)
    return OfflineDF2(
        arcs=frozenset((a, b, ot) for ot, trace in traces for a, b in zip(trace, trace[1:], strict=False)),
        starts=frozenset((ot, trace[0]) for ot, trace in traces),
        ends=frozenset((ot, trace[-1]) for ot, trace in traces),
        relations=_relations(log),
    )


def offline_ocpt(stream: Iterable[StreamItem], miner: Miner = mine) -> OCPT:
    """The object-centric process tree of a finite stream."""
    found = offline_df2(stream)
    return build_ocpt(found.graph(), found.relations, miner)


def _events(stream: Iterable[StreamItem]) -> list[tuple[str, Objects]]:
    """The activity and the objects of each event that has objects."""
    return [
        (item.x.activity, frozenset((o.id, o.type) for o in tobj(item)))
        for item in stream
        if isinstance(item.x, Event) and item.x.relations
    ]


def _traces(log: list[tuple[str, Objects]]) -> list[tuple[str, list[str]]]:
    """The object type and the activities of each object, in the order of the log."""
    traces: dict[tuple[str, str], list[str]] = {}
    for activity, objects in log:
        for typed_object in objects:
            traces.setdefault(typed_object, []).append(activity)
    return [(object_type, trace) for (_, object_type), trace in traces.items()]


def _relations(log: list[tuple[str, Objects]]) -> Relations:
    object_sets: dict[str, set[Objects]] = {}
    for activity, objects in log:
        object_sets.setdefault(activity, set()).add(objects)

    rel: set[ActivityType] = set()
    con: set[ActivityType] = set()
    div: set[ActivityType] = set()
    deficient: set[ActivityType] = set()
    for activity, sets in object_sets.items():
        for object_type in {ot for objects in sets for _, ot in objects}:
            pair = (activity, object_type)
            projections = [frozenset(o for o in objects if o[1] == object_type) for objects in sets]
            nonempty = [projection for projection in projections if projection]
            rel.add(pair)
            if len(nonempty) < len(projections):
                deficient.add(pair)
            if any(len(projection) > 1 for projection in nonempty):
                con.add(pair)
            # The sets in `sets` differ, so two equal projections stem from different object sets.
            if len(set(nonempty)) < len(nonempty):
                div.add(pair)
    return Relations(frozenset(rel), frozenset(con), frozenset(div), frozenset(deficient))
