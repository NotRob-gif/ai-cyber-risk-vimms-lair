"""The saved results have to match what the code produces today."""

import json

import pandas as pd
import pytest

from riskcase import experiment, follow_up, settings


@pytest.fixture(scope="module")
def fresh_run():
    data, _, forest, cutoff, _ = experiment.prepare(settings.MAIN_SEED)
    result = experiment.run_detectors(data["test"], forest, cutoff)
    return data, experiment.headline(data["test"], result["alerts"], settings.PERIODS["test"][1])


def test_saved_metrics_match_a_fresh_run(fresh_run):
    _, fresh = fresh_run
    saved = pd.read_csv(settings.RESULTS / "main_metrics.csv")
    counts = ["true_positives", "false_positives", "false_negatives", "true_negatives"]
    assert fresh[counts].to_numpy().tolist() == saved[counts].to_numpy().tolist()
    for column in ["precision", "recall", "f1"]:
        assert fresh[column].tolist() == pytest.approx(saved[column].tolist(), abs=1e-4)


def test_saved_test_data_matches_a_fresh_run(fresh_run):
    data, _ = fresh_run
    saved = pd.read_csv(settings.DATA / "synthetic" / "test.csv", keep_default_na=False)
    assert len(saved) == len(data["test"])
    assert saved["event_id"].tolist() == data["test"]["event_id"].tolist()
    assert saved["is_attack"].tolist() == data["test"]["is_attack"].tolist()


def test_every_count_adds_up():
    metrics = pd.read_csv(settings.RESULTS / "main_metrics.csv")
    summary = json.loads((settings.RESULTS / "summary.json").read_text(encoding="utf-8"))
    totals = metrics[["true_positives", "false_positives", "false_negatives", "true_negatives"]].sum(axis=1)
    assert (totals == summary["records"]["test"]).all()
    overlap = pd.read_csv(settings.RESULTS / "overlap.csv")
    assert overlap["attack_records"].sum() == summary["attack_records"]["test"]


def test_saved_page_results_match_a_fresh_run():
    test, _, _ = follow_up.page_run(settings.MAIN_SEED)
    fresh = pd.DataFrame(follow_up.grade(test))
    saved = pd.read_csv(settings.RESULTS / "page_metrics.csv")
    counts = ["true_positives", "false_positives", "false_negatives", "true_negatives"]
    assert fresh[counts].to_numpy().tolist() == saved[counts].to_numpy().tolist()
