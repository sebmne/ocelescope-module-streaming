import pytest
from pydantic import ValidationError

from ocelescope_module_streaming.models import OCPT, OCPTNode


@pytest.mark.parametrize(
    "node",
    [
        {"kind": "activity"},
        {"kind": "tau", "activity": "a"},
        {"kind": "sequence"},
        {"kind": "loop", "children": [{"kind": "tau"}]},
        {"kind": "tau", "children": [{"kind": "tau"}]},
    ],
)
def test_malformed_nodes_are_rejected(node: dict) -> None:
    with pytest.raises(ValidationError):
        OCPTNode.model_validate(node)


def test_ocpts_are_serialized_and_drawn() -> None:
    leaf = OCPTNode(kind="activity", activity="a", rel=["item", "order"], div=["item"])
    ocpt = OCPT(root=OCPTNode(kind="sequence", children=[leaf, OCPTNode(kind="tau")]))
    assert OCPT.model_validate(ocpt.model_dump()) == ocpt
    drawn = ocpt.visualize()
    labels = [" ".join((node.label or "").split()) for node in drawn.nodes]
    assert labels == ["→", "a • item (div) • order", "τ"]
    assert len(drawn.edges) == 2


def test_leaves_list_one_object_type_per_line() -> None:
    leaf = OCPTNode(kind="activity", activity="place order", rel=["customer order", "item"], con=["item"])
    drawn = OCPT(root=leaf).visualize().nodes[0]
    # The viewer only wraps at ordinary spaces, so these separate the lines.
    lines = (drawn.label or "").split(" ")
    assert [" ".join(line.split()) for line in lines] == ["place order", "• customer order", "• item (con)"]
    assert len({len(line) for line in lines}) == 1
