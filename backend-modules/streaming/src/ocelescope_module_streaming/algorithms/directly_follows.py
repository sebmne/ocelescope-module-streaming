"""Our streaming directly-follows algorithm A_df (Example "Streaming Directly-Follows Algorithm" and
Algorithm "upd of A_df" of our paper).

It is our fixed-buffer adaptation of the directly-follows tracking of Mühlmeyer et al. (BPMW 2026,
Section 3.1), who store the last activity of each object, and the arcs and start activities as sets
without a size limit. They derive the end activities from the tracked objects. A_df counts them in
B_end instead, where those of evicted objects remain until B_end evicts them. Fixed-size buffers
are also used by Liss et al. (SMA4PM 2025), whose arc buffer holds single observations, not counts.

Four buffers:
    obj    object -> (object type, last activity)
    arc    (a', a, ot) -> count
    start  (ot, a) -> count
    end    (ot, a) -> number of objects whose last activity is a

Buffered objects of an event are processed first, so that their entries are the most recent ones
when new objects are inserted. A count in B_end that would drop to 0 is deleted instead, so B_end
holds only end activities and the model is (dom(arc), dom(start), dom(end)). If arc, start and end
never evict and no object is evicted prematurely, it equals the offline directly-follows model.

A_df is not registered, so it cannot be chosen in the app: it is the example of the paper and the
directly-follows part of A_ocpt, not an algorithm of its own.
"""

from collections.abc import Mapping, Sequence
from typing import NamedTuple

from ocelescope_module_streaming.framework import Buffer, BufferSpec, StreamingAlgorithm
from ocelescope_module_streaming.models import DFG, build_ocdfg
from ocelescope_module_streaming.stream import Event, StreamItem, StreamOptions, TypedObject, tobj


class ObjectEntry(NamedTuple):
    """An entry of B_obj."""

    object_type: str
    activity: str


def inc(buffer: Buffer, key: object) -> None:
    """ins(b, k, b[k] + 1), where b[k] = 0 for a key that is not buffered."""
    buffer.ins(key, buffer.get(key, 0) + 1)


def dec(buffer: Buffer, key: object) -> None:
    """del(b, k) if b[k] <= 1, otherwise ins(b, k, b[k] - 1)."""
    count = buffer.get(key, 0)
    if count <= 1:
        buffer.delete(key)
    else:
        buffer.ins(key, count - 1)


def upd_df(buffers: Mapping[str, Buffer], activity: str, objects: Sequence[TypedObject]) -> list[str]:
    """The function upd of A_df, for an event with the given activity and objects.

    Returns:
        The objects that were evicted from B_obj, which A_df does not need but A_ocpt does. An object
        of the event can be among them, if it does not fit into B_obj together with the others.
    """
    b_obj, b_arc, b_start, b_end = (buffers[name] for name in ("obj", "arc", "start", "end"))
    old = [o for o in objects if o.id in b_obj]
    new = [o for o in objects if o.id not in b_obj]
    evicted: list[str] = []
    for o in old:
        entry: ObjectEntry = b_obj[o.id]
        inc(b_arc, (entry.activity, activity, o.type))
        dec(b_end, (o.type, entry.activity))
        inc(b_end, (o.type, activity))
        b_obj.ins(o.id, ObjectEntry(o.type, activity))
    for o in new:
        inc(b_start, (o.type, activity))
        inc(b_end, (o.type, activity))
        removed = b_obj.ins(o.id, ObjectEntry(o.type, activity))
        if removed is not None:
            evicted.append(removed[0])
    return evicted


class DirectlyFollows(StreamingAlgorithm[DFG]):
    key = "df"
    label = "Directly-follows (A_df, our adaptation)"
    description = (
        "Our fixed-buffer adaptation, based on the directly-follows tracking of Mühlmeyer et al. (2026): counters "
        "for arcs, start and end activities, and an object buffer with the last activity of each object. Exact if "
        "the counters never evict and no object is evicted prematurely."
    )
    model_label = "OC-DFG"
    stream = StreamOptions(events=True, o2o_updates=False, attribute_updates=False)
    buffer_specs = (
        BufferSpec(
            "obj",
            "B_obj",
            "The type and last activity of each object.",
            key="object",
            value="(object type, last activity)",
            lifecycle_values=True,
            default_capacity=500,
        ),
        BufferSpec(
            "arc",
            "B_arc",
            "The frequency of each directly-follows arc.",
            key="(a', a, object type)",
            value="count",
            default_capacity=1000,
            holds_model=True,
            model_sized=True,
        ),
        BufferSpec(
            "start",
            "B_start",
            "The frequency of each start activity.",
            key="(object type, activity)",
            value="count",
            default_capacity=200,
            holds_model=True,
            model_sized=True,
        ),
        BufferSpec(
            "end",
            "B_end",
            "The number of objects that currently end with each activity.",
            key="(object type, activity)",
            value="count",
            default_capacity=200,
            holds_model=True,
            model_sized=True,
        ),
    )

    def upd(self, item: StreamItem) -> None:
        if isinstance(item.x, Event):
            upd_df(self.buffers, item.x.activity, tobj(item))

    def emit(self) -> DFG:
        return build_ocdfg(
            dict(self.buffers["arc"].items()), dict(self.buffers["start"].items()), dict(self.buffers["end"].items())
        )
