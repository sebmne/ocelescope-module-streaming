"""The cache replacement strategies of Liss et al. as heuristics (paper, Table "Cache replacement
strategies").

Each heuristic except random replacement has one private buffer p with the capacity c of the
buffer it serves. On insertion, u sets the statistics p(k) of the key; on eviction or deletion, it
deletes the key. Positions replace timestamps, and ties are broken by the fixed order on the keys
(`Heuristic.order`).

    Heuristic  p(k)                                 h(b, (p), i)
    FIFO       position of the first insertion      argmin p(k), O(log c) amortized
    LRU        position of the last insertion       argmin p(k), O(log c) amortized
    LFU        number of insertions                 argmin p(k), O(log c) amortized
    LFU-DA     both, as a pair (f_k, n_k)           argmin norm(f_k) + norm(n_k), O(d + log c)
    Random     --                                   seeded random key of dom(b), O(1)

FIFO and LRU keep p in the order of the positions they store, so the keys with the least position
come first. Many keys can share it (an event inserts many keys at one position), so the keys of the
least position are kept in a heap by the key order (`_LeastPositionKeys`), which is built once per
position instead of comparing all of them on every eviction. LFU indexes its keys by count, and LFU-DA
keeps the keys of each count by f_k, so that it scores only one key per distinct count d.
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


class _LeastPositionKeys:
    """The keys with the least position of a private buffer that is in the order of its positions,
    least first in the key order: a heap with lazy removal, built from the leading keys of the
    private buffer when their position changes. Keys that later get the same position are added on
    insertion. An entry is current while the key still has that position. It indexes the private
    buffer and holds the same keys, so it does not count towards the memory."""

    def __init__(self, positions: PrivateBuffer[Any, int], order: KeyOrder) -> None:
        self.positions = positions
        self.order = order
        self._position: int | None = None
        self._heap: list[tuple[Any, int, Any]] = []
        # Keeps keys out of the comparison, which need not support it.
        self._tiebreak = itertools.count()

    def inserted(self, key: Any, position: int) -> None:
        if position == self._position:
            heapq.heappush(self._heap, (self.order(key), next(self._tiebreak), key))

    def least(self) -> Any:
        position = self.positions[self.positions.first()]
        if position != self._position:
            self._rebuild(position)
        while True:
            while self._heap:
                key = self._heap[0][2]
                if self.positions.get(key) == position:
                    return key
                heapq.heappop(self._heap)
            self._rebuild(position)

    def _rebuild(self, position: int) -> None:
        self._position = position
        self._heap = [(self.order(key), next(self._tiebreak), key) for key in self.positions.leading()]
        heapq.heapify(self._heap)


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
        self._least = _LeastPositionKeys(self.first, self.order)

    def on_insert(self, key: Any, value: Any, position: int) -> None:
        if key not in self.first:
            self.first.set(key, position)
            self._least.inserted(key, position)

    def on_evict(self, key: Any, value: Any, position: int) -> None:
        self.first.remove(key)

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        return self._least.least()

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
        self._least = _LeastPositionKeys(self.last, self.order)

    def on_insert(self, key: Any, value: Any, position: int) -> None:
        self.last.set(key, position, to_end=True)
        self._least.inserted(key, position)

    def on_evict(self, key: Any, value: Any, position: int) -> None:
        self.last.remove(key)

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        return self._least.least()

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


class _FirstHeap:
    """The keys with one count n_k of LFU-DA, least f_k first and ties by the key order: a heap with
    lazy removal. An entry (f, order, key) is current while the statistics of the key are (f, n);
    the heap is rebuilt when it holds too many stale entries. It indexes the private buffer and holds
    the same keys, so it does not count towards the memory."""

    def __init__(self, count: int, stats: PrivateBuffer[Any, tuple[int, int]], order: KeyOrder) -> None:
        self.count = count
        self.stats = stats
        self.order = order
        self.members: set[Any] = set()
        self._heap: list[tuple[int, Any, int, Any]] = []
        # Keeps keys out of the comparison, which need not support it.
        self._tiebreak = itertools.count()

    def add(self, key: Any, first: int) -> None:
        self.members.add(key)
        heapq.heappush(self._heap, (first, self.order(key), next(self._tiebreak), key))

    def discard(self, key: Any) -> None:
        self.members.discard(key)
        if len(self._heap) > 2 * len(self.members) + 16:
            self._heap = [(self.stats[k][0], self.order(k), next(self._tiebreak), k) for k in self.members]
            heapq.heapify(self._heap)

    def least(self) -> tuple[int, Any]:
        """The least f_k of the keys, and the least key with it."""
        while True:
            first, _, _, key = self._heap[0]
            if key in self.members and self.stats.get(key) == (first, self.count):
                return first, key
            heapq.heappop(self._heap)


@register_heuristic
class LFUDA(Heuristic[Any, Any]):
    """The score norm(f_k) + norm(n_k) is normalized over all buffered keys, so it has no fixed
    order. Among the keys with the same count n_k, however, the one with the least f_k always has
    the least score. The keys are therefore kept in one heap per count, and an eviction scores only
    the least key of each count: O(d + log c) for d distinct counts instead of O(c)."""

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
        # The keys of `stats` by their count, derived from `stats`.
        self._by_count: dict[int, _FirstHeap] = {}
        # The greatest f_k, with lazy removal (negated for the min-heap).
        self._latest: list[tuple[int, int, Any]] = []
        self._tiebreak = itertools.count()

    def on_insert(self, key: Any, value: Any, position: int) -> None:
        first, count = self.stats.get(key, (position, 0))
        if count:
            self._unlink(key, count)
        self.stats.set(key, (first, count + 1))
        bucket = self._by_count.get(count + 1)
        if bucket is None:
            bucket = self._by_count[count + 1] = _FirstHeap(count + 1, self.stats, self.order)
        bucket.add(key, first)
        if count == 0:
            heapq.heappush(self._latest, (-first, next(self._tiebreak), key))
            if len(self._latest) > 2 * len(self.stats) + 16:
                self._latest = [(-f, next(self._tiebreak), k) for k, (f, _) in self.stats.items()]
                heapq.heapify(self._latest)

    def on_evict(self, key: Any, value: Any, position: int) -> None:
        _, count = self.stats.remove(key)
        self._unlink(key, count)

    def _unlink(self, key: Any, count: int) -> None:
        bucket = self._by_count[count]
        bucket.discard(key)
        if not bucket.members:
            del self._by_count[count]

    def _greatest_first(self) -> int:
        while True:
            negated, _, key = self._latest[0]
            stats = self.stats.get(key)
            if stats is not None and stats[0] == -negated:
                return -negated
            heapq.heappop(self._latest)

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        candidates = [(count, *bucket.least()) for count, bucket in self._by_count.items()]
        first_low = min(first for _, first, _ in candidates)
        first_span = self._greatest_first() - first_low
        count_low = min(self._by_count)
        count_span = max(self._by_count) - count_low
        best: list[Any] = []
        best_score = float("inf")
        for count, first, key in candidates:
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
    """Random replacement has no private buffer. It draws an index into dom(b), enumerated in an
    array of the buffered keys; every key is equally likely, whatever the order of the array. A key
    leaves the array by swapping it with the last one, so an eviction takes O(1). The array indexes
    dom(b) and holds the same keys, so it does not count towards the memory."""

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
        self._keys: list[Any] = []
        self._index: dict[Any, int] = {}

    def on_insert(self, key: Any, value: Any, position: int) -> None:
        if key not in self._index:
            self._index[key] = len(self._keys)
            self._keys.append(key)

    def on_evict(self, key: Any, value: Any, position: int) -> None:
        index = self._index.pop(key)
        last = self._keys.pop()
        if index < len(self._keys):
            self._keys[index] = last
            self._index[last] = index

    def select(self, content: Mapping[Any, Any], position: int) -> Any:
        return self._keys[self._random.randrange(len(self._keys))]
