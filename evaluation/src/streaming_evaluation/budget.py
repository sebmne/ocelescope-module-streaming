"""Memory budgets (paper, Definitions "Memory" and "Budgeted Configuration").

The memory of a buffer is its capacity plus the memory of the private buffers of its heuristic. The
need of a buffer is the memory it takes to hold its peak in the run without evictions, with the
private buffers its heuristic H needs then. The reference memory M_H of H is the sum of the needs
of all buffers: the most memory a run with H ever needs. It differs between heuristics (random
replacement has no private buffer, the other cache heuristics double the capacity), so every
heuristic is measured against its own M_H. A budget fraction f splits M = f * M_H over the buffers
by water-filling, M_b = min(need_b, level), with the highest level whose budgets add up to at most
M; the capacity of B_b is the largest one whose memory fits into M_b (at least 1). At f = 1, every
buffer holds its peak and nothing is evicted.

The peaks do not depend on H: a run without evictions never asks its heuristic. So M_H follows from
the peaks of the one unbounded run, and needs no unbounded run per heuristic. The histogram of the
lifecycle heuristic learns from evictions only; its need is all eta pairs, as at an infinite budget.

The memory of a heuristic is never computed by hand: `memory_of` builds the buffer and asks it, so
any registered heuristic is budgeted correctly. Heuristics with a private buffer whose capacity is
a parameter (the histogram of the lifecycle heuristic) get that parameter from a `BudgetRule`.
"""

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from math import floor, inf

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
            event (eta in the paper).
    """

    type_activity_pairs: int

    @classmethod
    def of(cls, stream: Iterable[StreamItem]) -> "StreamFacts":
        pairs = {(o.type, item.x.activity) for item in stream if isinstance(item.x, Event) for o in tobj(item)}
        return cls(type_activity_pairs=len(pairs))


BudgetRule = Callable[[HeuristicConfig, float, StreamFacts], HeuristicConfig]
"""Sets the parameters of a heuristic that depend on the budget of the buffer it serves."""

BUDGET_RULES: dict[str, BudgetRule] = {}
"""Budget rules by heuristic name; heuristics without one keep their parameters."""


def register_budget_rule(heuristic: str) -> Callable[[BudgetRule], BudgetRule]:
    def register(rule: BudgetRule) -> BudgetRule:
        if heuristic in BUDGET_RULES:
            raise ValueError(f"Heuristic {heuristic} already has a budget rule")
        BUDGET_RULES[heuristic] = rule
        return rule

    return register


@register_budget_rule("lifecycle")
def _lifecycle_histogram(config: HeuristicConfig, budget: float, facts: StreamFacts) -> HeuristicConfig:
    """c_hist = max(1, min(eta, floor(M_b / 4))): all pairs if they fit into a quarter of the budget.

    An infinite budget gives c_hist = eta, the histogram of the need.
    """
    c_hist = max(1, floor(min(facts.type_activity_pairs, budget / 4)))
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


@dataclass(frozen=True, slots=True)
class Allocation:
    """The buffer configurations for one budget.

    Attributes:
        buffers: The capacity and heuristic of every buffer.
        budgets: The budget M_b of every buffer.
        reference: M_H, the sum of the needs of the buffers, of which the budget is a fraction.
    """

    buffers: dict[str, BufferConfig]
    budgets: dict[str, float]
    reference: float


def budgeted(config: HeuristicConfig, budget: float, facts: StreamFacts) -> HeuristicConfig:
    """The heuristic with the parameters that its budget rule sets for the budget."""
    rule = BUDGET_RULES.get(config.name)
    return config if rule is None else rule(config, budget, facts)


def need_of(config: HeuristicConfig, peak: int, facts: StreamFacts) -> float:
    """The memory of a buffer that holds its peak, with the private buffers its heuristic needs then."""
    return memory_of(budgeted(config, inf, facts), max(1, peak))


def water_level(needs: Iterable[float], budget: float) -> float:
    """The highest level with sum(min(need, level)) <= budget; the largest need if all fit.

    The needs are filled from the smallest: while the remaining budget, shared equally by the
    buffers not yet full, reaches the next need, that buffer is full.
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
    """The need of every buffer when H serves it (or the fallback, where H cannot)."""
    configs = {spec.name: heuristic_for(spec, heuristic, fallback) for spec in specs}
    return {name: need_of(config, peaks[name], facts) for name, config in configs.items()}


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
    """Splits the budget f * M_H over the buffers by water-filling and gives each the largest
    capacity that fits."""
    specs = list(specs)
    configs = {spec.name: heuristic_for(spec, heuristic, fallback) for spec in specs}
    need = needs(specs, heuristic, fallback, peaks, facts)
    reference = sum(need.values())
    level = water_level(need.values(), fraction * reference)
    budgets = {name: min(value, level) for name, value in need.items()}
    buffers: dict[str, BufferConfig] = {}
    for name, config in configs.items():
        config = budgeted(config, budgets[name], facts)
        buffers[name] = BufferConfig(capacity=largest_capacity(config, budgets[name]), heuristic=config)
    return Allocation(buffers, budgets, reference)
