"""PM4Py's inductive miner on directly-follows graphs (IMd), shared by the OCPN of Liss et al. and A_ocpt.

`inductive_miner` mines a PM4Py process tree from a directly-follows graph. `mine` mines the DF²
graph of A_ocpt and converts the result to an `OCPTNode` whose activity leaves are not annotated
yet. Two properties of PM4Py's miner are visible from outside: activities without any edge, start
or end are unknown to it and do not appear in the tree, and where no cut applies, it returns a
flower model.
"""

from collections.abc import Iterable, Mapping
from typing import Any

from pm4py.algo.discovery.inductive.dtypes.im_dfg import InductiveDFG
from pm4py.algo.discovery.inductive.dtypes.im_ds import IMDataStructureDFG
from pm4py.algo.discovery.inductive.variants.imd import IMD
from pm4py.objects.dfg.obj import DFG
from pm4py.objects.process_tree.obj import ProcessTree
from pm4py.objects.process_tree.utils.generic import fold, tree_sort

from ocelescope_module_streaming.models import DF2Graph, NodeKind, OCPTNode

_KINDS: dict[str, NodeKind] = {"->": "sequence", "X": "choice", "+": "concurrency", "*": "loop"}


class _InductiveMiner(IMD):
    """IMd with a repaired base case.

    PM4Py's base case for a single activity reads the label from the start activities only, and
    fails with an IndexError if the activity is only an end activity.
    """

    def apply(self, obj: IMDataStructureDFG, parameters: dict[str, Any] | None = None) -> ProcessTree:
        dfg = obj.dfg
        activities = set(dfg.start_activities) | set(dfg.end_activities)
        if not obj.data_structure.skip and not dfg.graph and len(activities) == 1:
            return ProcessTree(label=activities.pop())
        return super().apply(obj, parameters)


def inductive_miner(
    edges: Iterable[tuple[str, str]],
    starts: Iterable[str],
    ends: Iterable[str],
    parameters: Mapping[str, Any] | None = None,
) -> ProcessTree:
    """Mines a process tree from a directly-follows graph. An empty graph yields a silent leaf.

    Args:
        edges: The edges of the graph.
        starts: The start activities.
        ends: The end activities.
        parameters: Parameters of PM4Py's miner.
    """
    # Sorted, so that equal graphs yield equal trees. Frequencies do not matter to IMd.
    dfg = DFG(dict.fromkeys(sorted(edges), 1), dict.fromkeys(sorted(starts), 1), dict.fromkeys(sorted(ends), 1))
    tree = fold(_InductiveMiner({}).apply(IMDataStructureDFG(InductiveDFG(dfg)), dict(parameters or {})))
    tree_sort(tree)
    return tree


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
