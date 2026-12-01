"""The DF² miner, which discovers object-centric process trees (van Detten et al., ICPM 2024).

`miner` finds the DF² graph and the activity-type relations of a log, and `tree` turns them into an
object-centric process tree. The streaming algorithm A_ocpt finds them in its own way, and shares
only `graph` and `tree` with the offline miner.

The inductive miner is a black box: anything that turns a DF² graph into a process tree can be
used. `build_ocpt` takes it as a parameter, with PM4Py's as the default.
"""

from ocelescope_module_streaming.offline_algorithms.df2.graph import ActivityType, DF2Graph, Relations
from ocelescope_module_streaming.offline_algorithms.df2.inductive_miner import mine
from ocelescope_module_streaming.offline_algorithms.df2.miner import offline_df2, offline_ocpt
from ocelescope_module_streaming.offline_algorithms.df2.tree import Miner, annotate, build_ocpt

__all__ = [
    "ActivityType",
    "DF2Graph",
    "Miner",
    "Relations",
    "annotate",
    "build_ocpt",
    "mine",
    "offline_df2",
    "offline_ocpt",
]
