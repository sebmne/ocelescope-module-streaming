"""Heuristics (paper, Definition "Heuristic") and their private buffers.

A heuristic H = (P_1, ..., P_m, h, u) has private buffers P_1, ..., P_m, a selection function
h(b, p, i) that picks the key to evict from the content b of the buffer it serves, given the
contents p of its private buffers and the position i of the current item, and an update
u(p, r, i) that changes its private buffers after the served buffer caused the record r = (e, k, v)
at position i. Here, `select` is h, and `on_insert`, `on_evict` and `on_delete` are u for the three
kinds of records. A heuristic sees nothing but b, p, r and i; in particular, it keeps no history.

Statistics per buffered key, such as the position of the first or last insertion, are kept in a
`PrivateBuffer` with the capacity of the buffer the heuristic serves. Its keys are always the
buffered keys, so it never has to evict. A heuristic may also own buffers with their own
heuristics (the histogram of the lifecycle heuristic is a `Buffer` with LFU); every chain of such
buffers ends in a heuristic without them, as the paper requires.

Ties are broken by a fixed order on the keys (paper, Table "Cache replacement strategies"): among
equally ranked keys, the least in the order is selected. The order is a sort key, `natural_order`
by default; an algorithm can be given another one.

Each buffer gets its own heuristic instance, since the private buffers belong to that buffer.
"""

from abc import ABC, abstractmethod
from collections import OrderedDict
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, ClassVar, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

from ocelescope_module_streaming.framework.buffer import Buffer, Clock

K = TypeVar("K")
V = TypeVar("V")
S = TypeVar("S")


KeyOrder = Callable[[Any], Any]
"""A fixed order on keys, as a sort key: k precedes k' if order(k) < order(k')."""


def natural_order(key: Any) -> tuple[Any, ...]:
    """The default order on keys: None, then numbers, then strings, then tuples (componentwise),
    then anything else by type name and repr. It is total, so keys of mixed types can be compared."""
    if key is None:
        return (0,)
    if isinstance(key, bool | int | float):
        return (1, key)
    if isinstance(key, str):
        return (2, key)
    if isinstance(key, tuple):
        return (3, tuple(natural_order(component) for component in key))
    return (4, type(key).__name__, repr(key))


def least(keys: Iterable[Any], order: KeyOrder) -> Any:
    """The least of the given keys in the order, i.e. the key that wins a tie."""
    return min(keys, key=order)


class NoParams(BaseModel):
    """Parameters of a heuristic without parameters."""

    model_config = ConfigDict(extra="forbid")


@dataclass(frozen=True, slots=True)
class PrivateBufferInfo:
    """A description of a private buffer of a heuristic, for the catalog.

    Attributes:
        name: The name of the private buffer.
        description: What it stores.
        capacity: "c" if it has the capacity of the served buffer, otherwise the name of the
            parameter that sets its capacity.
        heuristic: The name of its own heuristic, for private buffers that are `Buffer`s.
    """

    name: str
    description: str
    capacity: str = "c"
    heuristic: str | None = None


class PrivateBuffer(Generic[K, S]):
    """Statistics per buffered key, kept by a heuristic.

    The entries are kept in insertion order, unless the heuristic moves keys to the end. Heuristics
    whose statistics grow with that order (positions of insertions) use it to find the extreme
    statistic quickly; it never decides between keys with equal statistics, which `least` does.

    Args:
        name: The name of the private buffer, unique within its heuristic.
        capacity: The capacity of the buffer the heuristic serves, or None if it is unbounded.
    """

    def __init__(self, name: str, capacity: int | None) -> None:
        self.name = name
        self.capacity = capacity
        self._content: OrderedDict[K, S] = OrderedDict()

    def __len__(self) -> int:
        return len(self._content)

    def __contains__(self, key: object) -> bool:
        return key in self._content

    def __getitem__(self, key: K) -> S:
        return self._content[key]

    def get(self, key: K, default: Any = None) -> Any:
        return self._content.get(key, default)

    def items(self) -> Iterator[tuple[K, S]]:
        return iter(self._content.items())

    def keys(self) -> Iterator[K]:
        return iter(self._content)

    def first(self) -> K:
        """The earliest key in the order of the private buffer."""
        return next(iter(self._content))

    def leading(self) -> list[K]:
        """The earliest keys of the private buffer that share the statistics of the first one."""
        entries = iter(self._content.items())
        first_key, first_stats = next(entries)
        keys = [first_key]
        for key, stats in entries:
            if stats != first_stats:
                break
            keys.append(key)
        return keys

    def set(self, key: K, stats: S, *, to_end: bool = False) -> None:
        """Sets the statistics of a key; with `to_end`, the key moves to the end of the order."""
        if key not in self._content and self.capacity is not None and len(self._content) >= self.capacity:
            raise OverflowError(f"Private buffer {self.name} is full")
        self._content[key] = stats
        if to_end:
            self._content.move_to_end(key)

    def remove(self, key: K) -> S:
        """Removes a key after it was evicted from the buffer the heuristic serves."""
        return self._content.pop(key)


