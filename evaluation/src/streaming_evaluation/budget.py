"""Memory budgets.

The memory of a buffer is its capacity plus the memory of the private buffers of its heuristic. The
need of a buffer is the memory it takes to hold its peak in the run without evictions, with the
private buffers its heuristic H needs then. The reference memory M_H of H is the sum of the needs
of all buffers: the most memory a run with H ever needs. It differs between heuristics (random
replacement has no private buffer, the other cache heuristics double the capacity), so every
heuristic is measured against its own M_H. A budget fraction f splits M = f * M_H by water-filling,
M_p = min(need_p, level), with the highest level whose budgets add up to at most M. At f = 1,
every participant receives its need, so every buffer holds its peak and nothing is evicted.

The participants are the buffers and the private buffers whose capacity is a parameter of the
heuristic rather than tied to the served buffer (the histogram of the lifecycle heuristic, whose
need is all eta pairs). Such a private buffer gets the largest capacity whose memory fits into its
budget (at least 1, at most its need); the served buffer then gets the largest capacity whose
memory, including all private buffers, fits into the budgets of both. Other private buffers grow
with the served buffer and are part of its need.

The peaks do not depend on H: a run without evictions never asks its heuristic. So M_H follows from
the peaks of the one unbounded run, and needs no unbounded run per heuristic.

The memory of a heuristic is never computed by hand: `memory_of` builds the buffer and asks it, so
any registered heuristic is budgeted correctly. A heuristic with a private buffer of its own
capacity declares it as a `PrivateShare`.
"""

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from math import floor

from ocelescope_module_streaming.framework import (
    Buffer,
    BufferConfig,
    BufferSpec,
    Clock,
    HeuristicConfig,
    heuristic_class,
    make_heuristic,
)
from ocelescope_module_streaming.stream import Event, StreamItem, tobj


@dataclass(frozen=True, slots=True)
class StreamFacts:
    """What budget rules may know about a stream.

    Attributes:
        type_activity_pairs: The number of distinct pairs of an object type and an activity of an
            event (eta).
    """

    type_activity_pairs: int

    @classmethod
    def of(cls, stream: Iterable[StreamItem]) -> "StreamFacts":
        pairs = {(o.type, item.x.activity) for item in stream if isinstance(item.x, Event) for o in tobj(item)}
        return cls(type_activity_pairs=len(pairs))


@dataclass(frozen=True, slots=True)
class PrivateShare:
    """A private buffer whose capacity is a parameter of its heuristic, budgeted as a participant of
    its own.

    Attributes:
        name: Its name, appended to that of the served buffer in `Allocation.budgets`.
        need: Its memory when it holds all it can ever hold, given the facts of the stream.
        with_budget: The heuristic with the parameter set for a budget of the private buffer.
    """

    name: str
    need: Callable[[StreamFacts], float]
    with_budget: Callable[[HeuristicConfig, float, StreamFacts], HeuristicConfig]


PRIVATE_SHARES: dict[str, PrivateShare] = {}
"""The private shares by heuristic name; heuristics without one have only private buffers that grow
with the served buffer."""


def register_private_share(heuristic: str, share: PrivateShare) -> None:
    if heuristic in PRIVATE_SHARES:
        raise ValueError(f"Heuristic {heuristic} already has a private share")
    PRIVATE_SHARES[heuristic] = share


HISTOGRAM = HeuristicConfig(name="lfu")
"""The heuristic of the histogram of the lifecycle heuristic."""


def _histogram_need(facts: StreamFacts) -> float:
    return memory_of(HISTOGRAM, max(1, facts.type_activity_pairs))


def _histogram_with_budget(config: HeuristicConfig, budget: float, facts: StreamFacts) -> HeuristicConfig:
    """c_hist = min(eta, the largest capacity whose memory fits into the budget), at least 1."""
    c_hist = max(1, min(facts.type_activity_pairs, largest_capacity(HISTOGRAM, budget)))
    return config.model_copy(update={"params": {**config.params, "c_hist": c_hist}})


def memory_of(config: HeuristicConfig, capacity: int) -> float:
    """mem(B) of a buffer with the given capacity and heuristic."""
    clock = Clock()
    return Buffer("probe", capacity, make_heuristic(config, capacity, clock), clock).memory


def largest_capacity(config: HeuristicConfig, budget: float) -> int:
    """The largest capacity c >= 1 with mem(B) <= budget, or 1 if there is none.

    Memory grows with the capacity, so a binary search finds it.
    """
    low, high = 1, max(1, floor(budget))
    if memory_of(config, low) > budget:
        return 1
    while low < high:
        middle = (low + high + 1) // 2
        if memory_of(config, middle) <= budget:
            low = middle
        else:
            high = middle - 1
    return low


