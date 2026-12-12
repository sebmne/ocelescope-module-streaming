"""The loss game and the Shapley values of the buffers."""

import random
from math import floor
from pathlib import Path

import pytest
from ocelescope_module_streaming.framework import HeuristicConfig, algorithm_class
from support import LOG_PATH, random_stream, running_example
from test_experiment import write_experiment
from test_targets import without_footprints

from streaming_evaluation.budget import StreamFacts
from streaming_evaluation.cli import main
from streaming_evaluation.config import AlgorithmSpec, HeuristicSpec, load_experiment
from streaming_evaluation.pipeline import compute_baseline, create, evaluate
from streaming_evaluation.runner import run_experiment
from streaming_evaluation.shapley import (
    NEVER_EVICTS,
    coalition_buffers,
    coalitions,
    interactions,
    loss_game,
    players_of,
    shapley_values,
)
from streaming_evaluation.targets import target_for

LRU = HeuristicConfig(name="lru")


def test_coalitions_are_all_subsets() -> None:
    assert coalitions(["a", "b"]) == [frozenset(), {"a"}, {"b"}, {"a", "b"}]
    assert len(coalitions(list(range(6)))) == 64


def test_an_additive_game_gives_every_player_its_own_value() -> None:
    own = {"a": 0.1, "b": 0.3, "c": -0.05}
    game = {coalition: sum(own[p] for p in coalition) for coalition in coalitions(list(own))}
    assert shapley_values(list(own), game) == pytest.approx(own)


def test_players_that_only_harm_together_share_the_loss() -> None:
    game = {coalition: 0.4 if {"obj", "start"} <= coalition else 0.0 for coalition in coalitions(["obj", "start", "x"])}
    assert shapley_values(["obj", "start", "x"], game) == pytest.approx({"obj": 0.2, "start": 0.2, "x": 0.0})


@pytest.mark.parametrize("seed", range(3))
def test_the_values_add_up_to_the_value_of_all_players(seed: int) -> None:
    generator = random.Random(seed)
    players = list("abcde")
    game = {coalition: generator.uniform(-1, 1) for coalition in coalitions(players)}
    game[frozenset()] = 0.0
    assert sum(shapley_values(players, game).values()) == pytest.approx(game[frozenset(players)])


def test_interactions_are_the_surplus_of_the_pairs() -> None:
    game = {frozenset(): 0.0, frozenset("a"): 0.1, frozenset("b"): 0.2, frozenset("ab"): 0.25}
    assert interactions(["a", "b"], game) == pytest.approx({("a", "b"): -0.05})
    # For two players, phi_a = L({a}) + I(a, b) / 2.
    assert shapley_values(["a", "b"], game)["a"] == pytest.approx(0.1 - 0.05 / 2)


def test_the_players_are_the_stream_sized_buffers() -> None:
    assert players_of(algorithm_class("ocpt").buffer_specs) == ["obj", "div"]
    assert players_of(algorithm_class("liss_ocpn").buffer_specs) == ["objects", "arcs", "event_activity"]


def test_a_coalition_lowers_its_buffers_relative_to_their_own_peaks() -> None:
    specs = algorithm_class("ocpt").buffer_specs
    peaks = {spec.name: 100 for spec in specs} | {"div": 7}
    facts = StreamFacts(type_activity_pairs=13)
    lifecycle = HeuristicConfig(name="lifecycle")
    buffers = coalition_buffers(specs, lifecycle, LRU, peaks, 0.1, facts, frozenset({"obj", "div"}))
    assert buffers["obj"].capacity == 10 and buffers["div"].capacity == 1
    assert all(buffers[name].capacity == NEVER_EVICTS for name in ("arc", "start", "end", "rel"))
    # The histogram of the lifecycle heuristic is model-sized: it gets eta at every level.
    assert buffers["obj"].heuristic.params["c_hist"] == 13
    assert buffers["div"].heuristic == LRU


