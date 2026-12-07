"""The streaming directly-follows algorithm A_df' (issue #5), a variant of A_df.

The buffers are those of A_df, but B_end is written only when an object is evicted from B_obj: its
last activity is then counted as an end activity. Objects that are still buffered are unfinished
and do not contribute an end activity. B_end thus needs no decrements. As long as B_end evicts
nothing, the counts of A_df are those of A_df' plus the last activities of the buffered objects.

A_df' is not registered, so it cannot be chosen in the app.
"""

from collections.abc import Mapping, Sequence

from ocelescope_module_streaming.algorithms.directly_follows import DirectlyFollows, ObjectEntry, inc
from ocelescope_module_streaming.framework import (
    Buffer,
    BufferSpec,
    CouplingSpec,
    StreamingAlgorithm,
)
from ocelescope_module_streaming.models import DFG, build_ocdfg
from ocelescope_module_streaming.stream import Event, StreamItem, StreamOptions, TypedObject, tobj

BUFFERS = (
    *(spec for spec in DirectlyFollows.buffer_specs if spec.name in ("obj", "arc", "start")),
    BufferSpec(
        "end",
        "B_end",
        "How often each activity was the last activity of an evicted object.",
        key="(object type, activity)",
        value="count",
        default_capacity=200,
        holds_model=True,
        model_sized=True,
    ),
)


def upd_df_prime(buffers: Mapping[str, Buffer], activity: str, objects: Sequence[TypedObject]) -> None:
    """The function upd of A_df', for an event with the given activity and objects."""
    b_obj, b_arc, b_start, b_end = (buffers[name] for name in ("obj", "arc", "start", "end"))
    # Buffered objects first (a stable sort), so that their entries are the most recent ones when
    # new objects are inserted.
    for o in sorted(objects, key=lambda o: o.id not in b_obj):
        if o.id in b_obj:
            inc(b_arc, (b_obj[o.id].activity, activity, o.type))
        else:
            inc(b_start, (o.type, activity))
        entry = b_obj.ins(o.id, ObjectEntry(o.type, activity))
        if entry is not None:
            _, last = entry
            inc(b_end, (last.object_type, last.activity))


class DirectlyFollowsPrime(StreamingAlgorithm[DFG]):
    key = "df_prime"
    label = "Directly-follows (A_df')"
    description = (
        "A variant of A_df that counts the last activity of an object as an end activity only when the object is "
        "evicted. Objects that are still buffered have no end activity."
    )
    model_label = "OC-DFG"
    stream = StreamOptions(events=True, o2o_updates=False, attribute_updates=False)
    buffer_specs = BUFFERS
    couplings = (CouplingSpec("obj", "end", "count the last activity of o"),)

    def upd(self, item: StreamItem) -> None:
        if isinstance(item.x, Event):
            upd_df_prime(self.buffers, item.x.activity, tobj(item))

    def emit(self) -> DFG:
        arcs, starts, ends = (dict(self.buffers[name].items()) for name in ("arc", "start", "end"))
        return build_ocdfg(arcs, starts, ends)
