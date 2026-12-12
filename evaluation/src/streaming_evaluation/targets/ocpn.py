"""OCPNs: compared structurally by their pairs and variable arcs (Löseke 2025, Section 6.1)."""

from collections import defaultdict

from ocelescope.resource.default.petri_net import ArcType, PetriNet

from streaming_evaluation.scores import Measures, Score, structural
from streaming_evaluation.targets.registry import Target, emitted, register_target


def ocpn_elements(net: PetriNet) -> dict[str, set[tuple[str, ...]]]:
    """The pairs (ot, a, b) of activities joined by a path through places of type ot and silent
    transitions, and the pairs (ot, a) of activities with a variable arc to a place of type ot."""
    places = {place.name: place.object_type for place in net.places}
    labels = {transition.name: transition.label for transition in net.transitions}
    after: dict[str, set[str]] = defaultdict(set)
    variable: set[tuple[str, ...]] = set()
    for arc in net.arcs:
        after[arc.source].add(arc.target)
        place, transition = (arc.source, arc.target) if arc.source in places else (arc.target, arc.source)
        label = labels.get(transition)
        if arc.type == ArcType.VARIABLE and label is not None:
            variable.add((places[place], label))

    pairs: set[tuple[str, ...]] = set()
    for source, label in labels.items():
        if label is None:
            continue
        for start in after[source]:
            object_type = places[start]
            seen, frontier = {start}, [start]
            while frontier:
                for node in after[frontier.pop()]:
                    if node in seen or (node in places and places[node] != object_type):
                        continue
                    seen.add(node)
                    target = labels.get(node)
                    if node in places or target is None:
                        frontier.append(node)
                    else:
                        pairs.add((object_type, label, target))
    return {"pairs": pairs, "variable": variable}


def compare_ocpns(model: PetriNet, reference: PetriNet) -> Measures:
    """Precision and recall of the pairs and the variable arcs."""
    found, expected = ocpn_elements(model), ocpn_elements(reference)
    return structural({name: Score.of(found[name], expected[name]) for name in ("pairs", "variable")})


LISS_OCPN = register_target(Target("OCPN", emitted, compare_ocpns), "liss_ocpn")
