"""Checks for the second test. No detector scores in here, only whether the parts work."""

import numpy as np
import pandas as pd
import pytest

from riskcase import follow_up, pages, simulate


def added_by(edit, seed=0):
    rng = np.random.default_rng(seed)
    page = pages.make_page(rng)
    return pages.added_code(page, edit(rng, page))


def test_shares_of_staff_edits_add_up():
    assert sum(pages.STAFF_EDITS.values()) == pytest.approx(1)


def test_every_edit_leaves_a_trace():
    for edit in [*pages.STAFF_EDITS, *pages.TAMPERING]:
        assert added_by(edit)


def test_outside_addresses_can_never_be_real():
    for edit in [*pages.STAFF_EDITS, *pages.TAMPERING]:
        for host in pages.re.findall(r"https://([^/\"]+)", added_by(edit)):
            assert host.endswith(".example")


def test_rules_know_the_five_tricks_they_were_written_for():
    known = {"outside_script", "hidden_script", "link_swap", "redirect", "invisible_link"}
    for trick in pages.TAMPERING:
        assert bool(pages.page_rules(added_by(trick))) == (trick.__name__ in known)


@pytest.mark.parametrize("edit", [e for e in pages.STAFF_EDITS if e is not pages.new_vendor])
def test_rules_stay_quiet_on_normal_edits(edit):
    assert pages.page_rules(added_by(edit)) == []


def test_reader_scores_familiar_code_lower_than_strange_code():
    past = pages.make_changes(np.random.default_rng(1), 400, 0, 1.0)["added_code"]
    reader = pages.PageReader(past)
    familiar, strange = reader.strangeness([added_by(pages.add_comment, 5), added_by(pages.hidden_script, 5)])
    assert familiar < strange


def test_a_change_always_changes_something():
    changes = pages.make_changes(np.random.default_rng(2), 1500, 2, 0.92)
    assert (changes["added_code"] != "").all()


def test_same_file_rule_fires_on_the_third_item():
    records = pd.DataFrame({
        "timestamp": pd.to_datetime(["2030-01-01 10:00", "2030-01-01 11:00", "2030-01-01 12:00", "2030-01-03 12:00"]),
        "item_id": ["A", "B", "C", "D"],
    })
    assert follow_up.same_file_rule(records, np.array(["x", "x", "x", "x"])).tolist() == [0, 0, 1, 0]
    assert follow_up.same_file_rule(records, np.array(["x", "y", "z", "w"])).tolist() == [0, 0, 0, 0]
    assert follow_up.same_file_rule(records.assign(item_id="A"), np.array(["x"] * 4)).tolist() == [0, 0, 0, 0]


def test_adding_contents_does_not_change_the_first_test():
    records = simulate.make_all(1)["test"]
    before = records.copy()
    contents = follow_up.add_contents(records, np.random.default_rng(1))
    assert records.equals(before)
    swapped = records["scenario"] == "archive_swap"
    assert pd.Series(contents[swapped]).nunique() == records.loc[swapped, "campaign_id"].nunique()
