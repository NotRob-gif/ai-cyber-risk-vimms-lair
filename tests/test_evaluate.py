"""The scoring is checked against numbers worked out by hand and against scikit-learn."""

import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import f1_score, precision_score, recall_score

from riskcase import evaluate


def test_hand_worked_example():
    truth = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
    alerts = [1, 1, 1, 0, 1, 0, 0, 0, 0, 0]
    result = evaluate.score(truth, alerts, days=2)
    assert result["true_positives"] == 3
    assert result["false_positives"] == 1
    assert result["false_negatives"] == 1
    assert result["true_negatives"] == 5
    assert result["precision"] == 0.75
    assert result["recall"] == 0.75
    assert result["f1"] == 0.75
    assert result["false_positive_rate"] == pytest.approx(1 / 6)
    assert result["alerts_per_day"] == 2


def test_matches_scikit_learn():
    rng = np.random.default_rng(0)
    truth, alerts = rng.integers(0, 2, 500), rng.integers(0, 2, 500)
    result = evaluate.score(truth, alerts, days=1)
    assert result["precision"] == pytest.approx(precision_score(truth, alerts))
    assert result["recall"] == pytest.approx(recall_score(truth, alerts))
    assert result["f1"] == pytest.approx(f1_score(truth, alerts))


def test_no_alerts_does_not_crash():
    result = evaluate.score([1, 0], [0, 0], days=1)
    assert result["precision"] == 0 and result["f1"] == 0


def test_wilson_interval_known_value():
    # 0 false alarms in 29 clean texts is 0 to 11.7 percent, the same figure as in sos-steganography.
    low, high = evaluate.wilson_interval(0, 29)
    assert low == 0
    assert high == pytest.approx(0.117, abs=0.001)


def test_precision_falls_when_attacks_are_rare():
    # 90 percent recall and 5 percent false alarms. At 1 attack in 1,000, about 2 percent of alerts are real.
    assert evaluate.precision_at_base_rate(0.9, 0.05, 0.001) == pytest.approx(0.0177, abs=0.0005)


def test_stability_index():
    rng = np.random.default_rng(0)
    past = rng.normal(0, 1, 5000)
    assert evaluate.stability_index(past, rng.normal(0, 1, 5000)) < 0.02
    assert evaluate.stability_index(past, rng.normal(1, 1, 5000)) > 0.25


def test_campaign_timing():
    records = pd.DataFrame({
        "timestamp": pd.to_datetime(["2030-01-01 10:00", "2030-01-01 10:30", "2030-01-02 09:00"]),
        "is_attack": 1, "scenario": ["a", "a", "b"], "campaign_id": ["C1", "C1", "C2"],
    })
    result = evaluate.campaign_results(records, [0, 1, 0]).set_index("campaign_id")
    assert result.loc["C1", "minutes_to_first_alert"] == 30
    assert result.loc["C1", "noticed"] == 1
    assert result.loc["C2", "noticed"] == 0
