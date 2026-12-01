"""PM4Py's inductive miner on directly-follows graphs (IMd), shared by the algorithms that need it."""

from collections.abc import Iterable, Mapping
from typing import Any

from pm4py.algo.discovery.inductive.dtypes.im_dfg import InductiveDFG
from pm4py.algo.discovery.inductive.dtypes.im_ds import IMDataStructureDFG
from pm4py.algo.discovery.inductive.variants.imd import IMD
from pm4py.objects.dfg.obj import DFG
from pm4py.objects.process_tree.obj import ProcessTree
from pm4py.objects.process_tree.utils.generic import fold, tree_sort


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
