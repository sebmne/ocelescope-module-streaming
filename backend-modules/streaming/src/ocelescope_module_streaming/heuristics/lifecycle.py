"""The lifecycle heuristic (paper, Definition "Lifecycle Heuristic").

For a buffer whose values carry an object type ot and a last activity a, a full buffer evicts the
object that exceeds its expected lifetime the most:

    h(b, (p_last, p_hist), i) = argmax_{o in dom(b)} (i - p_last(o)) / life(b(o)),

with ties broken by the fixed order on the keys. The expected lifetime life(ot, a) in
[T_int + 1, T_max] follows Mühlmeyer et al.: it is short if a often ends lifecycles of type ot,
judged by the histogram p_hist of the values of evicted objects.

Private buffers: p_last holds the position of the last insertion of each object, with the
capacity of the served buffer; p_hist is a `Buffer` (U_type x U_act -> N) with capacity c_hist and
its own LFU. On insertion, u sets p_last(o); on eviction of (o, (ot, a)), it deletes o from p_last
and increments p_hist[(ot, a)]; on deletion, it only deletes o from p_last.
"""

import math
from collections.abc import Mapping
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ocelescope_module_streaming.framework import (
    Buffer,
    Clock,
    Heuristic,
    KeyOrder,
    PrivateBuffer,
    PrivateBufferInfo,
    least,
    register_heuristic,
)
from ocelescope_module_streaming.heuristics.cache import LFU


class LifecycleParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    t_int: int = Field(
        default=200, ge=0, title="T_int", description="Inactivity (in items) an object can have in any case."
    )
    t_max: int = Field(default=2000, ge=1, title="T_max", description="The longest expected lifetime (in items).")
    c_hist: int = Field(default=100, ge=1, title="c_hist", description="Capacity of the end-activity histogram.")
    z: float = Field(default=1.0, gt=0, title="z", description="Width of the credible interval.")

    @model_validator(mode="after")
    def _ordered(self) -> "LifecycleParams":
        if self.t_int >= self.t_max:
            raise ValueError("T_int must be smaller than T_max")
        return self


def expected_lifetime(n_a: int, n: int, params: LifecycleParams) -> int:
    """life(ot, a), given n completed lifecycles of type ot, of which n_a end with a.

    The confidence kappa is the lower bound of the Beta-binomial credible interval of Mühlmeyer
    et al. that a ends a lifecycle of type ot.
    """
    pi = (n_a + 1) / (n + 2)
    variance = (n_a + 1) * (n - n_a + 1) / ((n + 2) ** 2 * (n + 3))
    kappa = max(0.0, pi - params.z * math.sqrt(variance))
    if kappa == 0:
        return params.t_max
    if kappa >= 0.9999:
        return params.t_int + 1
    return params.t_int + math.ceil((params.t_max - params.t_int) * 0.95 ** (kappa / (1 - kappa)))


def lifecycle_pair(value: Any) -> tuple[str, str]:
    """The pair (ot, a) of a buffered value: its attributes `object_type` and `activity`, or its
    first two components."""
    if hasattr(value, "object_type") and hasattr(value, "activity"):
        return str(value.object_type), str(value.activity)
    object_type, activity = value[0], value[1]
    return str(object_type), str(activity)


@register_heuristic
class Lifecycle(Heuristic[Any, Any]):
    name = "lifecycle"
    label = "Lifecycle"
    description = (
        "Evicts the object that exceeds its expected lifetime the most: argmax (i − p_last(o)) / life(b(o)). "
        "The lifetime is learned from a bounded histogram of evicted (object type, last activity) pairs."
    )
    Params = LifecycleParams
    needs_lifecycle_values = True
    private_info = (
        PrivateBufferInfo("last", "p_last(o): the position of the last insertion of each object"),
        PrivateBufferInfo(
            "histogram",
            "(object type, activity) → number of evictions ending there",
            capacity="c_hist",
            heuristic="lfu",
        ),
    )

    def __init__(
        self, capacity: int | None, clock: Clock, params: BaseModel | None = None, order: KeyOrder | None = None
    ) -> None:
        super().__init__(capacity, clock, params, order)
        assert isinstance(self.params, LifecycleParams)
        self.lifecycle_params: LifecycleParams = self.params
        self.last = PrivateBuffer[Any, int]("last", capacity)
        histogram_capacity = self.lifecycle_params.c_hist
        # The histogram has its own keys (ot, a), so its LFU breaks ties in their natural order,
        # not in the order on the objects of the served buffer.
        self.histogram: Buffer[tuple[str, str], int] = Buffer(
            "histogram", histogram_capacity, LFU(histogram_capacity, clock), clock
        )

    def on_insert(self, key: Any, value: Any, position: int) -> None:
        self.last.set(key, position)

    def on_evict(self, key: Any, value: Any, position: int) -> None:
        self.last.remove(key)
        pair = lifecycle_pair(value)
        self.histogram.ins(pair, self.histogram.get(pair, 0) + 1)

    def on_delete(self, key: Any, value: Any, position: int) -> None:
        # A deleted object was not forgotten because of its lifetime, so the histogram, which
        # learns from evictions, ignores it.
        self.last.remove(key)

    def life(self, object_type: str, activity: str) -> int:
        """life(ot, a) for the current histogram p_hist."""
        n = sum(count for (ot, _), count in self.histogram.items() if ot == object_type)
        return expected_lifetime(self.histogram.get((object_type, activity), 0), n, self.lifecycle_params)

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        totals: dict[str, int] = {}
        for (object_type, _), count in self.histogram.items():
            totals[object_type] = totals.get(object_type, 0) + count
        lifetimes: dict[tuple[str, str], int] = {}
        best: list[Any] = []
        best_score = -1.0
        for key, value in content.items():
            pair = lifecycle_pair(value)
            life = lifetimes.get(pair)
            if life is None:
                n_a = self.histogram.get(pair, 0)
                life = lifetimes[pair] = expected_lifetime(n_a, totals.get(pair[0], 0), self.lifecycle_params)
            score = (position - self.last[key]) / life
            if score > best_score:
                best, best_score = [key], score
            elif score == best_score:
                best.append(key)
        return least(best, self.order)

    def private_buffers(self):
        return (self.last, self.histogram)