@pytest.mark.parametrize("key", ["liss_ocdfg", "ocpt"])
@pytest.mark.parametrize("level", [0.05, 0.2])
def test_the_contributions_split_the_loss_of_bounding_all_players(
    key: str, level: float, monkeypatch: pytest.MonkeyPatch
) -> None:
    without_footprints(monkeypatch)
    stream = random_stream(1, length=120, objects=30)
    spec, heuristic = AlgorithmSpec(key=key), HeuristicSpec(name="fifo")
    base = compute_baseline(stream, spec)
    players = players_of(algorithm_class(key).buffer_specs)
    results = loss_game(stream, spec, heuristic, base, level, LRU)
    assert len(results) == 2 ** len(players)  # the non-empty coalitions and the game
    game = results[-1].measures
    contributions = [v for m, v in game.items() if m.startswith("shapley.")]
    assert len(contributions) == len(players)
    assert sum(contributions) == pytest.approx(game["loss"])
    assert {m for m in game if m.startswith("interaction.")} == {f"interaction.{players[0]}.{players[1]}"}

    quality = target_for(key).headline[0]
    for run in results[:-1]:
        assert run.coalition is not None
        assert run.capacities == {name: max(1, floor(level * base.peaks[name])) for name in run.coalition}
        # Only the buffers of the coalition evict.
        assert all(run.measures[f"evictions.{name}"] == 0 for name in base.peaks if name not in run.coalition)
    # A^f_empty is the unbounded run.
    fifo = HeuristicConfig(name="fifo")
    specs = algorithm_class(key).buffer_specs
    buffers = coalition_buffers(specs, fifo, LRU, base.peaks, level, base.facts, frozenset())
    empty = create(spec, buffers)
    measures, _ = evaluate(empty, stream, target_for(key), base.reference)
    assert measures[quality] == base.unbounded.measures[quality]


def test_without_evictions_nothing_is_lost(monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    stream = running_example()
    spec = AlgorithmSpec(key="liss_ocdfg")
    base = compute_baseline(stream, spec)
    game = loss_game(stream, spec, HeuristicSpec(name="random", seeds=(0, 1)), base, 1.0, LRU)[-1].measures
    assert game["loss"] == 0
    assert all(v == 0 for m, v in game.items() if m.startswith(("shapley.", "interaction.")))


SHAPLEY = """
kind = "shapley"
logs = ["container-logistics"]
fractions = [0.05]

[[algorithms]]
key = "liss_ocdfg"

[[heuristics]]
name = "lru"
"""


@pytest.mark.skipif(not LOG_PATH.exists(), reason="the logistics log is missing")
def test_a_shapley_experiment_runs_and_reports(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    without_footprints(monkeypatch)
    experiment = load_experiment(write_experiment(tmp_path, SHAPLEY))
    frame = run_experiment(experiment, workers=1)
    assert set(frame["run"]) == {"unbounded", "coalition", "shapley"}
    assert set(frame["coalition"].dropna()) == {"objects", "arcs", "arcs+objects"}
    main(["report", str(experiment.output_folder)])
    report = (experiment.output_folder / "report.md").read_text()
    assert "### f = 0.05" in report and "I(objects × arcs)" in report and "Mean interaction" in report
    assert "Loss per entry" not in report
    assert "figures/liss-ocdfg-shapley.png" in report
    assert (experiment.output_folder / "figures" / "liss-ocdfg-shapley.pdf").exists()


def test_swarm_offsets_keep_close_dots_apart() -> None:
    from streaming_evaluation.report.plots import swarm_offsets

    assert swarm_offsets([0.0, 0.5, 1.0], width=0.1, step=1.0) == [0.0, 0.0, 0.0]
    assert swarm_offsets([0.0, 0.01, 0.02], width=0.1, step=1.0) == [0.0, 1.0, -1.0]


def test_mean_contributions_average_over_the_fractions_of_complete_games() -> None:
    import pandas as pd

    from streaming_evaluation.report import mean_contributions

    games = pd.DataFrame(
        {
            "heuristic": ["LRU"] * 4 + ["FIFO"],
            "log": ["a"] * 5,
            "fraction": [0.01, 0.1, 0.01, 0.1, 0.01],
            "measure": ["shapley.x", "shapley.x", "shapley.y", "shapley.y", "shapley.x"],
            "value": [0.3, 0.1, -0.1, 0.0, 0.5],
        }
    )
    means = mean_contributions(games)
    assert set(zip(means["heuristic"], means["measure"], means["value"].round(6), strict=True)) == {
        ("LRU", "shapley.x", 0.2),
        ("LRU", "shapley.y", -0.05),
    }
