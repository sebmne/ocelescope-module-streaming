"""Object-centric process trees (OCPTs, van Detten et al., ICPM 2024) as an Ocelescope resource."""

from collections.abc import Iterator
from typing import Literal

from ocelescope import Resource
from ocelescope.visualization.default.graph import ORDERED_TREE_LAYOUT, EdgeStyle, Graph, GraphEdge, GraphNode
from ocelescope.visualization.util.color import generate_color_map
from pydantic import BaseModel, Field, model_validator

NodeKind = Literal["sequence", "choice", "concurrency", "loop", "activity", "tau"]

SYMBOLS: dict[NodeKind, str] = {"sequence": "→", "choice": "×", "concurrency": "∧", "loop": "↺", "tau": "τ"}


class OCPTNode(BaseModel):
    """A node of an OCPT: an operator with children, an activity leaf, or a silent leaf (tau).

    An activity leaf (a, rel, div, con, def) lists the object types that are related to a, and
    those of them that are divergent, convergent and deficient. The first child of a loop is its
    body, the others are its redo parts.
    """

    kind: NodeKind
    children: list["OCPTNode"] = Field(default_factory=list)
    activity: str | None = None
    rel: list[str] = Field(default_factory=list)
    div: list[str] = Field(default_factory=list)
    con: list[str] = Field(default_factory=list)
    deficient: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _well_formed(self) -> "OCPTNode":
        is_leaf = self.kind in ("activity", "tau")
        if is_leaf and self.children:
            raise ValueError("A leaf has no children")
        if not is_leaf and len(self.children) < (2 if self.kind == "loop" else 1):
            raise ValueError(f"Too few children for a {self.kind} node")
        if (self.kind == "activity") != (self.activity is not None):
            raise ValueError("Exactly the activity leaves have an activity")
        return self

    def leaves(self) -> Iterator["OCPTNode"]:
        """The leaves below this node, from left to right."""
        if not self.children:
            yield self
        for child in self.children:
            yield from child.leaves()

    def notation(self) -> str:
        """The control flow in a compact text form, e.g. ``→(a, ×(b, τ))``."""
        if self.kind == "activity":
            return self.activity or ""
        if self.kind == "tau":
            return SYMBOLS["tau"]
        return f"{SYMBOLS[self.kind]}({', '.join(child.notation() for child in self.children)})"


class OCPT(Resource):
    """An object-centric process tree."""

    label = "OCPT"
    description = "An object-centric process tree"

    root: OCPTNode

    def visualize(self) -> Graph:
        """Draws the tree from top to bottom. Below each activity leaf, dashed lines lead to its
        related object types, with the properties div, con and def they have for this activity."""
        nodes: list[GraphNode] = []
        edges: list[GraphEdge] = []
        colors = generate_color_map(sorted({ot for leaf in self.root.leaves() for ot in leaf.rel}))

        def draw(node: OCPTNode) -> GraphNode:
            drawn = _box(node.activity) if node.activity is not None else _circle(SYMBOLS[node.kind])
            nodes.append(drawn)
            for child in node.children:
                edges.append(GraphEdge(source=drawn.id, target=draw(child).id))
            above = drawn
            for object_type in node.rel:
                below = _box(_type_label(node, object_type), colors[object_type])
                nodes.append(below)
                edges.append(GraphEdge(source=above.id, target=below.id, style=EdgeStyle(dashed=True)))
                above = below
            return drawn

        draw(self.root)
        return Graph(nodes=nodes, edges=edges, layout_config=ORDERED_TREE_LAYOUT)


def _type_label(leaf: OCPTNode, object_type: str) -> str:
    properties = (("div", leaf.div), ("con", leaf.con), ("def", leaf.deficient))
    marks = [mark for mark, types in properties if object_type in types]
    return f"{object_type} ({', '.join(marks)})" if marks else object_type


def _circle(symbol: str) -> GraphNode:
    return GraphNode(label=symbol, shape="circle", width=36, height=36, color="#ffffff", border_color="#000000")


def _box(label: str, color: str = "#ffffff") -> GraphNode:
    return GraphNode(
        label=label, shape="rectangle", width=9 * len(label) + 30, height=28, color=color, border_color="#000000"
    )
