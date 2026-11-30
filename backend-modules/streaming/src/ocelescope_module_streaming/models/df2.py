"""Divergence-free directly-follows (DF²) graphs and activity-type relations (van Detten et al.,
ICPM 2024; Mühlmeyer et al., BPMW 2026).

These are plain data. The offline miner and the streaming algorithm both produce them, each from
its own definition, and `mining.build_ocpt` turns them into an object-centric process tree.
"""

from dataclasses import dataclass

ActivityType = tuple[str, str]
"""A pair (activity, object type)."""


@dataclass(frozen=True, slots=True)
class DF2Graph:
    """A DF² graph (Σ, E, S, Z).

    Attributes:
        activities: The activities Σ.
        edges: The edges E; (a', a) is an edge if a directly follows a' for an object whose type
            does not diverge for both activities.
        starts: The start activities S.
        ends: The end activities Z.
    """

    activities: frozenset[str]
    edges: frozenset[tuple[str, str]]
    starts: frozenset[str]
    ends: frozenset[str]


@dataclass(frozen=True, slots=True)
class Relations:
    """The activity-type relations, as sets of pairs (activity, object type).

    Attributes:
        rel: Related: some event of the activity involves an object of the type.
        con: Convergent: some event of the activity involves several objects of the type.
        div: Divergent: two events of the activity agree on their objects of the type, but not on
            all of their objects.
        deficient: Deficient: related, and some event of the activity involves no object of the type.
    """

    rel: frozenset[ActivityType]
    con: frozenset[ActivityType]
    div: frozenset[ActivityType]
    deficient: frozenset[ActivityType]
