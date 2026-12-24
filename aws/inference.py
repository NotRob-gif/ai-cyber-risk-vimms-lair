"""Scores new changes with the trained model. SageMaker calls these four functions in order.

model_fn    load the model once
input_fn    turn the incoming CSV into a table
predict_fn  score it
output_fn   send CSV back

The model only raises alerts. Nothing here can block, delete, or change anything.
"""

import hashlib
import io
import os
from pathlib import Path

import joblib
import pandas as pd

from riskcase import model, rules, signals


def model_fn(model_dir):
    folder = Path(model_dir)
    file = folder / "model.joblib"

    # A model file is a download too, and loading one can run code. If an approved
    # fingerprint was set, refuse to load anything else. This catches mix-ups. It cannot stop
    # someone who replaces the whole package, because this check is inside the package. That is
    # why the approved package sits in a folder these jobs cannot write to.
    approved = os.environ.get("APPROVED_MODEL_SHA256")
    actual = hashlib.sha256(file.read_bytes()).hexdigest()
    if approved and approved != actual:
        raise RuntimeError("The model file does not match the approved fingerprint. Refusing to load it.")

    return joblib.load(file)


def input_fn(body, content_type="text/csv"):
    if not content_type.startswith("text/csv"):
        raise ValueError(f"Send text/csv, not {content_type}")
    text = body.decode("utf-8") if isinstance(body, (bytes, bytearray)) else body
    return pd.read_csv(io.StringIO(text))


def predict_fn(records, loaded):
    s = signals.make_signals(records)
    fired = rules.apply_rules(s)
    scores = model.anomaly_score(loaded["forest"], s)
    return pd.DataFrame({
        "event_id": records["event_id"],
        "anomaly_score": scores.round(4),
        "model_alert": (scores > loaded["cutoff"]).astype(int),
        "rules_alert": fired["alert"],
        "rules_fired": ["; ".join(rules.reasons(row)) for _, row in fired.iterrows()],
    })


def output_fn(result, accept="text/csv"):
    return result.to_csv(index=False)