class Heuristic(ABC, Generic[K, V]):
    """An eviction heuristic for a single buffer.

    Subclasses define h as `select` and u as `on_insert`, `on_evict` and `on_delete`.
    Class attributes describe the heuristic in the catalog.

    Args:
        capacity: The capacity of the buffer the heuristic serves.
        clock: The clock of the run.
        params: The validated parameters (an instance of `Params`).
        order: The fixed order on keys that breaks ties; `natural_order` by default.
    """

    name: ClassVar[str]
    label: ClassVar[str]
    description: ClassVar[str]
    Params: ClassVar[type[BaseModel]] = NoParams
    needs_lifecycle_values: ClassVar[bool] = False
    """Whether the heuristic reads an object type and an activity from the values of its buffer."""
    private_info: ClassVar[tuple[PrivateBufferInfo, ...]] = ()
    """Descriptions of the private buffers that `private_buffers` returns."""

    def __init__(
        self,
        capacity: int | None,
        clock: Clock,
        params: BaseModel | None = None,
        order: KeyOrder | None = None,
    ) -> None:
        self.capacity = capacity
        self.clock = clock
        self.params = params if params is not None else self.Params()
        self.order: KeyOrder = order or natural_order

    def on_insert(self, key: K, value: V, position: int) -> None:  # noqa: B027
        """u(p, (ins, key, value), position)."""

    def on_evict(self, key: K, value: V, position: int) -> None:  # noqa: B027
        """u(p, (evict, key, value), position)."""

    def on_delete(self, key: K, value: V, position: int) -> None:
        """u(p, (del, key, value), position). By default, a deletion is handled as an eviction."""
        self.on_evict(key, value, position)

    @abstractmethod
    def select(self, content: Mapping[K, V], position: int) -> K:
        """h(b, p, position): the key to evict from the nonempty content b."""

    def private_buffers(self) -> Sequence["PrivateBuffer[Any, Any] | Buffer[Any, Any]"]:
        """The private buffers of the heuristic."""
        return ()

    @property
    def memory(self) -> float:
        """The total capacity of the private buffers, including those of nested heuristics."""
        total = 0.0
        for private in self.private_buffers():
            if isinstance(private, Buffer):
                total += private.memory
            else:
                total += float("inf") if private.capacity is None else private.capacity
        return total


class HeuristicConfig(BaseModel):
    """A heuristic chosen by name, with its parameters."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(default="fifo", title="Heuristic")
    params: dict[str, Any] = Field(default_factory=dict, title="Parameters")


HEURISTICS: dict[str, type[Heuristic[Any, Any]]] = {}
"""The registered heuristics by name."""

H = TypeVar("H", bound=type[Heuristic[Any, Any]])


def register_heuristic(cls: H) -> H:
    """Class decorator that adds a heuristic to `HEURISTICS`."""
    if cls.name in HEURISTICS:
        raise ValueError(f"Heuristic {cls.name} is already registered")
    HEURISTICS[cls.name] = cls
    return cls


class UnknownHeuristic(LookupError):
    def __init__(self, name: str) -> None:
        super().__init__(f"Unknown heuristic: {name}")
        self.name = name


def heuristic_class(name: str) -> type[Heuristic[Any, Any]]:
    """Returns the registered heuristic `name`.

    Raises:
        UnknownHeuristic: If no heuristic of this name is registered.
    """
    try:
        return HEURISTICS[name]
    except KeyError:
        raise UnknownHeuristic(name) from None


def make_heuristic(
    config: HeuristicConfig, capacity: int | None, clock: Clock, order: KeyOrder | None = None
) -> Heuristic[Any, Any]:
    """Creates a heuristic instance for one buffer from its configuration."""
    cls = heuristic_class(config.name)
    return cls(capacity, clock, cls.Params.model_validate(config.params), order)
