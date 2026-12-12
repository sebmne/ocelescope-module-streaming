"""The offline DF² miner, a test oracle for A_ocpt.

It is the DF² miner (van Detten et al., ICPM 2024), with the starts and ends of
Mühlmeyer et al. (BPMW 2026). It reads all events of a finite stream at once and evaluates the
definitions on them directly; it shares only the mining step (`mine` and `build_ocpt`) with A_ocpt.

    edge (a, b)  b directly follows a for some object whose type does not diverge for both a and b
    start a      a is the first activity of some object
    end a        a is the last activity of some object

The start and end activities are those of the implementation of Mühlmeyer et al., which A_ocpt
follows, so that the two can be compared. They differ from the definition of ICPM 2024, which
only uses events that share no object with an earlier (or later) event, apart from objects whose
type diverges for both activities. The streaming state of Mühlmeyer et al. does not always
determine the end activities of that definition, even if nothing is evicted.
"""

from collections.abc import Iterable, Sequence

from ocelescope_module_streaming.algorithms.helpers.inductive_miner import mine
from ocelescope_module_streaming.models import ActivityType, DF2Graph, Relations, build_ocpt
from ocelescope_module_streaming.stream import Event, StreamItem, tobj
from pydantic import BaseModel

from streaming_evaluation.targets.ocpt import OCPTObservation


def offline_ocpt(stream: Sequence[StreamItem], _params: BaseModel | None = None) -> OCPTObservation:
    graph, relations = offline_df2(stream)
    return OCPTObservation(graph, relations, build_ocpt(mine(graph), relations))


Objects = frozenset[tuple[str, str]]
"""A set of objects, as pairs (object, object type)."""

Log = list[tuple[str, Objects]]
"""The activity and the objects of each event."""


def offline_df2(stream: Iterable[StreamItem]) -> tuple[DF2Graph, Relations]:
    """The DF² graph and the activity-type relations of a finite stream.

    Items other than events, and events without objects, are ignored.
    """
    log = [
        (item.x.activity, frozenset((o.id, o.type) for o in tobj(item)))
        for item in stream
        if isinstance(item.x, Event) and item.x.relations
    ]
    relations = _relations(log)
    return _graph(log, relations.div), relations


def _graph(log: Log, div: frozenset[ActivityType]) -> DF2Graph:
    edges: set[tuple[str, str]] = set()
    first: dict[tuple[str, str], str] = {}
    last: dict[tuple[str, str], str] = {}
    for activity, objects in log:
        for o in objects:
            if o in last and not {(last[o], o[1]), (activity, o[1])} <= div:
                edges.add((last[o], activity))
            first.setdefault(o, activity)
            last[o] = activity
    return DF2Graph(
        activities=frozenset(activity for activity, _ in log),
        edges=frozenset(edges),
        starts=frozenset(first.values()),
        ends=frozenset(last.values()),
    )


def _relations(log: Log) -> Relations:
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
