"""Risk scoring for the risk register, using the tables in NIST SP 800-30 Rev. 1.

A risk is rated in three steps:
    1. How likely is it that this starts, and how likely is it that it then does harm?
       Table G-5 combines the two into one likelihood.
    2. How bad would it be? That is the impact.
    3. Table I-2 combines likelihood and impact into a risk level.

Inherent risk gives no credit to any control. Residual risk is what should be left once
the linked actions are finished and working.
"""

import pandas as pd

from riskcase import settings

LEVELS = ["Very Low", "Low", "Moderate", "High", "Very High"]
NUMBER = {level: i for i, level in enumerate(LEVELS, start=1)}

# Table G-5. Row: likelihood that the event starts. Column: likelihood that it does harm.
OVERALL_LIKELIHOOD = {
    #             Very Low    Low         Moderate    High         Very High      <- does harm
    "Very High": ["Low",      "Moderate", "High",     "Very High", "Very High"],
    "High":      ["Low",      "Moderate", "Moderate", "High",      "Very High"],
    "Moderate":  ["Low",      "Low",      "Moderate", "Moderate",  "High"],
    "Low":       ["Very Low", "Low",      "Low",      "Moderate",  "Moderate"],
    "Very Low":  ["Very Low", "Very Low", "Low",      "Low",       "Low"],
}

# Table I-2. Row: overall likelihood. Column: impact.
RISK_LEVEL = {
    #             Very Low    Low         Moderate    High         Very High      <- impact
    "Very High": ["Very Low", "Low",      "Moderate", "High",      "Very High"],
    "High":      ["Very Low", "Low",      "Moderate", "High",      "Very High"],
    "Moderate":  ["Very Low", "Low",      "Moderate", "Moderate",  "High"],
    "Low":       ["Very Low", "Low",      "Low",      "Low",       "Moderate"],
    "Very Low":  ["Very Low", "Very Low", "Very Low", "Low",       "Low"],
}

# What the business has decided to do at each level (the proposed risk appetite).
APPETITE = {
    "Very High": "Not acceptable. Act now.",
    "High": "Not acceptable. Fix within 30 days.",
    "Moderate": "Acceptable for now with an owner, a plan, and a review every 90 days.",
    "Low": "Acceptable. Review once a year.",
    "Very Low": "Acceptable.",
}
PHASES = ["First 72 hours", "30 days", "90 days", "180 days"]
EFFORTS = ["Small", "Medium", "Large"]
CSF_SCALE = {0: "Not in place", 1: "Partly in place", 2: "Mostly in place", 3: "In place and tested"}


def overall_likelihood(start, harm):
    return OVERALL_LIKELIHOOD[start][LEVELS.index(harm)]


def risk_level(likelihood, impact):
    return RISK_LEVEL[likelihood][LEVELS.index(impact)]


def rate(start, harm, impact):
    """Return likelihood, level, and score for one set of ratings.

    The level is NIST's and is what decisions are based on. The score (1 to 25) only sorts
    risks inside the same level. Multiplying ratings like this is common, but the ratings are
    labels, not measurements, so 20 is not "twice as risky" as 10.
    """
    likelihood = overall_likelihood(start, harm)
    return likelihood, risk_level(likelihood, impact), NUMBER[likelihood] * NUMBER[impact]


def split_ids(text):
    """Turn "A-01;A-02" into ["A-01", "A-02"]."""
    return [part.strip() for part in str(text).split(";") if part.strip() and part != "nan"]


def _read(*path):
    return pd.read_csv(settings.DATA.joinpath(*path), keep_default_na=False)


def load_register():
    """The risk register with every rating worked out from the NIST tables."""
    register = _read("grc", "risk_register.csv")
    inherent = [rate(r.start, r.harm, r.impact) for r in register.itertuples()]
    residual = [rate(r.residual_start, r.residual_harm, r.residual_impact) for r in register.itertuples()]
    register["likelihood"], register["level"], register["score"] = zip(*inherent)
    register["residual_likelihood"], register["residual_level"], register["residual_score"] = zip(*residual)
    order = register["level"].map(NUMBER) * 100 + register["score"]
    return register.loc[order.sort_values(ascending=False, kind="stable").index].reset_index(drop=True)


