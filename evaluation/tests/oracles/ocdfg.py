"""The offline OC-DFG of Liss et al. (2025), a test oracle for the unbounded run.

It evaluates the model definition of Liss et al. (2025) on one row per object and
event of the whole stream. Its start (end) activities are the activities without incoming
(outgoing) arcs, and one activity per strongly connected component that no arc enters (leaves).
`group_rows` is that definition, so it is shared with the streaming algorithm.
"""

from collections.abc import Sequence

from ocelescope_module_streaming.algorithms.liss_ocdfg import ArcRow, group_rows
from ocelescope_module_streaming.models import DFG, build_ocdfg
from ocelescope_module_streaming.stream import Event, StreamItem, tobj
from pydantic import BaseModel


def offline_liss_ocdfg(stream: Sequence[StreamItem], _params: BaseModel | None = None) -> DFG:
    """The OC-DFG of Liss et al. (2025) of a finite stream."""
    rows: list[ArcRow] = []
    last: dict[str, str] = {}
    for item in stream:
        if not isinstance(item.x, Event):
            continue
        objects = tobj(item)
        for o in objects:
            rows.append(ArcRow(last.get(o.id), item.x.activity, o.id, o.type, 1 / len(objects), None))
            last[o.id] = item.x.activity
    return build_ocdfg(*group_rows(rows))
