# Evaluation of the streaming algorithms

The pipeline behind the evaluation section of the paper (`paper/evaluation.tex`). It compares the
streaming algorithms of `ocelescope-module-streaming` with offline miners under a memory budget.

## What it does

A **workpiece** (S, A, H) is a stream S (a log of the catalog `data/event_logs.json`), a streaming
algorithm A and a heuristic H that serves all buffers of A. For every workpiece:

1. **Unbounded run.** A runs on S without evictions. The peak of every buffer gives
   M_100 = Σ peak_b. Its model is compared with the offline model, which shows what the algorithm
   gets wrong by design.
2. **Budgeted runs.** For every budget fraction f, the budget M = f · M_100 is split over the
   buffers by water-filling: the need of a buffer is the memory it takes to hold its peak (capacity
   plus private buffers of the heuristic), and every buffer gets M_b = min(need_b, λ), with the
   highest level λ at which the budgets add up to at most M. Small buffers thus get their peaks
   first, and the large ones share the rest equally. The capacity of a buffer is the largest whose
   memory fits into M_b; `split = "proportional"` gives M_b = f · peak_b instead. A runs on S,
   and its final model is compared with the offline model.
3. **Report.** One figure per algorithm and measure, with a panel per heuristic and a line per log,
   plotted against the memory the run actually had relative to M_100.

Buffers that H cannot serve (the lifecycle heuristic needs object types and activities) use the
fallback heuristic of the experiment.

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

New logs are added to `data/event_logs.json`; `logs = "all"` picks them up.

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
