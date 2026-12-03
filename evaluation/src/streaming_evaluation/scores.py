"""Structural scores: precision and recall of the components of a model, with the offline model as
ground truth (Löseke 2025, Section 6.1).

A model is split into components, e.g. the arcs, start and end activities of an OC-DFG. Each
component is a set, and its precision and recall follow from the elements both sets share. The
structural precision and recall of the model are the means over its components, and the structural
F1 is their harmonic mean. Accuracy is left out: true negatives would have to be counted among all
possible elements, which puts it close to 1 for almost any model.
"""

from collections.abc import Hashable, Mapping, Set
from dataclasses import dataclass
from statistics import fmean

Measures = dict[str, float]
"""Named measures of one run, e.g. {"structural.f1": 0.93, "recall.arcs": 0.88}."""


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


def f1(precision: float, recall: float) -> float:
    """The harmonic mean of precision and recall; 0 if both are 0."""
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


def structural(components: Mapping[str, Score]) -> Measures:
    """The precision and recall of every component, and their means and F1 as `structural.*`.

    Raises:
        ValueError: If there are no components.
    """
    if not components:
        raise ValueError("A structural comparison needs at least one component")
    measures: Measures = {}
    for name, score in components.items():
        measures[f"precision.{name}"] = score.precision
        measures[f"recall.{name}"] = score.recall
    precision = fmean(score.precision for score in components.values())
    recall = fmean(score.recall for score in components.values())
    measures |= {"structural.precision": precision, "structural.recall": recall, "structural.f1": f1(precision, recall)}
    return measures
