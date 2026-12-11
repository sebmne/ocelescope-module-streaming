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

All objects with the same pair (ot, a) share life(ot, a), so among them the one with the least
p_last(o) (and the least key among those) has the greatest score. The objects are therefore kept
in one heap per pair, and an eviction scores only the first object of each pair: O(d + log c) for
d distinct pairs instead of O(c).
"""

import heapq
import itertools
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
        # The objects of `last` by the pair of their value, least p_last(o) and key first: heaps with
        # lazy removal, derived from `last` and the values of the buffer, so they do not count
        # towards the memory. An entry (p, order, _, o) is current while o has the pair and p_last(o) = p.
        self._pair_of: dict[Any, tuple[str, str]] = {}
        self._by_pair: dict[tuple[str, str], list[tuple[int, Any, int, Any]]] = {}
        self._members: dict[tuple[str, str], int] = {}
        self._tiebreak = itertools.count()

    def on_insert(self, key: Any, value: Any, position: int) -> None:
        self.last.set(key, position)
        pair = lifecycle_pair(value)
        previous = self._pair_of.get(key)
        if previous != pair:
            if previous is not None:
                self._members[previous] -= 1
            self._pair_of[key] = pair
            self._members[pair] = self._members.get(pair, 0) + 1
        heap = self._by_pair.setdefault(pair, [])
        heapq.heappush(heap, (position, self.order(key), next(self._tiebreak), key))
        if len(heap) > 2 * self._members[pair] + 16:
            self._by_pair[pair] = heap = [entry for entry in heap if self._current(entry, pair)]
            heapq.heapify(heap)

    def on_evict(self, key: Any, value: Any, position: int) -> None:
        self._forget(key)
        pair = lifecycle_pair(value)
        self.histogram.ins(pair, self.histogram.get(pair, 0) + 1)

    def on_delete(self, key: Any, value: Any, position: int) -> None:
        # A deleted object was not forgotten because of its lifetime, so the histogram, which
        # learns from evictions, ignores it.
        self._forget(key)

    def _forget(self, key: Any) -> None:
        self.last.remove(key)
        self._members[self._pair_of.pop(key)] -= 1

    def _current(self, entry: tuple[int, Any, int, Any], pair: tuple[str, str]) -> bool:
        last, _, _, key = entry
        return self._pair_of.get(key) == pair and self.last.get(key) == last

    def _first(self, pair: tuple[str, str]) -> tuple[Any, int] | None:
        """The object of the pair with the least p_last(o), the least key among those, and p_last(o)."""
        heap = self._by_pair[pair]
        while heap:
            if self._current(heap[0], pair):
                return heap[0][3], heap[0][0]
            heapq.heappop(heap)
        return None

    def life(self, object_type: str, activity: str) -> float:
        """life(ot, a) for the current histogram p_hist."""
        n = sum(count for (ot, _), count in self.histogram.items() if ot == object_type)
        return expected_lifetime(self.histogram.get((object_type, activity), 0), n, self.lifecycle_params.end_lifetime)

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        totals: dict[str, int] = {}
        for (object_type, _), count in self.histogram.items():
            totals[object_type] = totals.get(object_type, 0) + count
        best: list[Any] = []
        best_score = -1.0
        for pair in list(self._by_pair):
            first = self._first(pair)
            if first is None:
                del self._by_pair[pair], self._members[pair]
                continue
            key, last = first
            life = expected_lifetime(
                self.histogram.get(pair, 0), totals.get(pair[0], 0), self.lifecycle_params.end_lifetime
            )
            score = (position - last) / life
            if score > best_score:
                best, best_score = [key], score
            elif score == best_score:
                best.append(key)
        return least(best, self.order)

    def private_buffers(self):
        return (self.last, self.histogram)
