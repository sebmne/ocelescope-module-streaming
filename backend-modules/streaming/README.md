# Streaming

Object-centric process discovery on event streams with bounded buffers and eviction heuristics

An [Ocelescope](https://www.ocelescope.org) backend module. It is a FastAPI app
that `ocelescope-backend` discovers through the `ocelescope_backend.modules`
entry point in `pyproject.toml` and serves under `/modules/streaming/v1`.

The code follows the buffer-based framework of the paper (`paper/framework.tex`):

- `stream/` — stream items, well-formedness, and the replay of an OCEL (`stream/ocel.py`)
- `framework/` — buffers (`ins`, `del`), heuristics over the buffer history with private buffers,
  streaming algorithms (`upd`, `emit`), runs and monitors (evictions, premature evictions, fill)
- `heuristics/` — FIFO, LRU, LFU, LFU-DA, Random, and the lifecycle heuristic
- `algorithms/` — the streaming algorithms:
  - `directly_follows.py` — `A_df`, **our fixed-buffer adaptation** of the directly-follows tracking of Mühlmeyer
    et al. (BPMW 2026), and its variant `A_df'` (`directly_follows_prime.py`)
  - `liss_ocdfg.py`, `liss_ocpn.py`, `liss_totem.py` — the OC-DFG, OCPN and TOTeM of Liss et al. (SMA4PM 2025)
  - `ocpt.py` — `A_ocpt`, the OCPT discovery of Mühlmeyer et al. (BPMW 2026), adapted to fixed buffers
  - `helpers/` — code that several algorithms share, e.g. the buffer synchronization of Liss et al.; no algorithms
- `inductive_miner.py` — PM4Py's inductive miner on directly-follows graphs, for the OCPN and the DF² miner
- `offline_algorithms/` — the offline algorithms, as references for the streaming ones
  - `df2/` — the DF² miner, the reference for `A_ocpt`: DF² graphs and activity-type relations, how the miner
    finds them in a log, and the step from them to an OCPT, which `A_ocpt` shares, with an exchangeable
    inductive miner (by default PM4Py's)
- `models/` — the OC-DFG, OCPN, TOTeM and OCPT resources the algorithms emit
- `evaluation/` — the comparison of `A_ocpt` with the offline miner
- `api/` — catalog, presets and live replays on background threads
- `module.py` — module class `Streaming` (key `streaming`)

Install it next to `ocelescope-backend` (e.g. as a uv workspace member of an
Ocelescope module project) and run `ocelescope-backend serve`.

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

`A_ocpt` and the offline miner both use the first and last activities of all objects as start and end activities,
as in the implementation of Mühlmeyer et al. (BPMW 2026), so that they can be compared. This differs from the
definition of ICPM 2024, see `offline_algorithms/df2/miner.py`.

## Updating from the template

This module was generated with [Copier](https://copier.readthedocs.io). To pull
in later changes from the template, commit your work and run in this folder:

```sh
uvx copier update
```
