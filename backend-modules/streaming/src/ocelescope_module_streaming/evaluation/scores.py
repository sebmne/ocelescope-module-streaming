"""Precision and recall of the elements of a DF² graph and of the activity-type relations.

They complement the footprints of the trees: where no cut applies, the miner returns a flower
model, which hides errors in the graph and in the relations.
"""

from collections.abc import Hashable, Set
from dataclasses import dataclass

from ocelescope_module_streaming.offline_algorithms.df2 import DF2Graph, Relations


@dataclass(frozen=True, slots=True)
class Score:
    """The elements two sets have in common, and those only one of them has.

    Attributes:
        correct: Elements of both the model and the reference.
        extra: Elements of the model only.
        missing: Elements of the reference only.
    """

    correct: int
    extra: int
    missing: int

    @classmethod
    def of(cls, model: Set[Hashable], reference: Set[Hashable]) -> "Score":
        return cls(len(model & reference), len(model - reference), len(reference - model))

    @property
    def precision(self) -> float:
        """The share of the model that is correct; 1 for an empty model."""
        found = self.correct + self.extra
        return self.correct / found if found else 1.0

    @property
    def recall(self) -> float:
        """The share of the reference that is found; 1 for an empty reference."""
        expected = self.correct + self.missing
        return self.correct / expected if expected else 1.0


def compare_graphs(model: DF2Graph, reference: DF2Graph) -> dict[str, Score]:
    return {
        "edges": Score.of(model.edges, reference.edges),
        "starts": Score.of(model.starts, reference.starts),
        "ends": Score.of(model.ends, reference.ends),
    }


def compare_relations(model: Relations, reference: Relations) -> dict[str, Score]:
    return {
        "rel": Score.of(model.rel, reference.rel),
        "con": Score.of(model.con, reference.con),
        "div": Score.of(model.div, reference.div),
        "def": Score.of(model.deficient, reference.deficient),
    }
