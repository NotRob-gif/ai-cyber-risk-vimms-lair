"""Each rule is checked with a record written by hand, so the right answer is obvious."""

import pandas as pd
import pytest

from riskcase import rules, signals

QUIET = {
    "timestamp": pd.Timestamp("2030-04-10 14:00"), "item_type": "game_archive", "file_ext": ".zip",
    "detected_type": "zip", "size_mb": 40.0, "previous_size_mb": 40.0, "hash_changed": 1, "has_ticket": 1,
    "url_changed": 0, "url_host": "files.game-archive.example", "downloads_last_hour": 5,
    "downloads_typical_hour": 5.0, "actor_role": "uploader", "days_since_last_login": 1,
    "failed_logins_24h": 0, "new_location": 0, "changes_last_hour": 3,
}


def check(**changes):
    record = pd.DataFrame([{**QUIET, **changes}])
    return rules.apply_rules(signals.make_signals(record)).iloc[0]


def test_a_quiet_change_raises_nothing():
    result = check()
    assert result["points"] == 0
    assert result["alert"] == 0


@pytest.mark.parametrize("rule_id, changes", [
    ("R1", {"detected_type": "exe"}),
    ("R1", {"item_type": "emulator", "file_ext": ".zip", "detected_type": "exe"}),
    ("R2", {"url_changed": 1, "url_host": "cdn.fileshare.example"}),
])
def test_one_high_rule_is_enough(rule_id, changes):
    result = check(**changes)
    assert result[rule_id] == 1
    assert result["alert"] == 1


@pytest.mark.parametrize("rule_id, changes", [
    ("R3", {"has_ticket": 0}),
    ("R4", {"days_since_last_login": 90}),
    ("R5", {"new_location": 1}),
    ("R5", {"failed_logins_24h": 5}),
    ("R6", {"changes_last_hour": 101}),
    ("R7", {"size_mb": 61.0}),
    ("R7", {"size_mb": 26.0}),
    ("R8", {"downloads_last_hour": 99}),
    ("R9", {"timestamp": pd.Timestamp("2030-04-10 05:59")}),
])
def test_one_medium_rule_is_not_enough(rule_id, changes):
    result = check(**changes)
    assert result[rule_id] == 1
    assert result["points"] == 1
    assert result["alert"] == 0


@pytest.mark.parametrize("rule_id, changes", [
    ("R1", {"item_type": "emulator", "file_ext": ".exe", "detected_type": "exe"}),
    ("R2", {"url_changed": 0, "url_host": "cdn.fileshare.example"}),
    ("R3", {"has_ticket": 0, "hash_changed": 0, "url_changed": 0}),
    ("R4", {"days_since_last_login": 89}),
    ("R5", {"failed_logins_24h": 4}),
    ("R6", {"changes_last_hour": 100}),
    ("R7", {"size_mb": 59.0}),
    ("R7", {"previous_size_mb": 0.0}),
    ("R9", {"timestamp": pd.Timestamp("2030-04-10 06:00")}),
])
def test_rules_stay_quiet_just_under_the_limit(rule_id, changes):
    assert check(**changes)[rule_id] == 0


def test_two_medium_rules_raise_an_alert():
    result = check(has_ticket=0, new_location=1)
    assert result["points"] == 2
    assert result["alert"] == 1
    assert rules.reasons(result) == ["Change has no approved ticket", "Risky login"]


def test_a_rule_can_be_promoted():
    record = pd.DataFrame([{**QUIET, "has_ticket": 0}])
    promoted = rules.apply_rules(signals.make_signals(record), levels={"R3": "high"}).iloc[0]
    assert promoted["alert"] == 1
