"""The cache replacement strategies of Liss et al. as heuristics (paper, Table "Cache replacement
strategies").

Each heuristic except random replacement has one private buffer p with the capacity c of the
buffer it serves. On insertion, u sets the statistics p(k) of the key; on eviction or deletion, it
deletes the key. Positions replace timestamps, and ties are broken by the fixed order on the keys
(`Heuristic.order`).

    Heuristic  p(k)                                 h(b, (p), i)
    FIFO       position of the first insertion      argmin p(k), O(ties)
    LRU        position of the last insertion       argmin p(k), O(ties)
    LFU        number of insertions                 argmin p(k), O(log c)
    LFU-DA     both, as a pair (f_k, n_k)           argmin norm(f_k) + norm(n_k), O(c)
    Random     --                                   seeded random key of dom(b), O(c)

FIFO and LRU keep p in the order of the positions they store, so the keys with the least position
come first; only these are compared in the key order. LFU indexes its keys by count.
"""

import heapq
import itertools
import random
from collections.abc import Mapping
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ocelescope_module_streaming.framework import (
    Clock,
    Heuristic,
    KeyOrder,
    PrivateBuffer,
    PrivateBufferInfo,
    least,
    register_heuristic,
)


@register_heuristic
class FIFO(Heuristic[Any, Any]):
    name = "fifo"
    label = "FIFO"
    description = "Evicts the key that entered the buffer first: argmin p(k), the position of its first insertion."
    private_info = (PrivateBufferInfo("first", "p(k): the position of the first insertion of each key"),)

    def __init__(
        self, capacity: int | None, clock: Clock, params: BaseModel | None = None, order: KeyOrder | None = None
    ) -> None:
        super().__init__(capacity, clock, params, order)
        # In order of the positions, since a key is appended when it enters.
        self.first = PrivateBuffer[Any, int]("first", capacity)

    def on_insert(self, key: Any, value: Any, position: int) -> None:
        if key not in self.first:
            self.first.set(key, position)

    def on_evict(self, key: Any, value: Any, position: int) -> None:
        self.first.remove(key)

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        return least(self.first.leading(), self.order)

    def private_buffers(self):
        return (self.first,)


@register_heuristic
class LRU(Heuristic[Any, Any]):
    name = "lru"
    label = "LRU"
    description = "Evicts the key whose last insertion is the oldest: argmin p(k), the position of its last insertion."
    private_info = (PrivateBufferInfo("last", "p(k): the position of the last insertion of each key"),)

    def __init__(
        self, capacity: int | None, clock: Clock, params: BaseModel | None = None, order: KeyOrder | None = None
    ) -> None:
        super().__init__(capacity, clock, params, order)
        # In order of the positions, since a key moves to the end whenever it is inserted.
        self.last = PrivateBuffer[Any, int]("last", capacity)

    def on_insert(self, key: Any, value: Any, position: int) -> None:
        self.last.set(key, position, to_end=True)

    def on_evict(self, key: Any, value: Any, position: int) -> None:
        self.last.remove(key)

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        return least(self.last.leading(), self.order)

    def private_buffers(self):
        return (self.last,)


class _OrderedKeys:
    """A set of keys that yields its least key in a fixed order in O(log n): a heap with lazy
    removal, rebuilt when it holds too many removed keys. It indexes a private buffer and holds
    the same keys, so it does not count towards the memory."""

    def __init__(self, order: KeyOrder) -> None:
        self.order = order
        self.members: set[Any] = set()
        self._heap: list[tuple[Any, int, Any]] = []
        self._tiebreak = itertools.count()

    def __len__(self) -> int:
        return len(self.members)

    def add(self, key: Any) -> None:
        self.members.add(key)
        heapq.heappush(self._heap, (self.order(key), next(self._tiebreak), key))

    def discard(self, key: Any) -> None:
        self.members.discard(key)
        if len(self._heap) > 2 * len(self.members) + 16:
            self._heap = [(self.order(k), next(self._tiebreak), k) for k in self.members]
            heapq.heapify(self._heap)

    def least(self) -> Any:
        while self._heap[0][2] not in self.members:
            heapq.heappop(self._heap)
        return self._heap[0][2]


