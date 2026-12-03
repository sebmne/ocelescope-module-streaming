"""The inductive miner for DF² graphs.

The DF² graph is passed to PM4Py's miner as it is. Two properties of PM4Py's miner are visible from
outside: activities without any edge, start or end are unknown to it and do not appear in the tree,
and where no cut applies, it returns a flower model.
"""

from pm4py.objects.process_tree.obj import ProcessTree

from ocelescope_module_streaming.inductive_miner import inductive_miner
from ocelescope_module_streaming.models import NodeKind, OCPTNode
from ocelescope_module_streaming.offline_algorithms.df2.graph import DF2Graph

_KINDS: dict[str, NodeKind] = {"->": "sequence", "X": "choice", "+": "concurrency", "*": "loop"}


def mine(graph: DF2Graph) -> OCPTNode:
    """Mines a process tree from the DF² graph; its activity leaves are not annotated.

    An empty graph yields a single silent leaf.
    """
    return _convert(inductive_miner(graph.edges, graph.starts, graph.ends))


def _convert(tree: ProcessTree) -> OCPTNode:
    if tree.operator is not None:
        kind = _KINDS[tree.operator.value]
        return OCPTNode(kind=kind, children=[_convert(child) for child in tree.children])
    if tree.label is None:
        return OCPTNode(kind="tau")
    return OCPTNode(kind="activity", activity=tree.label)