def heuristic_for(spec: BufferSpec, heuristic: HeuristicConfig, fallback: HeuristicConfig) -> HeuristicConfig:
    """The heuristic if it can serve the buffer, otherwise the fallback."""
    if heuristic_class(heuristic.name).needs_lifecycle_values and not spec.lifecycle_values:
        return fallback
    return heuristic


register_private_share("lifecycle", PrivateShare("histogram", _histogram_need, _histogram_with_budget))


@dataclass(frozen=True, slots=True)
class Allocation:
    """The buffer configurations for one budget.

    Attributes:
        buffers: The capacity and heuristic of every buffer.
        budgets: The budget of every participant: of every buffer, and of every private share as
            `<buffer>/<share>`.
        reference: M_H, the sum of the needs of the buffers, of which the budget is a fraction.
    """

    buffers: dict[str, BufferConfig]
    budgets: dict[str, float]
    reference: float


def budgeted(config: HeuristicConfig, facts: StreamFacts) -> HeuristicConfig:
    """The heuristic with every private share at its need, as in a run that never evicts."""
    share = PRIVATE_SHARES.get(config.name)
    return config if share is None else share.with_budget(config, share.need(facts), facts)


def participant_needs(config: HeuristicConfig, name: str, peak: int, facts: StreamFacts) -> dict[str, float]:
    """The need of a buffer without its private share, and the need of the share as `<name>/<share>`."""
    total = memory_of(budgeted(config, facts), max(1, peak))
    share = PRIVATE_SHARES.get(config.name)
    if share is None:
        return {name: total}
    private = share.need(facts)
    return {name: total - private, f"{name}/{share.name}": private}


def need_of(config: HeuristicConfig, peak: int, facts: StreamFacts) -> float:
    """The memory of a buffer that holds its peak, with the private buffers its heuristic needs then."""
    return memory_of(budgeted(config, facts), max(1, peak))


def water_level(needs: Iterable[float], budget: float) -> float:
    """The highest level with sum(min(need, level)) <= budget; the largest need if all fit.

    The needs are filled from the smallest: while the remaining budget, shared equally by the
    participants not yet full, reaches the next need, that participant is full.
    """
    ordered = sorted(needs)
    remaining = budget
    for index, need in enumerate(ordered):
        share = remaining / (len(ordered) - index)
        if share < need:
            return share
        remaining -= need
    return ordered[-1] if ordered else 0.0


def needs(
    specs: Iterable[BufferSpec],
    heuristic: HeuristicConfig,
    fallback: HeuristicConfig,
    peaks: Mapping[str, int],
    facts: StreamFacts,
) -> dict[str, float]:
    """The need of every participant when H serves the buffers (or the fallback, where H cannot)."""
    result: dict[str, float] = {}
    for spec in specs:
        config = heuristic_for(spec, heuristic, fallback)
        result |= participant_needs(config, spec.name, peaks[spec.name], facts)
    return result


def reference_memory(
    specs: Iterable[BufferSpec],
    heuristic: HeuristicConfig,
    fallback: HeuristicConfig,
    peaks: Mapping[str, int],
    facts: StreamFacts,
) -> float:
    """M_H: the memory that H needs to hold the peak of every buffer."""
    return sum(needs(specs, heuristic, fallback, peaks, facts).values())


def allocate(
    specs: Iterable[BufferSpec],
    heuristic: HeuristicConfig,
    fallback: HeuristicConfig,
    peaks: Mapping[str, int],
    fraction: float,
    facts: StreamFacts,
) -> Allocation:
    """Splits the budget f * M_H over the participants by water-filling and gives each buffer the
    largest capacity that fits into its budget and that of its private share."""
    specs = list(specs)
    need = needs(specs, heuristic, fallback, peaks, facts)
    reference = sum(need.values())
    level = water_level(need.values(), fraction * reference)
    budgets = {name: min(value, level) for name, value in need.items()}
    buffers: dict[str, BufferConfig] = {}
    for spec in specs:
        config = heuristic_for(spec, heuristic, fallback)
        budget = budgets[spec.name]
        share = PRIVATE_SHARES.get(config.name)
        if share is not None:
            share_budget = budgets[f"{spec.name}/{share.name}"]
            config = share.with_budget(config, share_budget, facts)
            budget += share_budget
        buffers[spec.name] = BufferConfig(capacity=largest_capacity(config, budget), heuristic=config)
    return Allocation(buffers, budgets, reference)
