"""Object-centric Petri nets, as Ocelescope's `PetriNet` resource."""

from collections.abc import Collection, Mapping

from ocelescope import Graph, PetriNet
from ocelescope.resource.default.petri_net import Arc, ArcType, Place, Transition
from pm4py.objects.conversion.process_tree.variants import to_petri_net
from pm4py.objects.process_tree.obj import ProcessTree


class OCPetriNet(PetriNet):
    def visualize(self) -> Graph:
        return self._visualize_graph()


def build_ocpn(trees: Mapping[str, ProcessTree], variable: Collection[tuple[str, str]]) -> OCPetriNet:
    """Converts one process tree per object type to Petri nets and merges them at their activities.

    Args:
        trees: The process tree of each object type.
        variable: The pairs (object type, activity) whose arcs are variable.
    """
    ocpn = OCPetriNet()
    activities: set[str] = set()
    for object_type, tree in sorted(trees.items()):
        net, initial, final = to_petri_net.apply(tree)
        names: dict[object, str] = {}
        for index, place in enumerate(sorted(net.places, key=lambda place: place.name)):
            names[place] = f"{object_type}/place {index}"
            ocpn.add_place(Place(name=names[place], object_type=object_type))
        for index, transition in enumerate(sorted(net.transitions, key=lambda t: (t.label or "", t.name))):
            if transition.label is None:
                names[transition] = f"{object_type}/silent {index}"
                ocpn.add_transition(Transition(name=names[transition]))
                continue
            names[transition] = f"activity/{transition.label}"
            if transition.label not in activities:
                activities.add(transition.label)
                ocpn.add_transition(Transition(name=names[transition], label=transition.label))
        for arc in sorted(net.arcs, key=lambda arc: (names[arc.source], names[arc.target])):
            label = getattr(arc.source, "label", None) or getattr(arc.target, "label", None)
            kind = ArcType.VARIABLE if (object_type, label) in variable else ArcType.NORMAL
            ocpn.add_arc(Arc(source=names[arc.source], target=names[arc.target], type=kind))
        ocpn.initial_marking.update({names[place]: tokens for place, tokens in initial.items()})
        ocpn.final_marking.update({names[place]: tokens for place, tokens in final.items()})
    return ocpn
