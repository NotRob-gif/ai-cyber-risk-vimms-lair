"""The machine learning detector: an Isolation Forest.

The idea: build many trees that split the data at random. Unusual records get separated
from the rest in fewer splits, so a short path means "this one is odd". The model never
sees which records were attacks. It only learns what is common.
"""

import numpy as np
from sklearn.ensemble import IsolationForest

from riskcase import settings


def train(train_signals, seed):
    """Fit the forest on past activity. No answer column goes in."""
    forest = IsolationForest(
        n_estimators=settings.FOREST_TREES,
        max_samples=settings.FOREST_SAMPLE,
        random_state=seed,
    )
    return forest.fit(train_signals)


def anomaly_score(forest, signals):
    """Higher means more unusual. scikit-learn returns the opposite, so flip the sign."""
    return -forest.score_samples(signals)


def pick_threshold(validation_scores, alert_rate):
    """Choose the cutoff that flags a set share of records.

    This uses no answers. It is a staffing decision: how many alerts can people review?
    """
    return float(np.quantile(validation_scores, 1 - alert_rate))


def rarity(train_signals, record_signals):
    """For each signal, the share of past records at least this extreme (small = rare).

    This explains a record, not the model's inner math. It is a reading aid for the
    person reviewing the alert.
    """
    shares = {}
    for name, value in record_signals.items():
        past = train_signals[name]
        if past.nunique() <= 2:
            shares[name] = float((past == value).mean())
        else:
            shares[name] = float(min((past >= value).mean(), (past <= value).mean()))
    return shares


def unusual_signals(train_signals, record_signals, top=3):
    """The few signals that make this record stand out the most, rarest first."""
    shares = rarity(train_signals, record_signals)
    ranked = sorted(shares.items(), key=lambda item: item[1])
    return [(name, share) for name, share in ranked[:top] if share < 0.10]
