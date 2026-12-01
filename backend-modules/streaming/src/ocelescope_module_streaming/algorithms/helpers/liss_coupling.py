"""The parameter for the optional coupled removal (buffer synchronization) of Liss et al."""

from itertools import permutations
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ocelescope_module_streaming.framework import CouplingSpec

CouplingMode = Literal["off", "objects", "object_types"]


class CouplingParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    coupled_removal: CouplingMode = Field(
        default="off",
        title="Coupled removal",
        description=(
            "After an eviction, delete the entries of objects (or object types) that no longer occur in the "
            "buffer they were evicted from from the other buffers, as in Liss et al.'s buffer synchronization."
        ),
    )


def synchronized(mode: CouplingMode, *buffers: str) -> tuple[CouplingSpec, ...]:
    """The couplings of the buffer synchronization in the given mode: each of the buffers is
    coupled to each other one."""
    label = {"off": "", "objects": "delete entries of lost objects", "object_types": "delete entries of lost types"}
    return tuple(
        CouplingSpec(source, target, label[mode], param="coupled_removal", values=(mode,))
        for source, target in permutations(buffers, 2)
    )
