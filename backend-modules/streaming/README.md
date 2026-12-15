# Streaming

Object-centric process discovery on event streams with bounded buffers and eviction heuristics

An [Ocelescope](https://www.ocelescope.org) backend module. It is a FastAPI app
that `ocelescope-backend` discovers through the `ocelescope_backend.modules`
entry point in `pyproject.toml` and serves under `/modules/streaming/v1`.

A streaming algorithm keeps its state in buffers of bounded capacity; when a buffer is full, the heuristic that
serves it selects the entry to evict. The code is organized as follows:

- `stream/` — stream items, well-formedness, and the replay of an OCEL (`stream/ocel.py`)
- `framework/` — buffers (`ins`, `del`), heuristics over the buffer history with private buffers,
  streaming algorithms (`upd`, `emit`), runs and monitors (evictions, premature evictions, fill)
- `heuristics/` — FIFO, LRU, LFU, LFU-DA, Random, and the lifecycle heuristic
- `algorithms/` — the streaming algorithms:
  - `directly_follows.py` — `A_df`, a fixed-buffer adaptation of the directly-follows tracking of Mühlmeyer
    et al. (BPMW 2026), and its variant `A_df'` (`directly_follows_prime.py`)
  - `liss_ocdfg.py`, `liss_ocpn.py`, `liss_totem.py` — the OC-DFG, OCPN and TOTeM of Liss et al. (SMA4PM 2025)
  - `ocpt.py` — `A_ocpt`, the OCPT discovery of Mühlmeyer et al. (BPMW 2026), adapted to fixed buffers
  - `helpers/` — code that several algorithms share, e.g. the buffer synchronization of Liss et al. and PM4Py's
    inductive miner on directly-follows graphs (for the OCPN and `A_ocpt`); no algorithms
- `models/` — the OC-DFG, OCPN, TOTeM and OCPT resources the algorithms emit, and how each is built from what an
  algorithm derives (e.g. an OCPT from a mined DF² graph and the activity-type relations)
- `api/` — catalog and live replays on background threads
- `module.py` — module class `Streaming` (key `streaming`)

In this repository it is a uv workspace member and runs with `pnpm run dev` from the repository root (see the
[root README](../../README.md)). Elsewhere, install it next to `ocelescope-backend` and run
`ocelescope-backend serve`.

Run the checks with `pnpm run check:backend` from the repository root.

## Evaluation

The offline miners and the comparison with them live in the evaluation pipeline at `evaluation/` in the
repository root (`pnpm run evaluate`); this module contains no offline algorithms.

`A_ocpt` and the offline miner both use the first and last activities of all objects as start and end activities,
as in the implementation of Mühlmeyer et al. (BPMW 2026), so that they can be compared. This differs from the
definition of ICPM 2024, see `evaluation/src/streaming_evaluation/targets/ocpt.py`.

## Updating from the template

This module was generated with [Copier](https://copier.readthedocs.io). To pull
in later changes from the template, commit your work and run in this folder:

```sh
uvx copier update
```