def load_actions(register):
    """The roadmap, with the risks each action reduces, in the order the work should happen."""
    actions = _read("grc", "remediation.csv")
    linked = {a: [r.risk_id for r in register.itertuples() if a in split_ids(r.actions)] for a in actions["action_id"]}
    level_of = register.set_index("risk_id")["level"]
    actions["risks"] = [";".join(sorted(linked[a])) for a in actions["action_id"]]
    actions["highest_risk"] = [max((level_of[r] for r in linked[a]), key=NUMBER.get) for a in actions["action_id"]]
    # Within each phase: worst risk first, then the smallest effort.
    actions["_phase"] = actions["phase"].map(PHASES.index)
    actions["_risk"] = -actions["highest_risk"].map(NUMBER)
    actions["_effort"] = actions["effort"].map(EFFORTS.index)
    actions = actions.sort_values(["_phase", "_risk", "_effort", "action_id"]).reset_index(drop=True)
    return actions.drop(columns=["_phase", "_risk", "_effort"])


def level_today(register, status):
    """Where each risk stands given the status of its actions.

    A risk only drops to its residual rating when every linked action is done. Half a fix
    gets no credit, because half a cleanup is how the attacker got back in.
    """
    today = register.copy()
    finished = [all(status.get(a) == "Done" for a in split_ids(r.actions)) for r in register.itertuples()]
    today["treated"] = finished
    for column in ["likelihood", "impact", "level", "score"]:
        today[f"{column}_today"] = today[f"residual_{column}"].where(today["treated"], today[column])
    return today


def load_controls():
    """The SP 800-53 assessment with NIST's official control titles."""
    titles = _read("nist", "sp800-53-controls.csv")
    return _read("grc", "control_assessment.csv").merge(titles, on="control_id", how="left")


def load_csf():
    """The CSF 2.0 profile with NIST's official outcome text."""
    outcomes = _read("nist", "csf-2.0-subcategories.csv")
    profile = _read("grc", "csf_profile.csv").merge(outcomes, on="subcategory_id", how="left")
    profile["gap"] = profile["target"] - profile["current"]
    return profile


def load_incident():
    """The public record of the incident: sources, facts, timeline, and attack path."""
    timeline = _read("incident", "timeline.csv")
    timeline["time_utc"] = pd.to_datetime(timeline["time_utc"])
    timeline["time_central"] = timeline["time_utc"] - pd.Timedelta(hours=6)      # Central Standard Time
    return {
        "sources": _read("incident", "sources.csv"),
        "facts": _read("incident", "facts.csv"),
        "timeline": timeline,
        "attack_path": _read("incident", "attack_path.csv"),
    }


def incident_durations(timeline):
    """How long things took, worked out from the public timeline."""
    def when(words):
        return timeline.loc[timeline["event"].str.contains(words, regex=False), "time_utc"].iloc[0]

    rights = when("gains database administrator rights")
    first_bad_file = when("59 game archives are replaced")
    servers_lost = when("loses the download servers")
    second_wave = when("Malware is served again")
    downloads_off = when("Downloads are turned off")
    window_ends = when("End of the risk window")
    owner_statement = when("first full statement")
    return {
        "Database rights to first bad download": first_bad_file - rights,
        "First wave of bad downloads": servers_lost - first_bad_file,
        "First cleanup until bad downloads returned": second_wave - servers_lost,
        "Second wave until downloads were turned off": downloads_off - second_wave,
        "Whole risk window for visitors": window_ends - first_bad_file,
        "First bad download to the owner's full statement": owner_statement - first_bad_file,
    }


def in_words(duration):
    """3 hours 8 minutes, instead of 0 days 03:08:00."""
    minutes = int(duration.total_seconds() // 60)
    hours, minutes = divmod(minutes, 60)
    parts = [f"{hours} hour{'s' * (hours != 1)}"] if hours else []
    if minutes:
        parts.append(f"{minutes} minute{'s' * (minutes != 1)}")
    return " ".join(parts)
