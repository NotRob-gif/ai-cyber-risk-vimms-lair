"""The risk math has to match NIST SP 800-30 Rev. 1 exactly."""

import pytest

from riskcase import risk

SHORT = {"VL": "Very Low", "L": "Low", "M": "Moderate", "H": "High", "VH": "Very High"}

# Typed separately from riskcase/risk.py, straight from the publication, so a typo in one shows up.
TABLE_G5 = {"VH": "L M H VH VH", "H": "L M M H VH", "M": "L L M M H", "L": "VL L L M M", "VL": "VL VL L L L"}
TABLE_I2 = {"VH": "VL L M H VH", "H": "VL L M H VH", "M": "VL L M M H", "L": "VL L L L M", "VL": "VL VL VL L L"}


@pytest.mark.parametrize("table, function", [(TABLE_G5, risk.overall_likelihood), (TABLE_I2, risk.risk_level)])
def test_all_25_cells_match_nist(table, function):
    for row, cells in table.items():
        for column, expected in zip(SHORT, cells.split()):
            assert function(SHORT[row], SHORT[column]) == SHORT[expected]


def test_a_worked_example():
    # Starts: Very High. Does harm: Low. Table G-5 gives Moderate. With High impact, Table I-2 gives Moderate.
    assert risk.rate("Very High", "Low", "High") == ("Moderate", "Moderate", 12)


def test_impact_counts_for_more_than_likelihood():
    # Same score, different level. This is why the level decides and the score only sorts.
    unlikely_but_severe = ("Low", risk.risk_level("Low", "Very High"))
    certain_but_minor = ("Very High", risk.risk_level("Very High", "Low"))
    assert unlikely_but_severe[1] == "Moderate"
    assert certain_but_minor[1] == "Low"


def test_no_credit_for_half_a_fix():
    register = risk.load_register()
    first = register.iloc[0]
    actions = risk.split_ids(first["actions"])
    almost = {a: "Done" for a in actions[:-1]}
    assert risk.level_today(register, almost).iloc[0]["level_today"] == first["level"]
    everything = {a: "Done" for a in actions}
    assert risk.level_today(register, everything).iloc[0]["level_today"] == first["residual_level"]


def test_durations_from_the_public_timeline():
    durations = {k: risk.in_words(v) for k, v in risk.incident_durations(risk.load_incident()["timeline"]).items()}
    assert durations["Database rights to first bad download"] == "56 minutes"
    assert durations["First wave of bad downloads"] == "2 hours 26 minutes"
    assert durations["First cleanup until bad downloads returned"] == "4 hours 26 minutes"
    assert durations["Second wave until downloads were turned off"] == "3 hours 8 minutes"
    assert durations["Whole risk window for visitors"] == "25 hours 15 minutes"
