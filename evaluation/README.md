# Evaluation of the streaming algorithms

The evaluation pipeline of the streaming module. It compares the streaming algorithms of `ocelescope-module-streaming` under a memory budget with their unbounded runs.

## What it does

A **workpiece** (S, A, H) is a stream S (a log of the catalog `data/event_logs.json`), a streaming
algorithm A and a heuristic H that serves all buffers of A. For every workpiece:

1. **Unbounded run.** A runs on S without evictions, which gives the peak of every buffer and the
   reference: its model. Comparing with the unbounded run instead of an offline miner isolates the
   effect of the memory budget; what an algorithm gets wrong by design is not part of the scores.
2. **Memory needed by H.** The need of a buffer is the memory it takes to hold its peak: the
   capacity plus the private buffers of H (FIFO, LRU, LFU and LFU-DA keep one of the same capacity,
   random replacement none, the lifecycle heuristic one plus a histogram of all η pairs). Their sum
   is M_H, the most memory a run with H ever needs. A run without evictions never asks its
   heuristic, so the peaks, and with them M_H, follow from the one unbounded run.
3. **Budgeted runs.** For every budget fraction f, the budget M = f · M_H is split over the buffers
   by water-filling: every buffer gets M_b = min(need_b, λ), with the highest level λ at which the
   budgets add up to at most M. Small buffers thus get their peaks first, and the large ones share
   the rest equally. The histogram of the lifecycle heuristic, whose capacity is a parameter of
   the heuristic, takes part in the water-filling on its own (its need is all η pairs) and gets
   the largest capacity that fits into its budget. The capacity of a buffer is the largest whose
   memory, including all private buffers, fits into the budgets of the buffer and its histogram;
   for every other heuristic, that is its own budget M_b. A runs on
   S, and its final model is compared with that of the unbounded run. At f = 1 nothing is evicted,
   for every heuristic, so every score is 1.
4. **Timed runs.** Every budgeted run is repeated without monitors, and upd is timed for every
   event (object changes are processed, not timed). The times are kept as a histogram per run, in
   bins about 4.7 % wide.
5. **Report.** A table of M_H per algorithm, log and heuristic. Two figures per algorithm and
   measure: one (`…-by-log`) with a panel per log and a line per heuristic, to compare the
   heuristics, and below it one with a panel per heuristic and a line per log, both plotted against
   the memory the run actually had relative to M_H, from the full memory on the left to the
   smallest budget on the right. Tables give the precision and recall (fitness for the footprints)
   of the unbounded run, and of the budgeted runs at f = 0.1, 0.01 and 0.005 per heuristic and log,
   as Liss et al. and Löseke report them. Last, one figure of boxplots of the processing time per
   event: a panel per algorithm, a group per log and a box per heuristic, pooling all budgeted runs
   (whiskers at the 5th and 95th percentiles).

Buffers that H cannot serve (the lifecycle heuristic needs object types and activities) use the
fallback heuristic of the experiment.

An experiment with `kind = "shapley"` (`experiments/shapley.toml`) replaces steps 2 and 3 with a
loss game; its `fractions` are the levels f. The players are the
stream-sized buffers (`BufferSpec.model_sized` is false): A_ocpt has `obj` and `div`, the
algorithms of Liss et al. all their buffers. At every level f, every coalition T of players is
bounded: each of its buffers keeps max(1, ⌊f · peak⌋) entries, relative to its own peak in the
unbounded run, together with the private buffers of its heuristic. All other buffers, the
model-sized ones and the histogram of the lifecycle heuristic (η) included, never evict. There is no
budget M and no water-filling. The loss L_f(T) is the drop of the first headline measure against the
unbounded run, averaged over the seeds of a randomized heuristic. The run "shapley" holds the
Shapley value of each player (`shapley.<buffer>`), which add up to `loss` = L_f(N), and the
interaction of every pair (`interaction.<a>.<b>` = L_f({a, b}) − L_f({a}) − L_f({b})). That takes at
most 7 bounded runs per level. The report shows the mean contributions over all levels (the
mean loss game) as a beeswarm per algorithm (a row per buffer, a dot per heuristic and log), the
mean interactions as a table, and the games of every level as tables.

## Usage

```sh
# once: the footprint tool for OCPTs
cargo build --release --manifest-path tools/footprint/Cargo.toml

# run an experiment (finished workpieces are skipped; --force reruns them)
uv run --package ocelescope-streaming-evaluation streaming-eval run evaluation/experiments/budget_sweep.toml

# remake the report from stored results
uv run --package ocelescope-streaming-evaluation streaming-eval report evaluation/results/budget_sweep
```

The output goes to `evaluation/results/<experiment>/`:

