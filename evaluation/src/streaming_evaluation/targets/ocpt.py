"""OCPTs: compared behaviorally by the footprints of the trees, and structurally by the DF² graph
and the activity-type relations they are mined from.

The offline miner is the DF² miner (`offline_df2`). The footprints are the main measure (Löseke
2025 found structural comparisons of mined process models unreliable). The structural scores
catch errors the footprints hide where no cut applies and the miner returns a flower model.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from ocelescope_module_streaming.algorithms import OnlineOCPT
from ocelescope_module_streaming.framework import StreamingAlgorithm
from ocelescope_module_streaming.models import OCPT
from ocelescope_module_streaming.offline_algorithms.df2 import DF2Graph, Relations, build_ocpt, offline_df2
from ocelescope_module_streaming.stream import StreamItem
from pydantic import BaseModel

from streaming_evaluation.footprint import compare_footprints
from streaming_evaluation.scores import Measures, Score, f1, structural
from streaming_evaluation.targets.registry import Target, register_target


@dataclass(frozen=True, slots=True)
class OCPTObservation:
    """The tree and what it is mined from."""

    graph: DF2Graph
    relations: Relations
    tree: OCPT


def observe_ocpt(algorithm: StreamingAlgorithm[Any]) -> OCPTObservation:
    assert isinstance(algorithm, OnlineOCPT)
    return OCPTObservation(algorithm.graph(), algorithm.relations(), algorithm.emit())


def offline_ocpt(stream: Sequence[StreamItem], _params: BaseModel | None = None) -> OCPTObservation:
    graph, relations = offline_df2(stream)
    return OCPTObservation(graph, relations, build_ocpt(graph, relations))


def compare_ocpts(model: OCPTObservation, reference: OCPTObservation) -> Measures:
    """The structural scores of the DF² graph and the relations, and the footprint scores.

    Raises:
        FootprintError: If the footprint tool is missing or rejects a tree.
    """
    graph, relations = model.graph, model.relations
    graph_ref, relations_ref = reference.graph, reference.relations
    measures = structural(
        {
            "edges": Score.of(graph.edges, graph_ref.edges),
            "starts": Score.of(graph.starts, graph_ref.starts),
            "ends": Score.of(graph.ends, graph_ref.ends),
            "rel": Score.of(relations.rel, relations_ref.rel),
            "con": Score.of(relations.con, relations_ref.con),
            "div": Score.of(relations.div, relations_ref.div),
            "def": Score.of(relations.deficient, relations_ref.deficient),
        }
    )
    footprint = compare_footprints(model.tree, reference.tree)
    for category, fitness, precision in (
        ("control", footprint.control_fitness, footprint.control_precision),
        ("multiplicity", footprint.multiplicity_fitness, footprint.multiplicity_precision),
    ):
        measures[f"footprint.{category}.fitness"] = fitness
        measures[f"footprint.{category}.precision"] = precision
        measures[f"footprint.{category}.f1"] = f1(precision, fitness)
    return measures


OCPT_TARGET = register_target(
    Target(
        "OCPT",
        observe_ocpt,
        offline_ocpt,
        compare_ocpts,
        headline=("footprint.control.f1", "footprint.multiplicity.f1", "structural.f1"),
    ),
    "ocpt",
)
