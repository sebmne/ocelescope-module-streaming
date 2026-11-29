"""Object-centric Petri net, as Ocelescope's `PetriNet` resource."""

from ocelescope import Graph, PetriNet


class OCPetriNet(PetriNet):
    def visualize(self) -> Graph:
        return self._visualize_graph()
