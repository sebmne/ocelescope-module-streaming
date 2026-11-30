"""From a DF² graph to an object-centric process tree.

The inductive miner is a black box: anything that turns a DF² graph into a process tree can be
used. `build_ocpt` takes it as a parameter, with PM4Py's as the default.
"""

from ocelescope_module_streaming.mining.ocpt import Miner, annotate, build_ocpt
from ocelescope_module_streaming.mining.pm4py_miner import mine

__all__ = ["Miner", "annotate", "build_ocpt", "mine"]
