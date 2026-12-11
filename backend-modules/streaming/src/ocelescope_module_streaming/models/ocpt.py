"""Object-centric process trees (OCPTs, van Detten et al., ICPM 2024) as an Ocelescope resource,
and what they are built from.

An OCPT is built from a divergence-free directly-follows (DF²) graph and the activity-type
relations (Mühlmeyer et al., BPMW 2026): an inductive miner turns the graph into a process tree,
and `build_ocpt` annotates its activity leaves with the relations. A_ocpt finds the graph and the
relations in its buffers; the offline DF² miner of the evaluation finds them in a whole stream.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from typing import Literal

from ocelescope import Resource
from ocelescope.visualization.default.graph import ORDERED_TREE_LAYOUT, Graph, GraphEdge, GraphNode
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


ActivityType = tuple[str, str]
"""A pair (activity, object type)."""


@dataclass(frozen=True, slots=True)
class DF2Graph:
    """A DF² graph (Σ, E, S, Z).

    Attributes:
        activities: The activities Σ.
        edges: The edges E; (a', a) is an edge if a directly follows a' for an object whose type
            does not diverge for both activities.
        starts: The start activities S.
        ends: The end activities Z.
    """

    activities: frozenset[str]
    edges: frozenset[tuple[str, str]]
    starts: frozenset[str]
    ends: frozenset[str]


@dataclass(frozen=True, slots=True)
class Relations:
    """The activity-type relations, as sets of pairs (activity, object type).

    Attributes:
        rel: Related: some event of the activity involves an object of the type.
        con: Convergent: some event of the activity involves several objects of the type.
        div: Divergent: two events of the activity agree on their objects of the type, but not on
            all of their objects.
        deficient: Deficient: related, and some event of the activity involves no object of the type.
    """

    rel: frozenset[ActivityType]
    con: frozenset[ActivityType]
    div: frozenset[ActivityType]
    deficient: frozenset[ActivityType]


class OCPT(Resource):
    """An object-centric process tree."""

    label = "OCPT"
    description = "An object-centric process tree"

    root: OCPTNode

    def visualize(self) -> Graph:
        """Draws the tree from top to bottom. Each activity leaf lists its related object types, with
        the properties div, con and def they have for this activity."""
        nodes: list[GraphNode] = []
        edges: list[GraphEdge] = []

        def draw(node: OCPTNode) -> GraphNode:
            drawn = _draw_leaf(node) if node.kind == "activity" else _draw_symbol(node)
            nodes.append(drawn)
            for child in node.children:
                edges.append(GraphEdge(source=drawn.id, target=draw(child).id))
            return drawn

        draw(self.root)
        return Graph(nodes=nodes, edges=edges, layout_config=ORDERED_TREE_LAYOUT)


def build_ocpt(tree: OCPTNode, relations: Relations) -> OCPT:
    """The OCPT of a mined process tree: every activity leaf gets rel(a), div(a), con(a) and def(a)."""
    return OCPT(root=annotate(tree, relations))


def annotate(node: OCPTNode, relations: Relations) -> OCPTNode:
    """Returns a copy of the tree whose activity leaves carry their activity-type relations."""
    if node.kind != "activity":
        return node.model_copy(update={"children": [annotate(child, relations) for child in node.children]})

    def types(pairs: frozenset[ActivityType]) -> list[str]:
        return sorted(object_type for activity, object_type in pairs if activity == node.activity)

    return node.model_copy(
        update={
            "rel": types(relations.rel),
            "div": types(relations.div),
            "con": types(relations.con),
            "deficient": types(relations.deficient),
        }
    )


def _draw_symbol(node: OCPTNode) -> GraphNode:
    return GraphNode(
        label=SYMBOLS[node.kind], shape="circle", width=36, height=36, color="#ffffff", border_color="#000000"
    )


def _draw_leaf(leaf: OCPTNode) -> GraphNode:
    lines = [leaf.activity or "", *(_type_line(leaf, object_type) for object_type in leaf.rel)]
    length = max(map(len, lines))
    return GraphNode(
        label=" ".join(_unbreakable(line, length) for line in lines),
        shape="rectangle",
        width=10 * length + 30,
        height=17 * len(lines) + 12,
        color="#ffffff",
        border_color="#000000",
    )


def _type_line(leaf: OCPTNode, object_type: str) -> str:
    properties = (("div", leaf.div), ("con", leaf.con), ("def", leaf.deficient))
    marks = [mark for mark, types in properties if object_type in types]
    return f"• {object_type} ({', '.join(marks)})" if marks else f"• {object_type}"


NO_BREAK_SPACE, FIGURE_SPACE = "\u00a0", "\u2007"


def _unbreakable(line: str, length: int) -> str:
    """A line of a label, centered to the given length. The viewer ignores line breaks and wraps
    labels at spaces instead. The line is therefore padded with figure spaces, at which it cannot
    be wrapped and which are as wide as a digit, so that no two lines fit next to each other."""
    return line.replace(" ", NO_BREAK_SPACE).center(length, FIGURE_SPACE)
