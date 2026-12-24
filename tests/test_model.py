import numpy as np
import pytest

from riskcase import model, signals, simulate


@pytest.fixture(scope="module")
def trained():
    rng = np.random.default_rng(3)
    train = signals.make_signals(simulate.make_dataset(rng, "train"))
    validation = signals.make_signals(simulate.make_dataset(rng, "validation"))
    return train, validation, model.train(train, seed=3)


def test_the_cutoff_respects_the_alert_budget(trained):
    _, validation, forest = trained
    scores = model.anomaly_score(forest, validation)
    cutoff = model.pick_threshold(scores, alert_rate=0.05)
    assert (scores > cutoff).mean() == pytest.approx(0.05, abs=0.002)


def test_training_twice_gives_the_same_scores(trained):
    train, validation, forest = trained
    again = model.train(train, seed=3)
    assert np.array_equal(model.anomaly_score(forest, validation), model.anomaly_score(again, validation))


def test_a_strange_record_scores_higher_than_a_typical_one(trained):
    train, _, forest = trained
    typical = train.median().to_frame().T
    strange = typical.assign(unexpected_program=1, unknown_host=1, no_ticket=1, size_change=3.0, changes_per_hour=8.0)
    assert model.anomaly_score(forest, strange)[0] > model.anomaly_score(forest, typical)[0]


def test_the_explanation_names_the_rare_signals(trained):
    train, _, _ = trained
    strange = train.median().copy()
    strange["unexpected_program"], strange["unknown_host"] = 1, 1
    names = [name for name, _share in model.unusual_signals(train, strange)]
    assert set(names[:2]) == {"unexpected_program", "unknown_host"}
