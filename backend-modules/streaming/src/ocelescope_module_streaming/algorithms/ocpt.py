"""The streaming OCPT algorithm A_ocpt (issue #5), after Mühlmeyer et al. (BPMW 2026).

It extends A_df by two buffers:
    rel  (a, ot) -> the properties of a and ot, a subset of {con, div, def}
    div  (a, ot, S) -> h(O), for an event of a with objects O whose objects of type ot are S

A pair (a, ot) is in B_rel if a is related to ot. B_div is the divergence index: if an event of a
has the same objects S of type ot as an earlier one, but other objects in total, then a diverges
for ot. An entry is inserted only if all objects of S are in B_obj, so a set has at most as many
objects as B_obj has entries. Object sets are keys as sorted tuples; only h(O) is a hash.

Coupled removal (optional): if B_obj evicts an object, all entries of B_div whose set S contains it
are deleted. Such an entry is only read again by an event with exactly the objects S, so unless the
object returns, i.e. unless its eviction was premature, deleting the entry changes nothing. The
other buffers keep what the object contributed, and evictions from B_div cause no deletions.

The model is the process tree mined from the DF² graph, with the relations at its leaves. The count
filter (optional) leaves out start and end activities of a type that are too rare among the starts
or ends of this type to be trusted yet, e.g. because they stem from premature evictions.
"""

from collections import Counter
from collections.abc import Mapping, Sequence
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ocelescope_module_streaming.algorithms.directly_follows import DirectlyFollows, upd_df
from ocelescope_module_streaming.algorithms.helpers.inductive_miner import mine
from ocelescope_module_streaming.framework import (
    BufferSpec,
    CoupledRemoval,
    CouplingSpec,
    StreamingAlgorithm,
    register_algorithm,
)
from ocelescope_module_streaming.models import OCPT, ActivityType, DF2Graph, Endpoint, Relations, build_ocpt
from ocelescope_module_streaming.stream import Event, StreamItem, StreamOptions, TypedObject, tobj

CON, DIV, DEF = "con", "div", "def"


def frequent(counts: Mapping[Endpoint, int], min_share: float) -> set[str]:
    """The activities with a share of at least `min_share` among the counts of some object type."""
    totals: Counter[str] = Counter()
    for (object_type, _), count in counts.items():
        totals[object_type] += count
    return {a for (object_type, a), count in counts.items() if count >= min_share * totals[object_type]}


class OCPTParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    coupled_removal: bool = Field(
        default=True,
        title="Coupled removal",
        description="When B_obj evicts an object, delete the entries of B_div whose object set contains it.",
    )
    min_share: float = Field(
        default=0.0,
        ge=0,
        le=1,
        title="Count filter f",
        description="The least share a start (or end) activity needs among the starts (or ends) of its object type.",
    )


@register_algorithm
class OnlineOCPT(StreamingAlgorithm[OCPT]):
    key = "ocpt"
    label = "Object-centric process tree (Mühlmeyer et al., 2026)"
    description = (
        "Object-centric process trees: A_df finds the directly-follows arcs, and two more buffers find convergence, "
        "divergence and deficiency. The tree is mined from the divergence-free directly-follows graph."
    )
    model_label = "OCPT"
    stream = StreamOptions(events=True, o2o_updates=False, attribute_updates=False)
    Params = OCPTParams
    couplings = (CouplingSpec("obj", "div", "delete the entries containing o", param="coupled_removal"),)
    buffer_specs = (
        *DirectlyFollows.buffer_specs,
        BufferSpec(
            "rel",
            "B_rel",
            "The related object types of each activity, with convergence, divergence and deficiency.",
            key="(activity, object type)",
            value="subset of {con, div, def}",
            default_capacity=500,
            holds_model=True,
            model_sized=True,
        ),
        BufferSpec(
            "div",
            "B_div",
            "The divergence index: the objects of one type in an event, and a hash of all its objects. Two events "
            "of an activity with the same key and different hashes show divergence.",
            key="(activity, object type, objects of this type)",
            value="hash of all objects",
            default_capacity=2000,
        ),
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        assert isinstance(self.params, OCPTParams)
        self.min_share = self.params.min_share
        self.coupling: CoupledRemoval | None = None
        if self.params.coupled_removal:
            self.coupling = CoupledRemoval(
                {
                    "obj": (self.buffers["obj"], lambda o, _: (o,)),
                    "div": (self.buffers["div"], lambda key, _: key[2]),
                }
            )

    def upd(self, item: StreamItem) -> None:
        if not isinstance(item.x, Event):
            return
        activity, objects = item.x.activity, tobj(item)
        evicted = upd_df(self.buffers, activity, objects)
        if self.coupling is not None:
            # Only evictions from B_obj are reported, so nothing is deleted from B_obj.
            for o in evicted:
                self.coupling.evicted("obj", (o, None))
            self.coupling.sync()
        self._upd_relations(activity, objects)

    def _upd_relations(self, activity: str, objects: Sequence[TypedObject]) -> None:
        """Updates B_rel and B_div for an event."""
        if not objects:
            return
        b_rel = self.buffers["rel"]
        by_type: dict[str, list[str]] = {}
        for o in objects:
            by_type.setdefault(o.type, []).append(o.id)
        related = {ot for a, ot in b_rel.keys() if a == activity}
        # Related types first: inserting their pairs again evicts nothing.
        for ot in sorted(related | by_type.keys(), key=lambda ot: (ot not in related, ot)):
            properties = set(b_rel.get((activity, ot), ()))
            typed = by_type.get(ot, [])
            # ot is missing in this event, or was missing in all earlier events of the activity.
            if related and not (ot in related and typed):
                properties.add(DEF)
            if len(typed) > 1:
                properties.add(CON)
            if typed and DIV not in properties and self._diverges(activity, ot, typed, objects):
                properties.add(DIV)
            b_rel.ins((activity, ot), frozenset(properties))

    def _diverges(self, activity: str, ot: str, typed: list[str], objects: Sequence[TypedObject]) -> bool:
        """Whether the event shows that the activity diverges for ot. Otherwise it is added to B_div."""
        b_obj, b_div = self.buffers["obj"], self.buffers["div"]
        key, full = (activity, ot, tuple(sorted(typed))), hash(frozenset(o.id for o in objects))
        if key in b_div and b_div[key] != full:
            # A pair stays divergent, so its entries are not needed any more.
            for obsolete in [k for k in b_div.keys() if k[:2] == (activity, ot)]:
                b_div.delete(obsolete)
            return True
        if all(o in b_obj for o in typed):
            b_div.ins(key, full)
        return False

    def relations(self) -> Relations:
        """The activity-type relations in B_rel."""

        def having(flag: str) -> frozenset[ActivityType]:
            return frozenset(pair for pair, properties in self.buffers["rel"].items() if flag in properties)

        return Relations(
            rel=frozenset(self.buffers["rel"].keys()), con=having(CON), div=having(DIV), deficient=having(DEF)
        )

    def graph(self) -> DF2Graph:
        """The DF² graph of the buffered arcs, starts, ends and relations."""
        relations = self.relations()
        activities = frozenset(a for a, _ in relations.rel)
        return DF2Graph(
            activities=activities,
            edges=frozenset(
                (a, b)
                for a, b, ot in self.buffers["arc"].keys()
                if a in activities and b in activities and not ((a, ot) in relations.div and (b, ot) in relations.div)
            ),
            starts=activities & frequent(self.buffers["start"].content, self.min_share),
            ends=activities & frequent(self.buffers["end"].content, self.min_share),
        )

    def emit(self) -> OCPT:
        return build_ocpt(mine(self.graph()), self.relations())
