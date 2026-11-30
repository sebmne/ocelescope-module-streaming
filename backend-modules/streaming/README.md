# Streaming

Object-centric process discovery on event streams with bounded buffers and eviction heuristics

An [Ocelescope](https://www.ocelescope.org) backend module. It is a FastAPI app
that `ocelescope-backend` discovers through the `ocelescope_backend.modules`
entry point in `pyproject.toml` and serves under `/modules/streaming/v1`.

The code follows the buffer-based framework of the paper (`paper/framework.tex`):

- `stream/` — stream items, well-formedness, and the replay of an OCEL (`stream/ocel.py`)
- `framework/` — buffers (`ins` only), heuristics over the buffer history with private buffers,
  streaming algorithms (`upd`, `emit`), runs and monitors (evictions, premature evictions, fill)
- `heuristics/` — FIFO, LRU, LFU, LFU-DA, Random, and the lifecycle heuristic
- `algorithms/` — the OC-DFG and TOTeM of Liss et al. (2025), the paper's `A_df`, its variant `A_df'` and
  the OCPT algorithm `A_ocpt`
- `models/` — the OC-DFG, TOTeM and OCPT resources the algorithms emit, DF² graphs and activity-type relations
- `mining/` — from a DF² graph to an OCPT, with an exchangeable inductive miner (by default PM4Py's)
- `offline/` — the offline DF² miner, the reference for `A_ocpt`
- `evaluation/` — the comparison of `A_ocpt` with the offline miner
- `api/` — catalog, presets and live replays on background threads
- `module.py` — module class `Streaming` (key `streaming`)

Run the checks with `pnpm run check:backend` from the repository root.

## Comparing A_ocpt with the offline miner

The comparison reports precision and recall of the DF² graph and of the activity-type relations, and the
footprint scores of the trees (van Detten et al., BPM 2026). The footprints are computed by
[rust4pm](https://github.com/BPM-Research-Group/rust4pm_BPM) through a small tool that has to be built once:

```sh
cargo build --release --manifest-path tools/footprint/Cargo.toml
uv run python -m ocelescope_module_streaming.evaluation data/event_logs/container_logistics.db --obj 100 300 1000
```

Without the tool, the tests of the footprints are skipped, and `--no-footprints` leaves them out.

Install it next to `ocelescope-backend` (e.g. as a uv workspace member of an
Ocelescope module project) and run `ocelescope-backend serve`.

## Updating from the template

This module was generated with [Copier](https://copier.readthedocs.io). To pull
in later changes from the template, commit your work and run in this folder:

```sh
uvx copier update
```
