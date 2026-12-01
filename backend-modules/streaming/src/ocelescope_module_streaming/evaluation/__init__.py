"""Comparison of the streaming OCPT algorithm with the offline DF² miner.

Evaluation is outside the framework: it may use unbounded memory and never influences a run.
"""

from ocelescope_module_streaming.evaluation.comparison import Comparison, compare_online
from ocelescope_module_streaming.evaluation.footprint import Footprint, FootprintError, compare_footprints, to_rust4pm
from ocelescope_module_streaming.evaluation.scores import Score, compare_graphs, compare_relations

__all__ = [
    "Comparison",
    "Footprint",
    "FootprintError",
    "Score",
    "compare_footprints",
    "compare_graphs",
    "compare_online",
    "compare_relations",
    "to_rust4pm",
]
