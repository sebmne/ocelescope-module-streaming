"""Compares A_ocpt with the offline miner on an event log, for several capacities of B_obj.

Usage: python -m ocelescope_module_streaming.evaluation LOG.db --obj 100 300 1000 --heuristic lifecycle
"""

import argparse
from collections.abc import Iterator

from ocelescope import OCEL

from ocelescope_module_streaming.algorithms import OnlineOCPT
from ocelescope_module_streaming.evaluation.comparison import Comparison, compare_online
from ocelescope_module_streaming.framework import HEURISTICS, BufferConfig, HeuristicConfig
from ocelescope_module_streaming.offline_algorithms.df2 import offline_df2
from ocelescope_module_streaming.stream.ocel import ocel_stream


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="python -m ocelescope_module_streaming.evaluation", description=__doc__)
    parser.add_argument("log", help="an event log as a DuckDB file")
    parser.add_argument("--obj", type=int, nargs="+", default=[100, 300, 1000], help="capacities of B_obj")
    parser.add_argument("--div", type=int, default=2000, help="capacity of B_div")
    parser.add_argument("--heuristic", choices=sorted(HEURISTICS), default="lifecycle", help="heuristic of B_obj")
    parser.add_argument("--no-coupling", action="store_true", help="switch coupled removal off")
    parser.add_argument("--min-share", type=float, default=0.0, help="count filter f")
    parser.add_argument("--no-footprints", action="store_true", help="do not call the Rust tool")
    return parser.parse_args()


def algorithm(options: argparse.Namespace, capacity: int) -> OnlineOCPT:
    """A_ocpt with LRU on all buffers but B_obj; only B_obj and B_div are meant to become full."""
    lru = HeuristicConfig(name="lru")
    buffers = {name: BufferConfig(capacity=100_000, heuristic=lru) for name in ("arc", "start", "end", "rel")}
    buffers["div"] = BufferConfig(capacity=options.div, heuristic=lru)
    buffers["obj"] = BufferConfig(capacity=capacity, heuristic=HeuristicConfig(name=options.heuristic))
    return OnlineOCPT(buffers, {"coupled_removal": not options.no_coupling, "min_share": options.min_share})


def report(comparison: Comparison) -> Iterator[str]:
    for name in ("obj", "div"):
        stats = comparison.buffers[name]
        yield f"B_{name}: {stats.evictions} evictions ({stats.premature} premature), peak {stats.peak} entries"
    yield f"B_div: peak {comparison.peak_references} object references"
    for name, score in comparison.scores.items():
        counts = f"{score.correct} correct, {score.extra} extra, {score.missing} missing"
        yield f"{name:<6} precision {score.precision:.3f}  recall {score.recall:.3f}  ({counts})"
    if (scores := comparison.footprint) is not None:
        yield f"control flow  fitness {scores.control_fitness:.3f}  precision {scores.control_precision:.3f}"
        yield f"multiplicity  fitness {scores.multiplicity_fitness:.3f}  precision {scores.multiplicity_precision:.3f}"


def main() -> None:
    options = arguments()
    ocel = OCEL.read_duckdb(options.log, read_only=True)
    with ocel_stream(ocel, OnlineOCPT.stream) as items:
        stream = list(items)
    offline = offline_df2(stream)
    for capacity in options.obj:
        comparison = compare_online(algorithm(options, capacity), stream, offline, not options.no_footprints)
        print(f"\nc_obj = {capacity}")
        for line in report(comparison):
            print(f"  {line}")


if __name__ == "__main__":
    main()
