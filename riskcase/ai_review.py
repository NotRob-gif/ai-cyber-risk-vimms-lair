"""Builds the AI oversight review from data/grc/ai_rmf.csv and the experiment results.

    python -m riskcase.report     writes this one too
"""

import json

import pandas as pd

from riskcase import risk, settings
from riskcase.evaluate import percent

FUNCTIONS = {
    "Govern": "Who is responsible, and what are the rules?",
    "Map": "What is it for, and who could it affect?",
    "Measure": "How well does it work, and how do we know?",
    "Manage": "What do we do about the problems?",
}


def load_review():
    review = risk._read("grc", "ai_rmf.csv")
    review.insert(0, "function", review["subcategory_id"].str.split().str[0].str.title())
    return review


def build_ai_review():
    review = load_review()
    repeats = pd.read_csv(settings.RESULTS / "repeated_summary.csv").set_index(["month", "detector"])
    usual, holiday = repeats.loc["Ordinary month"], repeats.loc["Holiday month"]
    summary = json.loads((settings.RESULTS / "summary.json").read_text(encoding="utf-8"))["repeats"]
    pages = pd.read_csv(settings.RESULTS / "page_summary.csv").set_index(["training", "detector"])
    reader = pages.loc[("Approved edits only", "Page reader")]
    poisoned = pages.loc[("10 tampered pages slipped in", "Page reader")]
    flagged = pd.read_csv(settings.RESULTS / "false_alarms_by_activity.csv").set_index(["detector", "scenario"])["false_alarm_rate"]
    drift = pd.read_csv(settings.RESULTS / "drift_by_signal.csv").iloc[0]
    rare = pd.read_csv(settings.RESULTS / "rare_attacks.csv").set_index(["detector", "attack_share"])["precision"]
    counts = review["status"].value_counts()
    model, rules = "Isolation Forest", "Rules"

    b = [
        ("title", "AI oversight review"),
        ("note", "A review of the two models in this project, using the NIST AI Risk Management Framework 1.0. "
                 "All results are from simulated data."),
        ("p", "The two models:"),
        ("list", [
            "**Change model** (Isolation Forest): scores how unusual a change to a file, link, or page looks, using facts such as who made it and when.",
            "**Page reader** (nearest neighbors): reads the code added to a page and compares it with approved edits from the past.",
        ]),
        ("h1", "The short version"),
        ("list", [
            "**Decision: neither model should be a main control.** Rules, tickets, and signed file lists come first.",
            "**The page reader is worth a trial.** It caught tricks nobody had written a rule for.",
            "**The change model is not, for now.** Plain rules did slightly better and are easier to explain.",
            f"Of {len(review)} points reviewed, {counts['Done']} are done, {counts['Partly']} are partly done, and {counts['Gap']} are gaps. "
            "The biggest gap is that nothing has been tested on real data.",
        ]),
        ("h1", "The ground rules"),
        ("table", pd.DataFrame([
            ["Raise an alert", "Block, delete, or change anything"],
            ["Sort alerts so the strangest come first", "Lock an account"],
            ["Show why something looks unusual", "Be the only reason someone is accused"],
        ], columns=["The models may", "The models may never"])),
        ("p", "Automatic shutoff is allowed for one thing only: a high **rule** may turn downloads off. That is easy to undo, and serving "
              "malware is not. A model score may never do it, because a score cannot explain itself."),
        ("h1", "Six questions that matter most"),

        ("h2", "Is it reliable?"),
        ("p", f"Not enough to trust alone. Over {summary['runs']} runs, the change model caught between {percent(usual.loc[model, 'recall_low'])} and "
              f"{percent(usual.loc[model, 'recall_high'])} of attack records, depending on the month. The page reader was steadier, but it "
              "missed one kind of tampering every single time. Always report a range, never one number."),

        ("h2", "Who is in charge?"),
        ("p", "A person decides on every alert. The model only changes the order they look in. Three roles are needed:"),
        ("table", pd.DataFrame([
            ["Model owner", "Decides whether it runs, and answers for it", "Platform owner"],
            ["Reviewer", "Looks at each alert and records the outcome", "Security analyst"],
            ["Checker", "Repeats the tests before any change goes live", "Someone who did not build it"],
        ], columns=["Role", "Job", "Who it would be"])),

        ("h2", "What do false alarms cost?"),
        ("p", f"Most alerts are false. Only {percent(usual.loc[model, 'precision_mean'])} of the change model's alerts were real, in a test where attacks "
              f"were common. If attacks were 1 in 1,000 changes, about {1 / rare[(model, 0.001)]:,.0f} alerts would have to be checked to find one."),
        ("p", f"They also land unfairly. Returning volunteers had {percent(flagged[(model, 'returning_volunteer')])} of their changes flagged by the model, "
              f"against {flagged[(model, 'routine_update')]:.1%} for everyday changes. An alert is a reason to look, not proof of anything."),

        ("h2", "What happens when the site changes?"),
        ("p", f"It gets worse, quietly. In a busy holiday month, the change model's alerts went from {usual.loc[model, 'alerts_per_day_mean']:.0f} to "
              f"{holiday.loc[model, 'alerts_per_day_mean']:.0f} a day, and the rules went from {usual.loc[rules, 'alerts_per_day_mean']:.0f} to "
              f"{holiday.loc[rules, 'alerts_per_day_mean']:.0f}. The standard drift score never reached its warning line: the highest was "
              f"{drift['holiday_month']:.2f}, and the line is 0.10. So the plan below watches the number of alerts too."),

        ("h2", "Is the data any good?"),
        ("p", f"It is clean, small, and made up, which is the biggest limit of this project. The page reader also depends on clean history. When 10 tampered "
              f"pages slipped into what it learned from, it caught {percent(poisoned['recall_mean'])} instead of {percent(reader['recall_mean'])}. "
              "Train only on changes with an approved ticket, and check a sample by hand first."),

        ("h2", "What if people trust it too much?"),
        ("p", "This is the risk that is easiest to miss (R-13 in the risk register). A quiet screen feels safe, but both models missed anything that looked "
              "normal. Three habits help:"),
        ("list", [
            "Show the known blind spots next to the alerts.",
            "Test it with a harmless fake change every month, and see whether anyone notices.",
            "Never remove another control because the model is running.",
        ]),

        ("h1", "Monitoring plan"),
        ("table", pd.DataFrame([
            ["Alerts per day", "Weekly", "50 percent above the usual number", "Look for a change on the site before blaming the model"],
            ["Share of alerts that were real", "Monthly", "Below 1 in 10", "Raise the cutoff or switch it off"],
            ["Drift score for each signal", "Monthly", "0.10 to look into it, 0.25 to act", "Retrain on recent approved changes, then test again"],
            ["Alerts by group of people", "Monthly", "One group flagged three times more than others", "Review the cause and tell reviewers"],
            ["Attacks found some other way", "Every time", "Any", "Find out why the model missed it"],
            ["Harmless fake change", "Monthly", "Not noticed within a day", "Fix the process, not only the model"],
        ], columns=["What to check", "How often", "Warning line", "What to do"])),
        ("p", "The warning lines are my proposals, apart from 0.10 and 0.25, which are common rules of thumb for the drift score."),

        ("h1", "When to switch it off"),
        ("list", [
            "Alerts per day double for a week and nobody can say why.",
            "An attack is found that the model should have caught.",
            "Its training data may include an attack.",
            "Reviewers cannot keep up.",
        ]),
        ("p", "Any administrator can do it without asking. The rules and the ticket check keep running, so the basic protection stays."),
        ("h1", "The full review"),
    ]
    for function, question in FUNCTIONS.items():
        rows = review[review["function"] == function]
        b += [("h2", f"{function}: {question}"),
              ("table", rows[["subcategory_id", "question", "answer", "status", "next_step"]].rename(columns={
                  "subcategory_id": "Framework ID", "question": "Question", "answer": "Answer", "status": "Status", "next_step": "Next step"}))]
    b += [
        ("p", "Questions and answers are in my own words. The IDs point to the matching parts of the framework."),
        ("h1", "Which version of the framework?"),
        ("p", "This review uses version 1.0 from January 2023, which is still the final version. On December 9, 2026, NIST released a draft replacement, "
              "the [Super Intelligence Risk Management Framework 2.0](https://www.nist.gov/itl/si-risk-management-framework), and is taking comments until "
              "February 8, 2027. NIST says it keeps the same four functions and works with version 1.0, so this review should carry over. It needs "
              "another look once the draft is final."),
    ]
    return b
