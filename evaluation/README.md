# Evaluation of the streaming algorithms

The pipeline behind the evaluation section of the paper (`paper/evaluation.tex`). It compares the
streaming algorithms of `ocelescope-module-streaming` with offline miners under a memory budget.

## What it does

A **workpiece** (S, A, H) is a stream S (a log of the catalog `data/event_logs.json`), a streaming
algorithm A and a heuristic H that serves all buffers of A. For every workpiece:

1. **Unbounded run.** A runs on S without evictions, which gives the peak of every buffer. Its
   model is compared with the offline model, which shows what the algorithm gets wrong by design.
2. **Memory needed by H.** The need of a buffer is the memory it takes to hold its peak: the
   capacity plus the private buffers of H (FIFO, LRU, LFU and LFU-DA keep one of the same capacity,
   random replacement none, the lifecycle heuristic one plus a histogram of all η pairs). Their sum
   is M_H, the most memory a run with H ever needs. A run without evictions never asks its
   heuristic, so the peaks, and with them M_H, follow from the one unbounded run.
3. **Budgeted runs.** For every budget fraction f, the budget M = f · M_H is split over the buffers
   by water-filling: every buffer gets M_b = min(need_b, λ), with the highest level λ at which the
   budgets add up to at most M. Small buffers thus get their peaks first, and the large ones share
   the rest equally. The capacity of a buffer is the largest whose memory fits into M_b. A runs on
   S, and its final model is compared with the offline model. At f = 1 nothing is evicted, for
   every heuristic.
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

An experiment with `kind = "shapley"` (`experiments/shapley.toml`) replaces step 2 with the loss
game of the paper (Definition "Loss Game"); its `fractions` are the levels f. The players are the
stream-sized buffers (`BufferSpec.model_sized` is false): A_ocpt has `obj` and `div`, the
algorithms of Liss et al. all their buffers. At every level f, every coalition T of players is
bounded: each of its buffers keeps max(1, ⌊f · peak⌋) entries, relative to its own peak in the
unbounded run, together with the private buffers of its heuristic. All other buffers, the
model-sized ones and the histogram of the lifecycle heuristic (η) included, never evict. There is no
budget M and no water-filling. The loss L_f(T) is the drop of the first headline measure against the
unbounded run, averaged over the seeds of a randomized heuristic. The run "shapley" holds the
Shapley value of each player (`shapley.<buffer>`), which add up to `loss` = L_f(N), and the
interaction of every pair (`interaction.<a>.<b>` = L_f({a, b}) − L_f({a}) − L_f({b})). That takes at
most 7 bounded runs per level. The report shows the mean contributions over all levels (Definition
"Mean Loss Game") as a beeswarm per algorithm (a row per buffer, a dot per heuristic and log), the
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

New logs are added to `data/event_logs.json` and named in the `logs` of an experiment. The
experiments of the paper list their logs, so that a new log never joins them unnoticed.

The BPI Challenge 2017 and 2019 logs run in an experiment of their own,
`experiments/budget_sweep_bpic.toml`. A process keeps the stream of its workpiece, which takes up to
10 GB for these logs, so the experiment sets `workers = 1`. `--workers` overrides the setting of an
experiment; without either, every core runs a process.

The processing times are only comparable if every process runs on an equally fast core. On a CPU
with performance and efficiency cores (e.g. Apple silicon), set `--workers` to the number of
performance cores (`sysctl -n hw.perflevel0.physicalcpu` on macOS).

## Measures

| Model | Offline miner | Measures |
|---|---|---|
| OCPT (`ocpt`) | DF² miner | footprint F1 of control flow and multiplicity; structural F1 of the DF² graph (edges, starts, ends) and relations (rel, con, div, def) |
| OC-DFG (`liss_ocdfg`) | model definition of Liss et al. on all events | structural F1 of arcs, starts, ends |
| OCPN (`liss_ocpn`) | Ocelescope's OCPN miner (van der Aalst and Berti) with the settings of Liss et al. | structural F1 of pairs (ot, a, b) joined by places of type ot and silent transitions, and variable arcs (ot, a) |
| TOTeM (`liss_totem`) | definitions of Liss et al. on the whole stream | structural F1 of types, edges, and edges labelled with temporal relation, log and event cardinality |

The unbounded OCPN differs from the offline one by design (see `targets/ocpn.py`), so its baseline
is below 1; the report's unbounded table shows by how much.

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
  its own, add a rule with `budget.register_budget_rule`.
- **A new algorithm:** register it in the framework (`register_algorithm`) and register a `Target`
  for its key in `streaming_evaluation/targets/`: what to observe after a run, the offline miner,
  and the comparison. Algorithms with the same kind of model can share a target.

## Layout

```
src/streaming_evaluation/
  config.py     experiments as TOML files
  logs.py       log catalog and replayed streams
  budget.py     memory, M_100 and the allocation of a budget
  targets/      per algorithm: observation, offline miner, comparison
  footprint.py  footprint scores of OCPTs (rust4pm, through tools/footprint)
  scores.py     structural precision, recall and F1
  pipeline.py   the sweep of one workpiece
  runner.py     all workpieces of an experiment, in parallel and resumable
  results.py    the results table
  report/       figures and report.md
  cli.py        streaming-eval run | report
```

Checks: `pnpm run check:evaluation` from the repository root.
