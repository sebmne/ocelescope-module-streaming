"""The processing-time experiment of the paper (Section "Event Processing Times").

One run per log, algorithm and heuristic at the budget f * M_H of the budget sweep (so every
heuristic gets the same capacities), plus the unbounded run as a reference without evictions. The
time of upd is taken for every event with a monotonic nanosecond clock, without monitors, on a stream
that is fully loaded into memory; other stream items are processed but not timed. The algorithms,
heuristics and fallback are those of `experiments/budget_sweep.toml`; a randomized heuristic runs
with its first seed.

The experiment has two phases. First, the unbounded run of every (log, algorithm) yields the peaks
that the budget is split by. Then every configuration is one task; the tasks of the largest
(log, algorithm) are started first, and the configurations of a (log, algorithm) in a random order.
At the end, `paper_figures.py` writes the boxplot of the paper to `paper/paper_figures/throughput.pdf`.

Running all six logs on an Apple M4 with 4 performance and 6 efficiency cores
------------------------------------------------------------------------------
1. Put all six logs into `data/event_logs/` under the file names of `data/event_logs.json`:
   logistics.db, order_management.db, procure_to_pay.db, hinge.db, age_of_empires_10.db and
   angular.db. The script skips a log whose file is missing and prints the logs it runs.
2. Prepare the machine. Plug in the power adapter, turn off Low Power Mode (System Settings >
   Battery), and quit every other app. Leave the machine alone while the experiment runs.
3. Run with one worker per performance core. macOS cannot pin a process to a core, but it schedules
   busy processes of default priority on the performance cores while those are free. With 4 workers,
   every run therefore gets a performance core of its own, and the efficiency cores take the rest of
   the system. `caffeinate -i` keeps the Mac from sleeping:

       caffeinate -i uv run --package ocelescope-streaming-evaluation python \
           evaluation/scripts/throughput.py --workers 4

   Check the number of performance cores with `sysctl -n hw.perflevel0.physicalcpu`. Do not use
   more workers than that: a run on an efficiency core takes far longer and would distort the
   comparison.
4. Send back `evaluation/results/throughput/` (runs.csv, machine.txt and times/) and
   `paper/paper_figures/throughput.pdf`.

Outputs, in `evaluation/results/throughput/`:
    runs.csv      One row per run: memory, number of events, total time, and the statistics of the
                  time per event in µs (mean, quartiles, the whiskers of the boxplot at 1.5 times the
                  interquartile range, 1st and 99th percentile, maximum).
    times/        The time of every event in ns, as `<log>__<algorithm>.npz` with one array per
                  configuration, to recompute other statistics.
    machine.txt   The processor, cores, memory and Python version.
"""

import argparse
import gc
import platform
import random
import subprocess
import time
from concurrent.futures import Future, ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np
import ocelescope_module_streaming.algorithms  # noqa: F401  (registers the algorithms and heuristics)
import pandas as pd
import paper_figures  # evaluation/scripts/paper_figures.py, next to this script
from ocelescope_module_streaming.framework import Run, StreamingAlgorithm, algorithm_class
from ocelescope_module_streaming.stream import Event, StreamItem

from streaming_evaluation.budget import StreamFacts, allocate
from streaming_evaluation.config import AlgorithmSpec, Experiment, load_experiment
from streaming_evaluation.logs import LogEntry, select_logs
from streaming_evaluation.pipeline import compute_baseline, create, stream_of

ROOT = Path(__file__).resolve().parents[2]
SWEEP = ROOT / "evaluation" / "experiments" / "budget_sweep.toml"
OUT = ROOT / "evaluation" / "results" / "throughput"
UNBOUNDED = "Unbounded"


def time_events(algorithm: StreamingAlgorithm[Any], stream: list[StreamItem]) -> np.ndarray:
    """The processing time of every event in ns (other items are processed, not timed)."""
    step = Run(algorithm).step
    clock = time.perf_counter_ns
    times = np.empty(len(stream), dtype=np.int64)
    count = 0
    for item in stream:
        started = clock()
        step(item)
        elapsed = clock() - started
        if isinstance(item.x, Event):
            times[count] = elapsed
            count += 1
    return times[:count]


def statistics(nanoseconds: np.ndarray) -> dict[str, float]:
    """The statistics of the times per event in µs, including those of a Tukey boxplot."""
    times = nanoseconds / 1000
    q1, median, q3 = np.percentile(times, [25, 50, 75])
    low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    return {
        "mean_us": float(times.mean()),
        "q1_us": float(q1),
        "median_us": float(median),
        "q3_us": float(q3),
        "whislo_us": float(times[times >= low].min()),
        "whishi_us": float(times[times <= high].max()),
        "p01_us": float(np.percentile(times, 1)),
        "p99_us": float(np.percentile(times, 99)),
        "max_us": float(times.max()),
        "total_s": float(times.sum() / 1e6),
    }


