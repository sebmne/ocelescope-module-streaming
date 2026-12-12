"""TOTeMs: compared structurally by their object types, edges and edge annotations.

Löseke (2025) scores annotations by their mean distance on the matching edges. Here, every
annotation is a set of labelled edges (a, b, label), so a wrong label costs precision and recall
like a missing or extra edge.
"""

from collections.abc import Mapping

from ocelescope_module_streaming.models import (
    Totem,
)

from streaming_evaluation.scores import Measures, Score, structural
from streaming_evaluation.targets.registry import Target, emitted, register_target


def totem_components(totem: Totem) -> Mapping[str, set[tuple[str | None, ...]]]:
    """The object types, the edges, and the edges labelled with each annotation."""
    return {
        "types": {(t,) for t in totem.object_types},
        "edges": {(e.source, e.target) for e in totem.edges},
        "temporal": {(e.source, e.target, e.temporal) for e in totem.edges},
        "log_cardinality": {(e.source, e.target, e.log_cardinality) for e in totem.edges},
        "event_cardinality": {(e.source, e.target, e.event_cardinality) for e in totem.edges},
    }


def compare_totems(model: Totem, reference: Totem) -> Measures:
    found, expected = totem_components(model), totem_components(reference)
    return structural({name: Score.of(found[name], expected[name]) for name in found})


TOTEM = register_target(Target("TOTeM", emitted, compare_totems), "liss_totem")
