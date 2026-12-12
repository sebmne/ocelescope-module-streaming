"""Footprint-based comparison of OCPTs (van Detten et al., BPM 2026).

The scores come from rust4pm through the command-line tool in `tools/footprint`, which has to be
built once with `cargo build --release`. The environment variable OCPT_FOOTPRINT can point to
another location of the tool.
"""

import json
import os
import subprocess
import tempfile
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ocelescope_module_streaming.models import OCPT, OCPTNode

DEFAULT_TOOL = Path(__file__).resolve().parents[3] / "tools" / "footprint" / "target" / "release" / "footprint"

_OPERATORS: dict[str, Any] = {
    "sequence": "Sequence",
    "choice": "ExclusiveChoice",
    "concurrency": "Concurrency",
    "loop": {"Loop": None},
}


class FootprintError(RuntimeError):
    """Raised if the tool is missing or rejects a tree."""


@dataclass(frozen=True, slots=True)
class Footprint:
    """Fitness and precision of a model with respect to a reference, per category of patterns."""

    control_fitness: float
    control_precision: float
    multiplicity_fitness: float
    multiplicity_precision: float


def footprint_tool() -> Path:
    """The path of the command-line tool, whether it exists or not."""
    return Path(os.environ.get("OCPT_FOOTPRINT", DEFAULT_TOOL))


def compare_footprints(model: OCPT, reference: OCPT) -> Footprint:
    """Compares the footprints of two trees.

    Raises:
        FootprintError: If the tool is missing or rejects a tree.
    """
    tool = footprint_tool()
    if not tool.exists():
        raise FootprintError(f"{tool} is missing; run `cargo build --release` in tools/footprint")
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for name, tree in (("reference", reference), ("model", model)):
            paths.append(Path(folder) / f"{name}.json")
            paths[-1].write_text(json.dumps(to_rust4pm(tree)))
        result = subprocess.run([tool, *paths], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise FootprintError(result.stderr.strip())
    scores = json.loads(result.stdout)
    control, multiplicity = scores["control_flow"], scores["multiplicity"]
    return Footprint(control["fitness"], control["precision"], multiplicity["fitness"], multiplicity["precision"])


def to_rust4pm(ocpt: OCPT) -> dict[str, Any]:
    """The JSON representation of an OCPT in rust4pm."""
    return {"root": _node(ocpt.root)}


def _node(node: OCPTNode) -> dict[str, Any]:
    identifier = str(uuid.uuid4())
    if node.children:
        children = [_node(child) for child in node.children]
        return {"Operator": {"uuid": identifier, "operator_type": _OPERATORS[node.kind], "children": children}}
    return {
        "Leaf": {
            "uuid": identifier,
            "activity_label": "Tau" if node.activity is None else {"Activity": node.activity},
            "related_ob_types": node.rel,
            "divergent_ob_types": node.div,
            "convergent_ob_types": node.con,
            "deficient_ob_types": node.deficient,
        }
    }
