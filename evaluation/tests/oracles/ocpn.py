"""The offline OCPN of van der Aalst and Berti as Ocelescope discovers it, a test oracle: the stream is
turned into the slim pm4py log that Ocelescope's miner builds (events, objects and their relations,
with the positions as timestamps), pm4py discovers the net, and Ocelescope converts it. Ocelescope's
miner fixes the settings of the inductive miner, so its steps are repeated here with the settings of
the streaming algorithm: no noise filtering, no fall-throughs, no strict sequence cut, and its
threshold for variable arcs.

The unbounded run of Liss et al. does not yield this model, for three reasons. Liss et al. mine the
directly-follows graph of each type, Ocelescope its log. They derive the start and end activities
of their OC-DFG from its arcs, not from the objects, so their miner works on a different graph. And
they compute the share of single objects of a type among the events of an activity with objects of
the type, pm4py among all events of the activity; the shares coincide if all events of an activity
have objects of the same types.
"""

from collections.abc import Sequence
from math import inf, nextafter

import pandas as pd
from ocelescope.resource.default.petri_net import PetriNet
from ocelescope_module_streaming.algorithms.liss_ocpn import MINER_PARAMETERS, OCPNParams
from ocelescope_module_streaming.stream import Event, StreamItem, tobj
from pm4py.algo.discovery.ocel.ocpn.variants import classic
from pm4py.objects.ocel.obj import OCEL as PM4PYOCEL
from pydantic import BaseModel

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
