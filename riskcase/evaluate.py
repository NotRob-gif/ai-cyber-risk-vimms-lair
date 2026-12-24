"""Scores a detector against the answer key.

Words used here:
    true positive   an attack record that raised an alert
    false positive  a legitimate record that raised an alert (wasted time)
    false negative  an attack record with no alert (a miss)
    precision       of the alerts, how many were real?
    recall          of the attacks, how many were caught?
    F1              one number that is only high when precision and recall both are
"""

import math

import numpy as np
import pandas as pd


def percent(share):
    """62.5 percent is written as 63%. Python's own rounding would say 62%."""
    return f"{math.floor(share * 100 + 0.5)}%"


def confusion(truth, alerts):
    truth, alerts = np.asarray(truth), np.asarray(alerts)
    return {
        "true_positives": int(((truth == 1) & (alerts == 1)).sum()),
        "false_positives": int(((truth == 0) & (alerts == 1)).sum()),
        "false_negatives": int(((truth == 1) & (alerts == 0)).sum()),
        "true_negatives": int(((truth == 0) & (alerts == 0)).sum()),
    }


def _share(part, whole):
    return part / whole if whole else 0.0


def score(truth, alerts, days):
    """All the headline numbers for one detector on one dataset."""
    c = confusion(truth, alerts)
    precision = _share(c["true_positives"], c["true_positives"] + c["false_positives"])
    recall = _share(c["true_positives"], c["true_positives"] + c["false_negatives"])
    return {
        **c,
        "precision": precision,
        "recall": recall,
        "f1": _share(2 * precision * recall, precision + recall),
        "false_positive_rate": _share(c["false_positives"], c["false_positives"] + c["true_negatives"]),
        "alerts_per_day": (c["true_positives"] + c["false_positives"]) / days,
    }


def wilson_interval(successes, total, z=1.96):
    """95 percent range for a percentage. It stays honest when the sample is small."""
    if total == 0:
        return 0.0, 1.0
    p = successes / total
    middle = (p + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return max(0.0, middle - half), min(1.0, middle + half)


def recall_by_scenario(records, alerts):
    """How much of each kind of attack was caught."""
    attacks = records.assign(caught=np.asarray(alerts))[records["is_attack"] == 1]
    table = attacks.groupby("scenario")["caught"].agg(caught="sum", records="count").reset_index()
    table["recall"] = table["caught"] / table["records"]
    return table


def false_alarms_by_activity(records, alerts):
    """Which kinds of legitimate work get flagged by mistake."""
    normal = records.assign(flagged=np.asarray(alerts))[records["is_attack"] == 0]
    table = normal.groupby("scenario")["flagged"].agg(flagged="sum", records="count").reset_index()
    table["false_alarm_rate"] = table["flagged"] / table["records"]
    return table


def campaign_results(records, alerts):
    """For each attack campaign: was it noticed at all, and how long after it started?"""
    attacks = records.assign(caught=np.asarray(alerts))[records["is_attack"] == 1]
    rows = []
    for campaign_id, group in attacks.groupby("campaign_id"):
        first_alert = group.loc[group["caught"] == 1, "timestamp"].min()
        noticed = pd.notna(first_alert)
        delay = (first_alert - group["timestamp"].min()).total_seconds() / 60 if noticed else np.nan
        rows.append({
            "campaign_id": campaign_id, "scenario": group["scenario"].iloc[0], "records": len(group),
            "noticed": int(noticed), "minutes_to_first_alert": delay,
        })
    return pd.DataFrame(rows)


def precision_at_base_rate(recall, false_positive_rate, attack_share):
    """What precision would be if attacks were this rare. This is Bayes' theorem."""
    caught = recall * attack_share
    false_alarms = false_positive_rate * (1 - attack_share)
    return _share(caught, caught + false_alarms)


def stability_index(past, current, bins=10):
    """Population Stability Index: how far a signal has moved since training.

    Banks use it to watch credit models. Rule of thumb: under 0.10 is steady,
    0.10 to 0.25 is worth watching, over 0.25 means the model may be out of date.
    """
    past, current = np.asarray(past, dtype=float), np.asarray(current, dtype=float)
    if len(np.unique(past)) <= bins:
        edges = np.unique(past)
        edges = np.concatenate([[-np.inf], (edges[1:] + edges[:-1]) / 2, [np.inf]])
    else:
        edges = np.unique(np.quantile(past, np.linspace(0, 1, bins + 1)))
        edges[0], edges[-1] = -np.inf, np.inf
    p = np.histogram(past, edges)[0] / len(past)
    q = np.histogram(current, edges)[0] / len(current)
    p, q = np.maximum(p, 1e-4), np.maximum(q, 1e-4)      # avoids dividing by zero in empty bins
    return float(np.sum((q - p) * np.log(q / p)))