def baseline(log: LogEntry, algorithm: AlgorithmSpec) -> tuple[dict[str, int], StreamFacts, float]:
    """The peaks of the unbounded run, the facts of the stream, and the duration of the run in s."""
    stream = stream_of(log, algorithm)
    started = time.perf_counter()
    base = compute_baseline(stream, algorithm)
    return base.peaks, base.facts, time.perf_counter() - started


def timed_run(
    log: LogEntry,
    algorithm: AlgorithmSpec,
    experiment: Experiment,
    heuristic: str,
    peaks: dict[str, int],
    facts: StreamFacts,
    fraction: float,
) -> tuple[dict[str, Any], np.ndarray]:
    """The run of one configuration: its row of runs.csv and the time of every event in ns."""
    stream = list(stream_of(log, algorithm))
    if heuristic == UNBOUNDED:
        run = create(algorithm, None)
        memory, used = sum(peaks.values()), None
    else:
        spec = next(h for h in experiment.heuristics if h.title == heuristic)
        _, config = next(iter(spec.configs()))
        specs = algorithm_class(algorithm.key).buffer_specs
        allocation = allocate(specs, config, experiment.fallback, peaks, fraction, facts)
        run = create(algorithm, allocation.buffers)
        memory, used = run.memory, fraction
    gc.collect()
    times = time_events(run, stream)
    row = {
        "log": log.key,
        "algorithm": algorithm.name,
        "heuristic": heuristic,
        "fraction": used,
        "memory": memory,
        "events": len(times),
    }
    return row | statistics(times), times


def machine() -> str:
    def sysctl(name: str) -> str:
        try:
            return subprocess.run(["sysctl", "-n", name], capture_output=True, text=True).stdout.strip()
        except OSError:
            return ""

    cpu = sysctl("machdep.cpu.brand_string") or platform.processor()
    performance, efficiency = sysctl("hw.perflevel0.physicalcpu"), sysctl("hw.perflevel1.physicalcpu")
    cores = f", {performance} performance and {efficiency} efficiency cores" if performance else ""
    memory = sysctl("hw.memsize")
    ram = f", {int(memory) / 2**30:.0f} GB RAM" if memory.isdigit() else ""
    return f"{cpu}{cores}{ram}, Python {platform.python_version()}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--fraction", type=float, default=0.1, help="budget as a fraction of M_H")
    parser.add_argument("--workers", type=int, default=1, help="at most the number of performance cores")
    parser.add_argument("--logs", nargs="*", default=None, help="log keys; all available logs by default")
    parser.add_argument("--algorithms", nargs="*", default=None, help="algorithm labels; all by default")
    parser.add_argument("--seed", type=int, default=0, help="seed of the order of the runs")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()

    experiment = load_experiment(SWEEP)
    logs = [log for log in select_logs(experiment.catalog, args.logs or "all") if log.path.exists()]
    algorithms = [a for a in experiment.algorithms if args.algorithms is None or a.name in args.algorithms]
    pairs = [(log, algorithm) for log in logs for algorithm in algorithms]
    configurations = [UNBOUNDED] + [h.title for h in experiment.heuristics]
    print(f"{machine()}\n{len(pairs)} (log, algorithm) pairs; logs: {', '.join(log.key for log in logs)}")

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "times").mkdir(exist_ok=True)
    (args.out / "machine.txt").write_text(machine() + "\n")
    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        bases = {pool.submit(baseline, log, algorithm): (log.key, algorithm.name) for log, algorithm in pairs}
        baselines = {bases[future]: future.result() for future in as_completed(bases)}
        print(f"peaks of all pairs after {time.perf_counter() - started:.0f} s", flush=True)

        order = random.Random(args.seed)
        runs: dict[Future[Any], tuple[LogEntry, AlgorithmSpec, str]] = {}
        for log, algorithm in sorted(pairs, key=lambda pair: -baselines[(pair[0].key, pair[1].name)][2]):
            peaks, facts, _ = baselines[(log.key, algorithm.name)]
            names = list(configurations)
            order.shuffle(names)
            for name in names:
                future = pool.submit(timed_run, log, algorithm, experiment, name, peaks, facts, args.fraction)
                runs[future] = (log, algorithm, name)
        rows: list[dict[str, Any]] = []
        times: dict[tuple[str, str], dict[str, np.ndarray]] = {}
        for done, future in enumerate(as_completed(runs), 1):
            log, algorithm, name = runs[future]
            row, nanoseconds = future.result()
            rows.append(row)
            pair = times.setdefault((log.key, algorithm.name), {})
            pair[name] = nanoseconds
            if len(pair) == len(configurations):
                np.savez_compressed(args.out / "times" / f"{log.key}__{algorithm.name}.npz", **pair)
            frame = pd.DataFrame(rows).sort_values(["log", "algorithm", "heuristic"])
            frame.to_csv(args.out / "runs.csv", index=False)
            print(
                f"[{done}/{len(runs)}] {log.key} / {algorithm.name} / {name}: mean {row['mean_us']:.1f} µs, "
                f"after {time.perf_counter() - started:.0f} s",
                flush=True,
            )

    paper_figures.throughput(args.out / "runs.csv")


if __name__ == "__main__":
    main()
