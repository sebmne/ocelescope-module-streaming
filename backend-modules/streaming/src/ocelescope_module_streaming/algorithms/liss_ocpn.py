"""The streaming OCPN (object-centric Petri net) of Liss et al. (2025), Section 5.1 "OCPN Buffers".

It uses the two buffers of their OC-DFG (see `liss_ocdfg`) and a third one:
    event_activity  row id -> (activity, object type, whether the event has a single object of it)

Each event inserts one row per object type into the event-activity buffer. Rows have fresh keys
(position, index), so a full buffer forgets old behaviour.

The model is discovered as by van der Aalst and Berti, from the buffered OC-DFG: the inductive
miner on directly-follows graphs finds a Petri net per object type, and the nets are merged at
their activities. As in the implementation of Liss et al., the fall-throughs and the strict
sequence cut of the miner are off. The arcs between an activity and the places of a type are
variable if at most a share of `single_threshold` of their buffered rows has a single object.

Optional buffer synchronization (coupled removal) of Liss et al.: "objects" synchronizes the two
buffers of the OC-DFG, since event-activity rows hold no objects; "object_types" all three.
"""

from collections import Counter
from typing import Any, NamedTuple

from pydantic import Field

from ocelescope_module_streaming.algorithms.helpers.inductive_miner import inductive_miner
from ocelescope_module_streaming.algorithms.helpers.liss_coupling import CouplingParams, synchronized
from ocelescope_module_streaming.algorithms.liss_ocdfg import LissOCDFG, group_rows, ocdfg_members, upd_ocdfg
from ocelescope_module_streaming.framework import BufferSpec, CoupledRemoval, StreamingAlgorithm, register_algorithm
from ocelescope_module_streaming.models import OCPetriNet, build_ocpn
from ocelescope_module_streaming.stream import Event, StreamItem, StreamOptions, tobj

MINER_PARAMETERS = {"disable_fallthroughs": True, "disable_strict_sequence_cut": True}


class EventActivityRow(NamedTuple):
    """An entry of the event-activity buffer."""

    activity: str
    object_type: str
    single: bool


class OCPNParams(CouplingParams):
    single_threshold: float = Field(
        default=0.5,
        ge=0,
        le=1,
        title="Variable-arc threshold",
        description=(
            "An arc is variable if at most this share of the buffered events of the activity with objects of the "
            "type has a single one."
        ),
    )


@register_algorithm
class LissOCPN(StreamingAlgorithm[OCPetriNet]):
    key = "liss_ocpn"
    label = "Object-centric Petri net (Liss et al., 2025)"
    description = (
        "The streaming object-centric Petri net of Liss et al. (2025): the buffers of their OC-DFG, and an "
        "event-activity buffer for the variable arcs. The inductive miner finds a net per object type, and the "
        "nets are merged at their activities."
    )
    model_label = "OCPN"
    stream = StreamOptions(events=True, o2o_updates=False, attribute_updates=False)
    Params = OCPNParams
    couplings = (
        *synchronized("objects", "objects", "arcs"),
        *synchronized("object_types", "objects", "arcs", "event_activity"),
    )
    buffer_specs = (
        *LissOCDFG.buffer_specs,
        BufferSpec(
            "event_activity",
            "Event-activity buffer",
            "One row per event and object type: whether the event has a single object of the type. The variable "
            "arcs are computed from these rows.",
            key="row (position, index)",
            value="(activity, object type, single object)",
            default_capacity=1000,
            holds_model=True,
        ),
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        assert isinstance(self.params, OCPNParams)
        self.single_threshold = self.params.single_threshold
        members = ocdfg_members(self.buffers, self.params.coupled_removal)
        if self.params.coupled_removal == "object_types":
            members["event_activity"] = (self.buffers["event_activity"], lambda _, row: (row.object_type,))
        self.coupling = CoupledRemoval(members)

    def upd(self, item: StreamItem) -> None:
        if not isinstance(item.x, Event):
            return
        typed, position = tobj(item), self.clock.position
        evictions = upd_ocdfg(self.buffers, item, position)
        for index, (object_type, n) in enumerate(Counter(o.type for o in typed).items()):
            row = EventActivityRow(item.x.activity, object_type, n == 1)
            evictions.append(("event_activity", self.buffers["event_activity"].ins((position, index), row)))
        for name, evicted in evictions:
            self.coupling.evicted(name, evicted)
        self.coupling.sync()

    def variable(self) -> set[tuple[str, str]]:
        """The pairs (object type, activity) whose arcs are variable."""
        total: Counter[tuple[str, str]] = Counter()
        single: Counter[tuple[str, str]] = Counter()
        for row in self.buffers["event_activity"].values():
            total[(row.object_type, row.activity)] += 1
            single[(row.object_type, row.activity)] += row.single
        return {pair for pair, n in total.items() if single[pair] / n <= self.single_threshold}

    def emit(self) -> OCPetriNet:
        ocdfg = group_rows(self.buffers["arcs"].values())
        trees = {
            object_type: inductive_miner(
                [(a, b) for a, b, ot in ocdfg.arcs if ot == object_type],
                [a for ot, a in ocdfg.starts if ot == object_type],
                [a for ot, a in ocdfg.ends if ot == object_type],
                MINER_PARAMETERS,
            )
            for object_type in {ot for ot, _ in ocdfg.starts}
        }
        return build_ocpn(trees, self.variable())
