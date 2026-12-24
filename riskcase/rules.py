"""The rule-based detector: a short list of checks a person could do by hand.

Each rule is worth 2 points (high) or 1 point (medium). A record raises an alert at
2 points, so one high rule is enough on its own, or any two medium rules together.
"""

import numpy as np
import pandas as pd

from riskcase import settings

# id, name, level, test on the signals, why it matters
RULES = [
    ("R1", "Program where none belongs", "high",
     lambda s: s["unexpected_program"] == 1,
     "A game file or page should never turn into something Windows can run."),
    ("R2", "Link points to an unapproved host", "high",
     lambda s: s["unknown_host"] == 1,
     "Customers should only be sent to servers on the approved list."),
    ("R3", "Change has no approved ticket", "medium",
     lambda s: s["no_ticket"] == 1,
     "If nobody asked for the change, somebody should find out who made it."),
    ("R4", "Dormant account made a change", "medium",
     lambda s: s["days_inactive"] >= np.log1p(settings.DORMANT_DAYS),
     "Accounts nobody watches are easy to take over quietly."),
    ("R5", "Risky login", "medium",
     lambda s: (s["new_location"] == 1) | (s["failed_logins"] >= np.log1p(settings.FAILED_LOGIN_LIMIT)),
     "A new location or repeated failed logins can mean stolen credentials."),
    ("R6", "Burst of changes", "medium",
     lambda s: s["changes_per_hour"] > np.log(settings.BURST_LIMIT),
     "Mass changes are how one break-in reaches every customer."),
    ("R7", "File size jumped", "medium",
     lambda s: s["size_change"] > np.log(settings.SIZE_JUMP),
     "A swapped file is rarely the same size as the original."),
    ("R8", "Download spike", "medium",
     lambda s: s["download_jump"] > np.log(settings.DOWNLOAD_SPIKE),
     "More downloads means more people exposed if the file is bad."),
    ("R9", "Change made off hours", "medium",
     lambda s: s["off_hours"] == 1,
     "Fewer people are around to notice."),
]
RULE_NAMES = {rule_id: name for rule_id, name, *_ in RULES}
POINTS = {"high": 2, "medium": 1}


def apply_rules(signals, levels=None):
    """Return a yes/no column per rule, plus total points and the alert decision.

    levels can override a rule's level, for example {"R3": "high"}. The change ticket
    experiment uses that to ask what happens when tickets become reliable.
    """
    levels = levels or {}
    result = pd.DataFrame(index=signals.index)
    points = pd.Series(0, index=signals.index)
    for rule_id, _name, level, test, _why in RULES:
        result[rule_id] = test(signals).astype(int)
        points += result[rule_id] * POINTS[levels.get(rule_id, level)]
    result["points"] = points
    result["alert"] = (points >= settings.ALERT_POINTS).astype(int)
    return result


def reasons(rule_row):
    """The names of the rules that fired for one record, for a person to read."""
    return [RULE_NAMES[r] for r in RULE_NAMES if rule_row[r] == 1]
