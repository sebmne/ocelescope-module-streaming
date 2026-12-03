"""TOTeMs: compared structurally by their object types, edges and edge annotations.

The offline miner evaluates the definitions of the streaming TOTeM of Liss et al. (2025) on the
whole stream instead of on buffered rows:

    connected types     types with objects that occur together in an event or an O2O update;
    event cardinality   for (a, b), over all events with an object of type a: how many objects
                        of type b each has;
    log cardinality     for (a, b), over all objects of type a: how many partners of type b each
                        has over the whole stream;
    temporal relation   for (a, b), over all pairs of partners that occur in events: how their
                        lifespans, from their first to their last event, relate.

Each annotation is the most precise relation that holds for at least tau of the observations. The
temporal relations between two lifespans are part of the model definition, so
`temporal_relations` is shared with the streaming algorithm.

Löseke (2025) scores annotations by their mean distance on the matching edges. Here, every
annotation is a set of labelled edges (a, b, label), so a wrong label costs precision and recall
like a missing or extra edge.
"""

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from itertools import combinations

from ocelescope_module_streaming.algorithms.liss_totem import Lifespan, temporal_relations
from ocelescope_module_streaming.models import (
    EVENT_CARDINALITIES,
    LOG_CARDINALITIES,
    TEMPORAL_RELATIONS,
    Totem,
    TotemEdge,
)
from ocelescope_module_streaming.stream import Event, O2OUpdate, StreamItem, Timestamp, tobj
from pydantic import BaseModel

from streaming_evaluation.scores import Measures, Score, structural
from streaming_evaluation.targets.registry import Target, emitted, register_target

_EVENT_NONE = ("0", "0..1", "0..*")
_EVENT_ONE = ("1", "0..1", "1..*", "0..*")
_MANY = ("1..*", "0..*")
_LOG_NONE = ("0..1", "0..*")


def offline_totem(stream: Sequence[StreamItem], params: BaseModel) -> Totem:
    """The TOTeM of a finite stream, with the threshold `tau` of the algorithm's parameters."""
    tau: float = getattr(params, "tau", 1.0)
    type_of: dict[str, str] = {}
    first: dict[str, Timestamp] = {}
    last: dict[str, Timestamp] = {}
    partners: defaultdict[tuple[str, str], defaultdict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    events_with: defaultdict[str, list[Counter[str]]] = defaultdict(list)  # type a -> type counts of its events
    for item in stream:
        if not isinstance(item.x, Event | O2OUpdate):
            continue
        typed = tobj(item)
        for o in typed:
            type_of[o.id] = o.type
        if isinstance(item.x, Event):
            for o in typed:
                first.setdefault(o.id, item.t)
                last[o.id] = item.t
            counts = Counter(o.type for o in typed)
            for a in counts:
                events_with[a].append(counts)
        for x, y in combinations(typed, 2):
            if x.type != y.type:
                partners[(x.type, y.type)][x.id].add(y.id)
                partners[(y.type, x.type)][y.id].add(x.id)

    objects_of: defaultdict[str, list[str]] = defaultdict(list)
    for obj, object_type in type_of.items():
        objects_of[object_type].append(obj)
    lifespans = {obj: Lifespan(type_of[obj], "", first[obj], last[obj]) for obj in first}

    edges = []
    for a, b in sorted(partners):
        event = _most_precise(
            (_cardinalities(counts[b], _EVENT_NONE, _EVENT_ONE) for counts in events_with[a]), EVENT_CARDINALITIES, tau
        )
        of_a = partners[(a, b)]
        log = _most_precise(
            (_cardinalities(len(of_a.get(obj, ())), _LOG_NONE, LOG_CARDINALITIES) for obj in objects_of[a]),
            LOG_CARDINALITIES,
            tau,
        )
        pairs = [
            temporal_relations(lifespans[obj], lifespans[other])
            for obj, others in of_a.items()
            for other in others
            if obj in lifespans and other in lifespans
        ]
        temporal = _most_precise(pairs, TEMPORAL_RELATIONS, tau) if pairs else "parallel"
        edges.append(TotemEdge(source=a, target=b, temporal=temporal, log_cardinality=log, event_cardinality=event))
    return Totem(object_types=sorted({t for pair in partners for t in pair}), edges=edges, tau=tau)


def _cardinalities(n: int, none: Sequence[str], one: Sequence[str]) -> Sequence[str]:
    """The cardinalities that n partners satisfy."""
    return none if n == 0 else one if n == 1 else _MANY


def _most_precise(observations: Iterable[Sequence[str]], order: Sequence[str], tau: float) -> str | None:
    """The first relation in `order` that at least tau of the observations satisfy; None without
    observations."""
    holds: Counter[str] = Counter()
    total = 0
    for satisfied in observations:
        holds.update(satisfied)
        total += 1
    if total == 0:
        return None
    return next((relation for relation in order if holds[relation] / total >= tau), None)


def totem_components(totem: Totem) -> Mapping[str, set[tuple[str | None, ...]]]:
    """The object types, the edges, and the edges labelled with each annotation."""
    return {
        "types": {(t,) for t in totem.object_types},
        "edges": {(e.source, e.target) for e in totem.edges},
        "temporal": {(e.source, e.target, e.temporal) for e in totem.edges},
        "log_cardinality": {(e.source, e.target, e.log_cardinality) for e in totem.edges},
        "event_cardinality": {(e.source, e.target, e.event_cardinality) for e in totem.edges},
    }


def compare_totems(model: Totem, reference: Totem) -> Measures:
    online, offline = totem_components(model), totem_components(reference)
    return structural({name: Score.of(online[name], offline[name]) for name in online})


TOTEM = register_target(Target("TOTeM", emitted, offline_totem, compare_totems), "liss_totem")
