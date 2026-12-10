"""Experiment files, the runner, the results and the report, end to end."""

from pathlib import Path

import pandas as pd
import pytest
from pydantic import ValidationError
from support import CATALOG, LOG_PATH
from test_targets import without_footprints

from streaming_evaluation import runner
from streaming_evaluation.cli import main
from streaming_evaluation.config import Experiment, HeuristicSpec, load_experiment
from streaming_evaluation.runner import FailedWorkpieces, InvalidExperiment, run_experiment, validate

needs_log = pytest.mark.skipif(not LOG_PATH.exists(), reason="the container-logistics log is missing")


def write_experiment(folder: Path, body: str) -> Path:
    path = folder / "experiment.toml"
    path.write_text(f'name = "test"\ncatalog = "{CATALOG}"\noutput = "results"\n{body}')
    return path


SMALL = """
logs = ["container-logistics"]
fractions = [0.5, 0.05]

[[algorithms]]
key = "ocpt"

[[algorithms]]
key = "liss_ocdfg"

[[heuristics]]
name = "fifo"

[[heuristics]]
name = "lifecycle"
"""


def test_an_experiment_file_is_read_and_resolved(tmp_path: Path) -> None:
    experiment = load_experiment(write_experiment(tmp_path, SMALL))
    assert experiment.output_folder == tmp_path / "results"
    assert experiment.catalog == CATALOG
    assert experiment.fractions == [0.05, 0.5]


def test_unknown_fields_are_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValidationError):
        load_experiment(write_experiment(tmp_path, SMALL + "\ntypo = 1\n"))


def test_seeds_set_the_seed_parameter() -> None:
    configs = list(HeuristicSpec(name="random", params={"x": 1}, seeds=(4, 5)).configs())
    assert [(seed, config.params) for seed, config in configs] == [(4, {"x": 1, "seed": 4}), (5, {"x": 1, "seed": 5})]
    assert [seed for seed, _ in HeuristicSpec(name="lru").configs()] == [None]


def test_invalid_experiments_fail_before_running(monkeypatch: pytest.MonkeyPatch) -> None:
    from streaming_evaluation.targets import TARGETS

    monkeypatch.delitem(TARGETS, "liss_ocpn")
    experiment = Experiment.model_validate(
        {
            "name": "invalid",
            "algorithms": [{"key": "nope"}, {"key": "liss_ocpn"}, {"key": "df"}, {"key": "ocpt", "params": {"x": 1}}],
            "heuristics": [{"name": "lru", "params": {"x": 1}}, {"name": "magic"}],
            "fallback": {"name": "lifecycle"},
            "fractions": [1],
        }
    )
    with pytest.raises(InvalidExperiment) as error:
        validate(experiment)
    message = str(error.value)
    for problem in (
        "unknown algorithm nope",
        "unknown algorithm df",
        "liss_ocpn",
        "algorithm ocpt",
        "heuristic lru",
        "magic",
        "fallback",
    ):
        assert problem in message


