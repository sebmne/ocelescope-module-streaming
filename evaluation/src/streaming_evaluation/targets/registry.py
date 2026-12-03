"""The registry of evaluation targets."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any, Generic, TypeVar

from ocelescope_module_streaming.framework import StreamingAlgorithm
from ocelescope_module_streaming.stream import StreamItem
from pydantic import BaseModel

from streaming_evaluation.scores import Measures

O = TypeVar("O")  # noqa: E741  (the observation)


@dataclass(frozen=True, slots=True)
class Target(Generic[O]):
    """How the runs of an algorithm are evaluated.

    Attributes:
        name: The kind of model, e.g. "OC-DFG".
        observe: What a finished run is compared by, taken from the algorithm after the run.
        offline: The same, from an offline miner, given the whole stream and the parameters of the
            algorithm. It must not share code with the streaming algorithm beyond the definition of
            the model.
        compare: The measures of an observation of a run against the offline observation.
        headline: The measures the report plots, most important first.
    """

    name: str
    observe: Callable[[StreamingAlgorithm[Any]], O]
    offline: Callable[[Sequence[StreamItem], BaseModel], O]
    compare: Callable[[O, O], Measures]
    headline: tuple[str, ...] = ("structural.f1",)


def emitted(algorithm: StreamingAlgorithm[Any]) -> Any:
    """The model of the algorithm, the usual observation."""
    return algorithm.emit()


TARGETS: dict[str, Target[Any]] = {}
"""The targets by algorithm key."""


def register_target(target: Target[Any], *algorithms: str) -> Target[Any]:
    for key in algorithms:
        if key in TARGETS:
            raise ValueError(f"Algorithm {key} already has a target")
        TARGETS[key] = target
    return target


class UnknownTarget(LookupError):
    def __init__(self, key: str) -> None:
        super().__init__(f"No evaluation target is registered for algorithm {key}")


def target_for(key: str) -> Target[Any]:
    try:
        return TARGETS[key]
    except KeyError:
        raise UnknownTarget(key) from None
