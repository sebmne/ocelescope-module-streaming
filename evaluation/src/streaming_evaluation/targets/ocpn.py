"""OCPNs: compared structurally by their pairs and variable arcs (Löseke 2025, Section 6.1).

The offline model is the OCPN of van der Aalst and Berti as Ocelescope discovers it: the stream is
turned into the slim pm4py log that Ocelescope's miner builds (events, objects and their relations,
with the positions as timestamps), pm4py discovers the net, and Ocelescope converts it. Ocelescope's
miner fixes the settings of the inductive miner, so its steps are repeated here with the settings of
the streaming algorithm: no noise filtering, no fall-throughs, no strict sequence cut, and its
threshold for variable arcs.

The unbounded run does not yield this model, for three reasons. Liss et al. mine the
directly-follows graph of each type, Ocelescope its log. They derive the start and end activities
of their OC-DFG from its arcs, not from the objects, so their miner works on a different graph. And
they compute the share of single objects of a type among the events of an activity with objects of
the type, pm4py among all events of the activity; the shares coincide if all events of an activity
have objects of the same types.
"""

from collections import defaultdict
from collections.abc import Sequence
from math import inf, nextafter

import pandas as pd
from ocelescope.resource.default.petri_net import ArcType, PetriNet
from ocelescope_module_streaming.algorithms.liss_ocpn import MINER_PARAMETERS, OCPNParams
from ocelescope_module_streaming.stream import Event, StreamItem, tobj
from pm4py.algo.discovery.ocel.ocpn.variants import classic
from pm4py.objects.ocel.obj import OCEL as PM4PYOCEL
from pydantic import BaseModel

from streaming_evaluation.scores import Measures, Score, structural
from streaming_evaluation.targets.registry import Target, emitted, register_target

EID, ACTIVITY, TIMESTAMP, OID, OTYPE = "ocel:eid", "ocel:activity", "ocel:timestamp", "ocel:oid", "ocel:type"

MINER_VARIANT = "im"
"""The inductive miner of Ocelescope: on the log of each object type, not on its directly-follows graph (\"imd\")."""


def pm4py_log(stream: Sequence[StreamItem]) -> PM4PYOCEL:
    """The events of the stream as a pm4py log with only what discovery reads, ordered as in the stream."""
    rows = [
        (f"e{position}", item.x.activity, pd.Timestamp(position, unit="s"), o.id, o.type)
        for position, item in enumerate(stream)
        if isinstance(item.x, Event)
        for o in tobj(item)
    ]
    relations = pd.DataFrame(rows, columns=[EID, ACTIVITY, TIMESTAMP, OID, OTYPE])
    events = relations[[EID, ACTIVITY, TIMESTAMP]].drop_duplicates(EID)
    objects = relations[[OID, OTYPE]].drop_duplicates(OID)
    return PM4PYOCEL(events=events, objects=objects, relations=relations)


def offline_ocpn(stream: Sequence[StreamItem], params: BaseModel | None = None) -> PetriNet:
    """The OCPN of van der Aalst and Berti of a finite stream, with the settings of Liss et al."""
    params = params if isinstance(params, OCPNParams) else OCPNParams()
    log = pm4py_log(stream)
    if log.relations.empty:
        return PetriNet()
    parameters = {
        "inductive_miner_variant": MINER_VARIANT,
        "noise_threshold": 0.0,
        **MINER_PARAMETERS,
        # pm4py makes an arc double if the share of single objects is below the threshold, Liss et al. if it is
        # at most theirs.
        "double_arc_threshold": nextafter(params.single_threshold, inf),
    }
    return PetriNet.from_pm4py(classic.apply(log, parameters=parameters))


def ocpn_elements(net: PetriNet) -> dict[str, set[tuple[str, ...]]]:
    """The pairs (ot, a, b) of activities joined by a path through places of type ot and silent
    transitions, and the pairs (ot, a) of activities with a variable arc to a place of type ot."""
    places = {place.name: place.object_type for place in net.places}
    labels = {transition.name: transition.label for transition in net.transitions}
    after: dict[str, set[str]] = defaultdict(set)
    variable: set[tuple[str, ...]] = set()
    for arc in net.arcs:
        after[arc.source].add(arc.target)
        place, transition = (arc.source, arc.target) if arc.source in places else (arc.target, arc.source)
        label = labels.get(transition)
        if arc.type == ArcType.VARIABLE and label is not None:
            variable.add((places[place], label))

    pairs: set[tuple[str, ...]] = set()
    for source, label in labels.items():
        if label is None:
            continue
        for start in after[source]:
            object_type = places[start]
            seen, frontier = {start}, [start]
            while frontier:
                for node in after[frontier.pop()]:
                    if node in seen or (node in places and places[node] != object_type):
                        continue
                    seen.add(node)
                    target = labels.get(node)
                    if node in places or target is None:
                        frontier.append(node)
                    else:
                        pairs.add((object_type, label, target))
    return {"pairs": pairs, "variable": variable}


def compare_ocpns(model: PetriNet, reference: PetriNet) -> Measures:
    """Precision and recall of the pairs and the variable arcs."""
    online, offline = ocpn_elements(model), ocpn_elements(reference)
    return structural({name: Score.of(online[name], offline[name]) for name in ("pairs", "variable")})


LISS_OCPN = register_target(Target("OCPN", emitted, offline_ocpn, compare_ocpns), "liss_ocpn")
