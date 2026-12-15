# Ocelescope Streaming

Object-centric process discovery on event streams with bounded buffers and eviction heuristics,
as a module for [Ocelescope](https://www.ocelescope.org), together with the pipeline that evaluates
the streaming algorithms under a memory budget.

The repository is an Ocelescope instance with two workspaces (uv for Python, pnpm for TypeScript):

| Folder | What it is |
| --- | --- |
| `backend-modules/streaming/` | The backend module: the buffer framework, the eviction heuristics and the streaming algorithms ([README](backend-modules/streaming/README.md)). |
| `frontend-modules/streaming/` | The frontend module: configure an algorithm and its buffers, and watch a live replay ([README](frontend-modules/streaming/README.md)). |
| `evaluation/` | The evaluation pipeline: memory-budget sweep and Shapley analysis of the buffers ([README](evaluation/README.md)). |
| `tools/footprint/` | A small Rust tool that computes the footprint scores of OCPTs with rust4pm (evaluation only). |
| `data/` | The event logs (`data/event_logs/`) and their catalog (`data/event_logs.json`). |
| `app/` | The Next.js app of the Ocelescope instance. |

## Prerequisites

- [uv](https://docs.astral.sh/uv/) (Python ≥ 3.11)
- [pnpm](https://pnpm.io/) ≥ 10 and Node ≥ 20 (`.nvmrc` pins 24)
- for the evaluation only: a Rust toolchain with `cargo` ([rustup](https://rustup.rs))
- optionally Docker, to run the app without a local setup

## Running the module

```bash
cp .env.example .env                 # backend config (optional)
cp app/.env.example app/.env.local   # frontend config (optional)

pnpm run sync                        # install backend (uv) and frontend (pnpm), build the modules
pnpm run dev                         # run backend and frontend together
```

Open <http://localhost:3000>; the backend runs on <http://localhost:8000>. The logs of
`data/event_logs.json` are offered as default logs in the app (the backend reads them from
`DATA_DIR`, set to `data` in `.env.example`). Load a log, open the **Streaming** module, pick an algorithm,
adjust its buffers (capacities, heuristics) and start a replay. You can also upload OCEL 2.0 logs of
your own in the app.

### With Docker

```bash
pnpm run docker        # docker compose up --build
pnpm run docker:down   # docker compose down
```

This serves the app on <http://localhost:3000> and the backend on <http://localhost:8000>. The
contents of `data/` are copied into the backend image. Uploaded data lives in Docker volumes; use
`docker compose down -v` to remove it too.

If the build can't download packages (e.g. while a VPN is active, which can break Docker's default
network), build with the host network by creating a `compose.override.yaml`:

```yaml
services:
  backend:
    build:
      network: host
  frontend:
    build:
      network: host
```

## Event logs

All logs are OCEL 2.0 logs in Ocelescope's DuckDB format (`.db`) and live in `data/event_logs/`.
The catalog `data/event_logs.json` lists them; both the app and the evaluation read it. The `file`
of each entry is relative to `base_path` (`event_logs`), which is relative to the catalog.

| Key | File | Included |
| --- | --- | --- |
| `container-logistics` | `logistics.db` | yes ([source](https://doi.org/10.5281/zenodo.18373888)) |
| `order-management` | `order_management.db` | yes |
| `procure-to-pay` | `procure_to_pay.db` | yes |
| `hinge` | `hinge.db` | yes |
| `age-of-empires` | `age_of_empires_10.db` | **no**: 10 matches of the [Age of Empires log](https://doi.org/10.5281/zenodo.13365584) |
| `angular` | `angular.db` | **no**: the [Angular GitHub commits log](https://doi.org/10.5281/zenodo.8430332) |

The last two are not in the repository (see `.gitignore`). To add them, download the OCEL 2.0 files
and convert each to the DuckDB format under the file name of the table:

```bash
uv run python -c "from ocelescope import OCEL; OCEL.read('path/to/angular.jsonocel').to_duckdb('data/event_logs/angular.db')"
```

`OCEL.read` reads `.jsonocel`, `.xmlocel` and `.sqlite` files. Without these two logs, run the
evaluation on the included logs only (see [Running the evaluation](#running-the-evaluation)).

To add a log of your own, put its `.db` file into `data/event_logs/` and add an entry with a `key`,
`name`, `version` and `file` to `data/event_logs.json`.

## Running the evaluation

```bash
pnpm run sync                                                     # once, if not done yet
cargo build --release --manifest-path tools/footprint/Cargo.toml  # once: the footprint tool for OCPTs

pnpm run evaluate                                                 # budget sweep, then Shapley analysis
```

`pnpm run evaluate` runs both experiments of `evaluation/experiments/` (`budget_sweep.toml` and
`shapley.toml`) on every log of the catalog, so all six logs must be in `data/event_logs/`. To use
only some logs, add e.g. `logs = ["container-logistics", "order-management"]` to the experiment
files (keys of the catalog), or remove the missing logs from the catalog.

The results go to `evaluation/results/budget_sweep/` and `evaluation/results/shapley/`, each with a
`report.md`, the figures (PNG and PDF) and the raw results (Parquet and CSV). The results in the
repository are those of a full run on all six logs. Finished workpieces are skipped, so an
interrupted run continues where it stopped; `--force` reruns them.

To run a single experiment or remake a report from stored results:

```bash
uv run --package ocelescope-streaming-evaluation streaming-eval run evaluation/experiments/budget_sweep.toml
uv run --package ocelescope-streaming-evaluation streaming-eval report evaluation/results/budget_sweep
```

See [evaluation/README.md](evaluation/README.md) for what the experiments do, the number of worker
processes (`--workers`), the measures and the output files.

## Checks

| Script | What it does |
| --- | --- |
| `pnpm run check:backend` | ruff, pyright and pytest for the backend module |
| `pnpm run check:evaluation` | ruff, pyright and pytest for the evaluation |
| `pnpm run check:frontend` | type-checks the frontend module and the app |

## Scripts

| Script | What it does |
| --- | --- |
| `pnpm run sync` | Full setup: backend then frontend. |
| `pnpm run dev` | Runs the backend and frontend together. |
| `pnpm run dev:modules` | Watch-rebuild local frontend modules while editing them. |
| `pnpm run build:modules` | Builds local frontend modules (regenerates their API clients). |
| `pnpm run evaluate` | Runs both evaluation experiments. |
| `pnpm run format:backend` / `format:evaluation` | Formats the Python code. |
| `pnpm run docker` / `docker:down` | Builds and runs / stops the app in Docker. |
| `pnpm run add:module` / `add:backend` / `add:frontend` | Adds a new module from the Ocelescope module templates. |

## Dependency versions

Frontend dependencies use `catalog:` versions from
[`@ocelescope/pnpm-plugin-catalog`](https://www.npmjs.com/package/@ocelescope/pnpm-plugin-catalog),
so the app and all modules use the versions of the Ocelescope release they build against. To move
to a new Ocelescope release:

```bash
pnpm add --config @ocelescope/pnpm-plugin-catalog@latest
uv add "ocelescope-backend>=<version>" "ocelescope-module-ocel>=<version>"
```
