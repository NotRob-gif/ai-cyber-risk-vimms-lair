"""The registers have to agree with each other and with NIST's own lists."""

import re

import pytest

from riskcase import risk, settings

STATUSES = {"Confirmed", "Reported", "Assumption", "Hypothetical", "Unknown", "Simulated"}


@pytest.fixture(scope="module")
def grc():
    register = risk.load_register()
    return {
        "register": register, "actions": risk.load_actions(register), "controls": risk.load_controls(),
        "csf": risk.load_csf(), **risk.load_incident(),
        "nist_controls": set(risk._read("nist", "sp800-53-controls.csv")["control_id"]),
        "nist_csf": set(risk._read("nist", "csf-2.0-subcategories.csv")["subcategory_id"]),
    }


def ids(table, column):
    return {i for text in table[column] for i in risk.split_ids(text)}


# --- Facts and sources ------------------------------------------------------
def test_every_fact_has_a_known_status_and_source(grc):
    known = set(grc["sources"]["source_id"])
    for fact in grc["facts"].itertuples():
        assert fact.status in STATUSES
        assert set(risk.split_ids(fact.source_ids)) <= known
        if fact.status != "Hypothetical":
            assert risk.split_ids(fact.source_ids), f"{fact.fact_id} has no source"


def test_confirmed_facts_rest_on_a_primary_source(grc):
    primary = set(grc["sources"].query("kind == 'Primary'")["source_id"])
    for table in ("facts", "timeline"):
        for row in grc[table].query("status == 'Confirmed'").itertuples():
            assert primary & set(risk.split_ids(row.source_ids))


def test_timeline_is_in_order(grc):
    assert grc["timeline"]["time_utc"].is_monotonic_increasing
    assert ids(grc["timeline"], "source_ids") <= set(grc["sources"]["source_id"])


# --- Risk register ----------------------------------------------------------
def test_ids_are_unique(grc):
    for table, column in [("register", "risk_id"), ("actions", "action_id"), ("controls", "control_id"),
                          ("csf", "subcategory_id"), ("facts", "fact_id"), ("sources", "source_id")]:
        assert grc[table][column].is_unique


def test_every_risk_is_complete(grc):
    for r in grc["register"].itertuples():
        assert r.evidence in STATUSES
        for text in (r.statement, r.weakness, r.why, r.residual_why, r.owner, r.warning_sign):
            assert text.strip()
        assert re.match(r"^If .+, then .+\.$", r.statement), f"{r.risk_id} is not an if/then statement"
        assert risk.split_ids(r.controls) and risk.split_ids(r.csf) and risk.split_ids(r.actions)


def test_controls_never_make_a_risk_worse(grc):
    for r in grc["register"].itertuples():
        assert risk.NUMBER[r.residual_level] <= risk.NUMBER[r.level]
        assert r.residual_score < r.score


def test_controls_do_not_stop_attackers_from_trying(grc):
    adversarial = grc["register"].query("kind == 'Adversarial'")
    assert (adversarial["start"] == adversarial["residual_start"]).all()


def test_the_plan_ends_inside_the_risk_appetite(grc):
    assert set(grc["register"]["residual_level"]) <= {"Very Low", "Low", "Moderate"}


# --- Links between registers ------------------------------------------------
def test_facts_used_by_risks_exist(grc):
    assert ids(grc["register"], "fact_ids") <= set(grc["facts"]["fact_id"])


def test_every_action_reduces_a_risk_and_every_link_is_real(grc):
    actions = set(grc["actions"]["action_id"])
    assert ids(grc["register"], "actions") == actions
    for table in ("controls", "csf", "attack_path"):
        assert ids(grc[table], "actions") <= actions
    assert ids(grc["actions"], "depends_on") <= actions


def test_dependencies_come_first(grc):
    phase = dict(zip(grc["actions"]["action_id"], grc["actions"]["phase"].map(risk.PHASES.index)))
    for a in grc["actions"].itertuples():
        for needed in risk.split_ids(a.depends_on):
            assert phase[needed] <= phase[a.action_id], f"{a.action_id} starts before {needed}"


# --- NIST -------------------------------------------------------------------
def test_every_control_id_exists_in_nist_800_53(grc):
    used = ids(grc["register"], "controls") | set(grc["controls"]["control_id"]) | ids(grc["attack_path"], "controls")
    assert used <= grc["nist_controls"]


def test_every_csf_id_exists_in_csf_2(grc):
    used = ids(grc["register"], "csf") | set(grc["csf"]["subcategory_id"])
    assert used <= grc["nist_csf"]


def test_risk_controls_are_all_assessed(grc):
    assert ids(grc["register"], "controls") <= set(grc["controls"]["control_id"])
    assert ids(grc["attack_path"], "controls") <= set(grc["controls"]["control_id"])
    assert ids(grc["register"], "csf") <= set(grc["csf"]["subcategory_id"])


def test_ai_review_uses_real_framework_ids_and_all_four_functions():
    review, known = risk._read("grc", "ai_rmf.csv"), set(risk._read("nist", "ai-rmf-1.0-ids.csv")["subcategory_id"])
    assert len(known) == 72
    assert set(review["subcategory_id"]) <= known
    assert set(review["subcategory_id"].str.split().str[0]) == {"GOVERN", "MAP", "MEASURE", "MANAGE"}
    assert set(review["status"]) <= {"Done", "Partly", "Gap"}


def test_all_six_csf_functions_are_covered(grc):
    assert set(grc["csf"]["function"]) == {"Govern", "Identify", "Protect", "Detect", "Respond", "Recover"}
    assert (grc["csf"]["target"] > grc["csf"]["current"]).all()


def test_simulated_progress_is_labeled():
    readme = (settings.DATA / "README.md").read_text(encoding="utf-8")
    assert "simulated" in readme.lower()