- `runs/` — one Parquet file per workpiece
- `results.parquet` — all runs of the experiment, one row per run and measure
- `report.md` and `figures/` — the report, with every figure as PNG and PDF
- `results.csv` — the same table as `results.parquet`, for analyses and plots of your own (see below)
- `timings.parquet` — the processing times per event: per run (log, algorithm, heuristic, seed,
  fraction), the number of `events` in each histogram `bin` (bin i holds the times t in ns with
  ⌊50 · log10 t⌋ = i)

## Data

The logs come from the catalog `data/event_logs.json` in the repository root (an experiment can
point to another with `catalog`, relative to the experiment file). The DuckDB files live in
`data/event_logs/`; two of the six logs are not in the repository and have to be added first, see
the [root README](../README.md#event-logs). The bundled experiments name no `logs`, so they run on
every log of the catalog. To run on some logs only, add their keys to the experiment:

```toml
logs = ["container-logistics", "order-management", "procure-to-pay", "hinge"]
```

New logs are added to `data/event_logs.json`.

## Parallelism and timings

A process keeps the stream of its workpiece. For logs whose streams do not fit into memory once
per process, an experiment can set `workers`. `--workers` overrides the setting of an experiment;
without either, every core runs a process.

The processing times are only comparable if every process runs on an equally fast core. On a CPU
with performance and efficiency cores (e.g. Apple silicon), set `--workers` to the number of
performance cores (`sysctl -n hw.perflevel0.physicalcpu` on macOS).

## Measures

| Model | Measures |
|---|---|
| OCPT (`ocpt`) | footprint F1 of control flow and multiplicity; structural F1 of the DF² graph (edges, starts, ends) and relations (rel, con, div, def) |
| OC-DFG (`liss_ocdfg`) | structural F1 of arcs, starts, ends |
| OCPN (`liss_ocpn`) | structural F1 of pairs (ot, a, b) joined by places of type ot and silent transitions, and variable arcs (ot, a) |
| TOTeM (`liss_totem`) | structural F1 of types, edges, and edges labelled with temporal relation, log and event cardinality |

The offline miners (`tests/oracles/`) are test oracles: the tests check that the unbounded OC-DFG,
TOTeM and OCPT equal them. The unbounded OCPN differs from the OCPN of van der Aalst and Berti by
design (see `tests/oracles/ocpn.py`).

Structural precision and recall are the means over the components (Löseke 2025), and F1 is their
harmonic mean. Each run also records the evictions and premature evictions of every buffer.

`results.csv` has one row per run and measure. The measures are:

| Measure | Meaning |
|---|---|
| `structural.precision`, `structural.recall`, `structural.f1` | means over the components, and their F1 |
| `precision.<component>`, `recall.<component>` | per component, e.g. `precision.edges` |
| `footprint.<kind>.fitness`, `.precision`, `.f1` | OCPT only, `<kind>` is `control` or `multiplicity` |
| `peak.<buffer>` | unbounded run only: the peak size of the buffer |
| `evictions.<buffer>`, `premature.<buffer>` | evictions, and evictions whose key was inserted again later |
| `time.event.mean_us` | budgeted runs: the mean processing time per event, in µs (the distribution is in `timings.parquet`) |

A row's `reference_memory` is M_H for a budgeted run and Σ peak_b for the unbounded run, which has
no heuristic. A row's `run` is `unbounded` or `budgeted`; randomized heuristics have one row per `seed`. For
example, with polars:

```python
import polars as pl

runs = pl.read_csv("evaluation/results/budget_sweep/results.csv")
recall = runs.filter(pl.col("run") == "budgeted", pl.col("measure") == "structural.recall")
```

## Extending

- **A new log:** add it to `data/event_logs.json`.
- **A new heuristic:** register it in the framework (`register_heuristic`). Its memory is read from
  its buffers, so the budget needs nothing else. If one of its private buffers has a capacity of
  its own, declare it as a `budget.PrivateShare` with `budget.register_private_share`.
- **A new algorithm:** register it in the framework (`register_algorithm`) and register a `Target`
  for its key in `streaming_evaluation/targets/`: what to observe after a run and the comparison.
  An offline miner in `tests/oracles/` checks its unbounded run. Algorithms with the same kind of model can share a target.

## Layout

```
src/streaming_evaluation/
  config.py     experiments as TOML files
  logs.py       log catalog and replayed streams
  budget.py     memory, M_100 and the allocation of a budget
  targets/      per algorithm: observation and comparison
  footprint.py  footprint scores of OCPTs (rust4pm, through tools/footprint)
  scores.py     structural precision, recall and F1
  pipeline.py   the sweep of one workpiece
  runner.py     all workpieces of an experiment, in parallel and resumable
  results.py    the results table
  report/       figures and report.md
  cli.py        streaming-eval run | report
```

Checks: `pnpm run check:evaluation` from the repository root.