@needs_log
def test_an_experiment_runs_resumes_and_reports(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    experiment = load_experiment(write_experiment(tmp_path, SMALL))
    frame = run_experiment(experiment, workers=1)

    budgeted = frame[frame["run"] == "budgeted"]
    assert set(budgeted["algorithm"]) == {"ocpt", "liss_ocdfg"}
    assert set(budgeted["heuristic"]) == {"fifo", "lifecycle"}
    assert set(budgeted["fraction"]) == {0.05, 0.5}
    f1 = budgeted[budgeted["measure"] == "structural.f1"]
    assert len(f1) == 2 * 2 * 2
    assert f1["value"].between(0, 1).all()
    assert (budgeted["memory_fraction"] <= budgeted["fraction"] + 0.01).all()

    stored = sorted((experiment.output_folder / "runs").iterdir())
    times = [path.stat().st_mtime_ns for path in stored]
    again = run_experiment(experiment, workers=1)
    assert [path.stat().st_mtime_ns for path in stored] == times
    pd.testing.assert_frame_equal(frame, again)

    main(["report", str(experiment.output_folder)])
    report = (experiment.output_folder / "report.md").read_text()
    assert "## ocpt (OCPT)" in report and "## liss_ocdfg (OC-DFG)" in report
    for name in ("ocpt-footprint-control-f1", "ocpt-structural-f1", "liss-ocdfg-structural-f1"):
        assert f"figures/{name}.png" in report
        assert (experiment.output_folder / "figures" / f"{name}.pdf").exists()
        assert f"figures/{name}-by-log.png" in report
        assert (experiment.output_folder / "figures" / f"{name}-by-log.pdf").exists()
    assert "Precision and recall of the unbounded run" in report
    assert "Structural precision / Structural recall of the budgeted runs" in report
    assert "Footprint precision (control flow) / Footprint fitness (control flow)" in report
    by_log = report.index("figures/ocpt-structural-f1-by-log.png")
    assert by_log < report.index("figures/ocpt-structural-f1.png")
    assert "## Memory needed by each heuristic" in report and "M_H lifecycle" in report
    assert "figures/time-per-event.png" in report
    assert (experiment.output_folder / "figures" / "time-per-event.pdf").exists()
    timings = pd.read_parquet(experiment.output_folder / "timings.parquet")
    assert set(timings["heuristic"]) == {"fifo", "lifecycle"} and (timings["events"] > 0).all()
    exported = pd.read_csv(experiment.output_folder / "results.csv")
    assert len(exported) == len(frame) and list(exported.columns) == list(frame.columns)
    assert {"precision.edges", "recall.edges"} <= set(exported["measure"])


@needs_log
def test_a_changed_experiment_reruns_only_changed_workpieces(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    path = write_experiment(tmp_path, SMALL)
    run_experiment(load_experiment(path), workers=1)
    runs = tmp_path / "results" / "runs"
    before = {p.name for p in runs.iterdir()}
    path.write_text(path.read_text().replace("[0.5, 0.05]", "[0.5, 0.1]"))
    run_experiment(load_experiment(path), workers=1)
    after = {p.name for p in runs.iterdir()}
    # Every workpiece has a new key, and the old files are replaced, not kept next to the new ones.
    assert len(after) == len(before) and not before & after


@needs_log
def test_a_failing_workpiece_does_not_stop_the_others(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    original = runner.sweep

    def failing(workpiece, *settings):  # noqa: ANN001, ANN002, ANN202
        if workpiece.algorithm.key == "liss_ocdfg":
            raise RuntimeError("boom")
        return original(workpiece, *settings)

    monkeypatch.setattr(runner, "sweep", failing)
    with pytest.raises(FailedWorkpieces, match="liss_ocdfg"):
        run_experiment(load_experiment(write_experiment(tmp_path, SMALL)), workers=1)
    assert {p.name.split("__")[1] for p in (tmp_path / "results" / "runs").iterdir()} == {"ocpt"}


def test_storing_a_workpiece_keeps_those_whose_name_extends_it(tmp_path: Path) -> None:
    from support import CATALOG

    from streaming_evaluation.config import AlgorithmSpec
    from streaming_evaluation.logs import LogEntry
    from streaming_evaluation.pipeline import Workpiece
    from streaming_evaluation.results import ResultStore

    log = LogEntry(key="log", name="log", path=CATALOG)
    lfu = Workpiece(log, AlgorithmSpec(key="ocpt"), HeuristicSpec(name="lfu", label="LFU"))
    lfu_da = Workpiece(log, AlgorithmSpec(key="ocpt"), HeuristicSpec(name="lfu_da", label="LFU-DA"))
    store = ResultStore(tmp_path)
    frame = pd.DataFrame({"value": [1.0]})
    timings = pd.DataFrame({"bin": [150], "events": [3]})
    kept = store.write(lfu_da, "aaaa", frame, timings)
    store.write(lfu, "bbbb", frame, timings)
    store.write(lfu, "cccc", frame)
    assert kept.exists()
    assert {p.name for p in (tmp_path / "runs").iterdir()} == {
        f"{lfu.name}-cccc.parquet",
        f"{lfu_da.name}-aaaa.parquet",
        f"{lfu_da.name}-aaaa.timings.parquet",
    }


def test_the_experiment_sets_the_workers(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def no_pool(*args, **kwargs):  # noqa: ANN002, ANN003, ANN202
        raise AssertionError("one worker runs in this process")

    monkeypatch.setattr(runner, "ProcessPoolExecutor", no_pool)
    monkeypatch.setattr(runner, "sweep", lambda *args: [])  # noqa: ARG005
    monkeypatch.setattr(runner, "validate", lambda experiment: None)  # noqa: ARG005
    experiment = load_experiment(write_experiment(tmp_path, "workers = 1\n" + SMALL))
    assert experiment.workers == 1
    run_experiment(experiment)
    with pytest.raises(AssertionError, match="one worker"):
        run_experiment(experiment, workers=2, force=True)
    with pytest.raises(ValidationError):
        load_experiment(write_experiment(tmp_path, "workers = 0\n" + SMALL))


@pytest.mark.parametrize("path", sorted((Path(__file__).parent.parent / "experiments").glob("*.toml")))
def test_the_experiments_of_the_paper_are_valid(path: Path) -> None:
    experiment = load_experiment(path)
    assert experiment.logs != "all", "large logs must be chosen explicitly"
    if any(log.startswith("bpic") for log in experiment.logs):
        assert experiment.workers == 1


@needs_log
def test_one_worker_stores_each_workpiece_before_the_next(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    original = runner.sweep
    runs = tmp_path / "results" / "runs"
    stored_before: list[int] = []

    def counting(workpiece, *settings):  # noqa: ANN001, ANN002, ANN202
        stored_before.append(len(list(runs.glob("*[0-9a-f].parquet"))) if runs.exists() else 0)
        return original(workpiece, *settings)

    monkeypatch.setattr(runner, "sweep", counting)
    run_experiment(load_experiment(write_experiment(tmp_path, SMALL)), workers=1)
    assert stored_before == list(range(len(stored_before))) and len(stored_before) > 1
