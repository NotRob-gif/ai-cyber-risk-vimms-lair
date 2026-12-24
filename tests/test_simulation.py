"""The synthetic data has to be reproducible, independent, realistic, and free of leaks."""

import pytest

from riskcase import settings, signals, simulate


@pytest.fixture(scope="module")
def datasets():
    return simulate.make_all(seed=1)


def test_same_seed_gives_identical_data(datasets):
    again = simulate.make_all(seed=1)
    for name in datasets:
        assert datasets[name].equals(again[name])


def test_different_seed_gives_different_data(datasets):
    other = simulate.make_all(seed=2)
    assert not datasets["test"].equals(other["test"])


def test_datasets_do_not_overlap_in_time(datasets):
    assert datasets["train"]["timestamp"].max() < datasets["validation"]["timestamp"].min()
    assert datasets["validation"]["timestamp"].max() < datasets["test"]["timestamp"].min()
    assert datasets["test"]["timestamp"].max() < datasets["drift"]["timestamp"].min()


def test_no_record_appears_in_two_datasets(datasets):
    columns = ["item_id", "size_mb", "previous_size_mb", "downloads_last_hour", "actor"]
    train = set(map(tuple, datasets["train"][columns].to_numpy()))
    test = set(map(tuple, datasets["test"][columns].to_numpy()))
    assert len(train & test) / len(test) < 0.001


def test_test_set_has_two_campaigns_of_every_attack(datasets):
    attacks = datasets["test"].query("is_attack == 1")
    campaigns = attacks.groupby("scenario")["campaign_id"].nunique()
    assert set(campaigns.index) == set(simulate.ATTACKS)
    assert (campaigns == settings.TEST_CAMPAIGNS_PER_SCENARIO).all()


def test_dates_are_obviously_simulated(datasets):
    for records in datasets.values():
        assert (records["timestamp"].dt.year >= 2030).all()


def test_every_host_is_a_reserved_example_name(datasets):
    for records in datasets.values():
        assert records["url_host"].str.endswith(".example").all()


def test_unchanged_contents_mean_unchanged_size(datasets):
    unchanged = datasets["test"].query("hash_changed == 0")
    assert (unchanged["size_mb"] == unchanged["previous_size_mb"]).all()


def test_detectors_never_see_the_answers(datasets):
    records = datasets["test"]
    with_answers = signals.make_signals(records)
    without_answers = signals.make_signals(records.drop(columns=simulate.ANSWER_COLUMNS))
    assert with_answers.equals(without_answers)
    assert not set(simulate.ANSWER_COLUMNS) & set(with_answers.columns)


def test_signals_are_complete_numbers(datasets):
    values = signals.make_signals(datasets["train"])
    assert not values.isna().any().any()
    assert (values.abs() < 1000).all().all()
    assert set(values.columns) == set(signals.SIGNAL_NAMES)