@register_heuristic
class LFU(Heuristic[Any, Any]):
    name = "lfu"
    label = "LFU"
    description = "Evicts the key with the fewest insertions since it entered: argmin p(k), its number of insertions."
    private_info = (PrivateBufferInfo("count", "p(k): the number of insertions of each key"),)

    def __init__(
        self, capacity: int | None, clock: Clock, params: BaseModel | None = None, order: KeyOrder | None = None
    ) -> None:
        super().__init__(capacity, clock, params, order)
        self.count = PrivateBuffer[Any, int]("count", capacity)
        # The keys of `count` by their count, derived from `count`.
        self._by_count: dict[int, _OrderedKeys] = {}
        self._min = 0

    def on_insert(self, key: Any, value: Any, position: int) -> None:
        count = self.count.get(key, 0)
        if count:
            self._unlink(key, count)
        self.count.set(key, count + 1)
        bucket = self._by_count.get(count + 1)
        if bucket is None:
            bucket = self._by_count[count + 1] = _OrderedKeys(self.order)
        bucket.add(key)
        if count == 0:
            self._min = 1
        elif count == self._min and count not in self._by_count:
            self._min = count + 1

    def on_evict(self, key: Any, value: Any, position: int) -> None:
        self._unlink(key, self.count.remove(key))

    def _unlink(self, key: Any, count: int) -> None:
        bucket = self._by_count[count]
        bucket.discard(key)
        if not bucket:
            del self._by_count[count]

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        if self._min not in self._by_count:
            self._min = min(self._by_count)
        return self._by_count[self._min].least()

    def private_buffers(self):
        return (self.count,)


@register_heuristic
class LFUDA(Heuristic[Any, Any]):
    name = "lfu_da"
    label = "LFU-DA"
    description = (
        "Evicts the key that is used least and resided longest: argmin norm(f_k) + norm(n_k) for the position f_k "
        "of its first insertion and its number n_k of insertions, with min-max normalization over the buffered keys."
    )
    private_info = (PrivateBufferInfo("first, count", "p(k) = (f_k, n_k) of each key"),)

    def __init__(
        self, capacity: int | None, clock: Clock, params: BaseModel | None = None, order: KeyOrder | None = None
    ) -> None:
        super().__init__(capacity, clock, params, order)
        self.stats = PrivateBuffer[Any, tuple[int, int]]("first, count", capacity)

    def on_insert(self, key: Any, value: Any, position: int) -> None:
        first, count = self.stats.get(key, (position, 0))
        self.stats.set(key, (first, count + 1))

    def on_evict(self, key: Any, value: Any, position: int) -> None:
        self.stats.remove(key)

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        entries = list(self.stats.items())
        firsts = [first for _, (first, _) in entries]
        counts = [count for _, (_, count) in entries]
        first_low, first_span = min(firsts), max(firsts) - min(firsts)
        count_low, count_span = min(counts), max(counts) - min(counts)
        best: list[Any] = []
        best_score = float("inf")
        for key, (first, count) in entries:
            score = _norm(first, first_low, first_span) + _norm(count, count_low, count_span)
            if score < best_score:
                best, best_score = [key], score
            elif score == best_score:
                best.append(key)
        return least(best, self.order)

    def private_buffers(self):
        return (self.stats,)


def _norm(value: float, low: float, span: float) -> float:
    return 0.0 if span == 0 else (value - low) / span


class RandomParams(BaseModel):
    model_config = ConfigDict(extra="forbid")

    seed: int = Field(default=0, title="Seed", description="Seed of the random choices.")


@register_heuristic
class RandomReplacement(Heuristic[Any, Any]):
    """Random replacement has no private buffer. It draws an index into dom(b), enumerated in the
    order of the content; every key is equally likely, whatever that order."""

    name = "random"
    label = "Random"
    description = "Evicts a buffered key chosen uniformly at random (seeded)."
    Params = RandomParams

    def __init__(
        self, capacity: int | None, clock: Clock, params: BaseModel | None = None, order: KeyOrder | None = None
    ) -> None:
        super().__init__(capacity, clock, params, order)
        assert isinstance(self.params, RandomParams)
        self._random = random.Random(self.params.seed)

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        keys = list(content)
        return keys[self._random.randrange(len(keys))]
