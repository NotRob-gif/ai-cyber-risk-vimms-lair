"""Trains the change model. Runs inside Amazon SageMaker or on your own computer.

SageMaker starts a rented computer, copies the data in, and tells this script where
everything is through environment variables that start with SM_. When the script ends, it
copies the model folder back to S3 and shuts the computer down.
"""

import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path

import joblib
import pandas as pd
import sklearn

from riskcase import model, rules, signals


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--train", default=os.environ.get("SM_CHANNEL_TRAIN"))
    parser.add_argument("--validation", default=os.environ.get("SM_CHANNEL_VALIDATION"))
    parser.add_argument("--model-dir", default=os.environ.get("SM_MODEL_DIR"))
    args, _ = parser.parse_known_args()

    train = signals.make_signals(pd.read_csv(Path(args.train) / "train.csv"))
    validation = signals.make_signals(pd.read_csv(Path(args.validation) / "validation.csv"))

    # The same two steps as the local experiment: learn what is normal, then set the alert budget.
    forest = model.train(train, args.seed)
    alert_rate = float(rules.apply_rules(validation)["alert"].mean())
    cutoff = model.pick_threshold(model.anomaly_score(forest, validation), alert_rate)

    out = Path(args.model_dir)
    out.mkdir(parents=True, exist_ok=True)
    # The cutoff is saved with the forest, so one fingerprint covers both.
    joblib.dump({"forest": forest, "cutoff": cutoff}, out / "model.joblib")
    fingerprint = hashlib.sha256((out / "model.joblib").read_bytes()).hexdigest()
    (out / "model_info.json").write_text(json.dumps({
        "cutoff": cutoff, "alert_rate": alert_rate, "seed": args.seed, "rows": len(train),
        "scikit_learn": sklearn.__version__, "sha256": fingerprint,
    }, indent=2))

    # Keep the scoring code with the model, so the two can never get out of step.
    here = Path(__file__).resolve().parent
    package = Path(model.__file__).resolve().parent
    (out / "code").mkdir(exist_ok=True)
    shutil.copy(here / "inference.py", out / "code")
    shutil.copytree(package, out / "code" / "riskcase", dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    print(f"Trained on {len(train):,} records with scikit-learn {sklearn.__version__}. Cutoff {cutoff:.4f}")
    print(f"Fingerprint for a person to approve: {fingerprint}")


if __name__ == "__main__":
    main()
