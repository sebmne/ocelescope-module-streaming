"""The lifecycle heuristic (paper, Definition "Lifecycle Heuristic").

For a buffer whose values carry an object type ot and a last activity a, a full buffer evicts the
object that exceeds its expected lifetime the most:

    h(b, (p_last, p_hist), i) = argmax_{o in dom(b)} (i - p_last(o)) / life(b(o)),

with ties broken by the fixed order on the keys. The expected lifetime life(ot, a) in (rho, 1]
follows Mühlmeyer et al.: it is short if a often ends lifecycles of type ot, judged by the
histogram p_hist of the values of evicted objects.

Mühlmeyer et al. measure lifetimes in items, between T_hint and T_max. Here lifetimes are only
compared with each other, so scaling both does not change which object is evicted, and only the
ratio rho = T_hint / T_max remains.

Private buffers: p_last holds the position of the last insertion of each object, with the
capacity of the served buffer; p_hist is a `Buffer` (U_type x U_act -> N) with capacity c_hist and
its own LFU. On insertion, u sets p_last(o); on eviction of (o, (ot, a)), it deletes o from p_last
and increments p_hist[(ot, a)]; on deletion, it only deletes o from p_last.
"""

import math
from collections.abc import Mapping
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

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

    end_lifetime: float = Field(
        default=0.1,
        gt=0,
        le=1,
        title="End lifetime ρ",
        description=(
            "How long an object is kept after an activity that is sure to end its lifecycle, compared with an "
            "activity that never does. 0.1: a tenth as long. 1: equally long, so the last activity does not "
            "matter, as in LRU."
        ),
    )
    c_hist: int = Field(default=100, ge=1, title="c_hist", description="Capacity of the end-activity histogram.")


Z = 1.0
"""The width of the credible interval, in standard deviations, as in Mühlmeyer et al."""


def expected_lifetime(n_a: int, n: int, end_lifetime: float) -> float:
    """life(ot, a), given n evicted objects of type ot, of which n_a had the last activity a.

    The confidence kappa is the lower bound of the Beta-binomial credible interval of Mühlmeyer
    et al. that a ends a lifecycle of type ot. The lifetime is 1 for kappa = 0 and approaches
    `end_lifetime` (rho) as kappa approaches 1.
    """
    pi = (n_a + 1) / (n + 2)
    variance = (n_a + 1) * (n - n_a + 1) / ((n + 2) ** 2 * (n + 3))
    kappa = max(0.0, pi - Z * math.sqrt(variance))
    return end_lifetime + (1 - end_lifetime) * 0.95 ** (kappa / (1 - kappa))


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

    def life(self, object_type: str, activity: str) -> float:
        """life(ot, a) for the current histogram p_hist."""
        n = sum(count for (ot, _), count in self.histogram.items() if ot == object_type)
        return expected_lifetime(self.histogram.get((object_type, activity), 0), n, self.lifecycle_params.end_lifetime)

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        totals: dict[str, int] = {}
        for (object_type, _), count in self.histogram.items():
            totals[object_type] = totals.get(object_type, 0) + count
        lifetimes: dict[tuple[str, str], float] = {}
        best: list[Any] = []
        best_score = -1.0
        for key, value in content.items():
            pair = lifecycle_pair(value)
            life = lifetimes.get(pair)
            if life is None:
                n_a = self.histogram.get(pair, 0)
                life = lifetimes[pair] = expected_lifetime(
                    n_a, totals.get(pair[0], 0), self.lifecycle_params.end_lifetime
                )
            score = (position - self.last[key]) / life
            if score > best_score:
                best, best_score = [key], score
            elif score == best_score:
                best.append(key)
        return least(best, self.order)

    def private_buffers(self):
        return (self.last, self.histogram)
