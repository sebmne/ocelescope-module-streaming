"""OC-DFGs: compared structurally by their arcs, start activities and end activities."""

from ocelescope_module_streaming.models import DFG
from ocelescope_module_streaming.models.dfg import ocdfg_elements

from streaming_evaluation.scores import Measures, Score, structural
from streaming_evaluation.targets.registry import Target, emitted, register_target


def compare_ocdfgs(model: DFG, reference: DFG) -> Measures:
    """Precision and recall of the arcs, start activities and end activities."""
    found, expected = ocdfg_elements(model), ocdfg_elements(reference)
    return structural({name: Score.of(found[name], expected[name]) for name in ("arcs", "starts", "ends")})


LISS_OCDFG = register_target(Target("OC-DFG", emitted, compare_ocdfgs), "liss_ocdfg")
