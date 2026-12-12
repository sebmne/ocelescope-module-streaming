import pytest

from streaming_evaluation.scores import Score, f1, structural


def test_scores() -> None:
    score = Score.of({1, 2, 3}, {2, 3, 4, 5})
    assert score == Score(correct=2, extra=1, missing=2)
    assert (score.precision, score.recall) == (2 / 3, 1 / 2)


def test_scores_of_empty_sets() -> None:
    nothing, something = frozenset[int](), {1}
    assert (Score.of(nothing, nothing).precision, Score.of(nothing, nothing).recall) == (1, 1)
    assert (Score.of(nothing, something).precision, Score.of(nothing, something).recall) == (1, 0)
    assert (Score.of(something, nothing).precision, Score.of(something, nothing).recall) == (0, 1)


def test_f1_is_the_harmonic_mean() -> None:
    assert f1(1, 1) == 1
    assert f1(0.5, 1) == pytest.approx(2 / 3)
    assert f1(0, 0) == 0


def test_structural_scores_are_means_over_components() -> None:
    measures = structural({"arcs": Score.of({1, 2}, {1, 2, 3, 4}), "ends": Score.of({1, 9}, {1})})
    assert measures["recall.arcs"] == 0.5 and measures["precision.ends"] == 0.5
    assert measures["structural.precision"] == pytest.approx(0.75)
    assert measures["structural.recall"] == pytest.approx(0.75)
    assert measures["structural.f1"] == pytest.approx(0.75)


def test_structural_scores_need_components() -> None:
    with pytest.raises(ValueError):
        structural({})
