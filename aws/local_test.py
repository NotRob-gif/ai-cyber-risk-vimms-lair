"""Runs the AWS scripts on your own computer, laid out the way SageMaker would.

    python aws/local_test.py

No AWS account, no internet, and no cost.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def run(out=HERE / "local_test_output"):
    """Copy the code and data into SageMaker's folder layout, train, then score the test month."""
    shutil.rmtree(out, ignore_errors=True)
    code, train, validation, model_dir = (out / name for name in ("code", "train", "validation", "model"))
    for folder in (code, train, validation, model_dir):
        folder.mkdir(parents=True)
    for script in ("train.py", "inference.py"):
        shutil.copy(HERE / script, code)
    shutil.copytree(ROOT / "riskcase", code / "riskcase", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "data" / "synthetic" / "train.csv", train)
    shutil.copy(ROOT / "data" / "synthetic" / "validation.csv", validation)

    environment = {**os.environ, "SM_CHANNEL_TRAIN": str(train), "SM_CHANNEL_VALIDATION": str(validation),
                   "SM_MODEL_DIR": str(model_dir)}
    subprocess.run([sys.executable, "train.py", "--seed", "2026"], cwd=code, env=environment, check=True)

    # Score with the copy of the code that was saved next to the model, as SageMaker would.
    scoring = ("import inference, pathlib\n"
               "loaded = inference.model_fn('..')\n"
               f"body = pathlib.Path(r'{ROOT / 'data' / 'synthetic' / 'test.csv'}').read_bytes()\n"
               "result = inference.predict_fn(inference.input_fn(body), loaded)\n"
               "pathlib.Path('../alerts.csv').write_text(inference.output_fn(result), encoding='utf-8')\n")
    subprocess.run([sys.executable, "-c", scoring], cwd=model_dir / "code", check=True)
    return model_dir


if __name__ == "__main__":
    folder = run()
    info = json.loads((folder / "model_info.json").read_text())
    alerts = (folder / "alerts.csv").read_text(encoding="utf-8").splitlines()
    print(f"Scored {len(alerts) - 1:,} records with a cutoff of {info['cutoff']:.4f}. It works, and it cost nothing.")
