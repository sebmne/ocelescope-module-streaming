"""The DF² miner after the DF² graph is known: mine a process tree and annotate its leaves."""

from collections.abc import Callable

from ocelescope_module_streaming.models import OCPT, OCPTNode
from ocelescope_module_streaming.offline_algorithms.df2.graph import DF2Graph, Relations
from ocelescope_module_streaming.offline_algorithms.df2.inductive_miner import mine

Miner = Callable[[DF2Graph], OCPTNode]
"""Discovers a process tree, with activity leaves that are not annotated yet."""


def build_ocpt(graph: DF2Graph, relations: Relations, miner: Miner = mine) -> OCPT:
    """Mines the DF² graph and annotates every leaf with rel(a), div(a), con(a) and def(a)."""
    return OCPT(root=annotate(miner(graph), relations))


def annotate(node: OCPTNode, relations: Relations) -> OCPTNode:
    """Returns a copy of the tree whose activity leaves carry their activity-type relations."""
    if node.kind != "activity":
        return node.model_copy(update={"children": [annotate(child, relations) for child in node.children]})

    def types(pairs: frozenset[tuple[str, str]]) -> list[str]:
        return sorted(object_type for activity, object_type in pairs if activity == node.activity)

    return node.model_copy(
        update={
            "rel": types(relations.rel),
            "div": types(relations.div),
            "con": types(relations.con),
            "deficient": types(relations.deficient),
        }
    )
