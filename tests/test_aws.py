"""The AWS scripts are tested here, on this computer. Nothing talks to AWS."""

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

AWS = Path(__file__).resolve().parent.parent / "aws"
sys.path.insert(0, str(AWS))

import inference  # noqa: E402
import local_test  # noqa: E402
import plan  # noqa: E402

from riskcase import settings  # noqa: E402

BUCKET, ROLE = "example-bucket", "arn:aws:iam::123456789012:role/example"


@pytest.fixture(scope="module")
def model_folder(tmp_path_factory):
    return local_test.run(tmp_path_factory.mktemp("sagemaker") / "run")


def test_cloud_scripts_give_the_same_alerts_as_the_experiment(model_folder):
    cloud = pd.read_csv(model_folder / "alerts.csv")
    local = pd.read_csv(settings.RESULTS / "scored_test_records.csv")
    assert cloud["model_alert"].tolist() == local["model_alert"].tolist()
    assert cloud["rules_alert"].tolist() == local["rules_alert"].tolist()


def test_a_swapped_model_file_is_refused(model_folder, monkeypatch):
    info = json.loads((model_folder / "model_info.json").read_text())
    monkeypatch.setenv("APPROVED_MODEL_SHA256", info["sha256"])
    inference.model_fn(model_folder)                                   # the approved file loads
    monkeypatch.setenv("APPROVED_MODEL_SHA256", "0" * 64)
    with pytest.raises(RuntimeError, match="does not match"):
        inference.model_fn(model_folder)


def test_the_jobs_cannot_approve_their_own_model():
    """Scoring reads from approved/. Only a person can write there."""
    location = plan.build_requests(BUCKET, ROLE)["create-model"]["PrimaryContainer"]["ModelDataUrl"]
    assert location.startswith(f"s3://{BUCKET}/approved/")
    policy = json.loads((AWS / "sagemaker-role-policy.json").read_text())
    writes = [s for s in policy["Statement"] if "s3:PutObject" in s["Action"]]
    assert len(writes) == 1
    assert not any("approved" in resource for resource in writes[0]["Resource"])


def test_only_csv_is_accepted():
    with pytest.raises(ValueError):
        inference.input_fn("{}", "application/json")


def test_nothing_here_can_reach_aws():
    for script in AWS.glob("*.py"):
        text = script.read_text(encoding="utf-8")
        assert "import boto3" not in text and "import sagemaker" not in text, script.name


def test_requests_match_the_real_aws_api():
    """botocore ships AWS's own description of every request, so they can be checked offline."""
    pytest.importorskip("botocore", reason="optional: pip install botocore")
    from botocore.loaders import Loader
    from botocore.model import ServiceModel
    from botocore.validate import ParamValidator

    service = ServiceModel(Loader().load_service_model("sagemaker", "service-2"))
    actions = {"create-training-job": "CreateTrainingJob", "create-model": "CreateModel", "create-transform-job": "CreateTransformJob"}
    for name, request in plan.build_requests(BUCKET, ROLE).items():
        report = ParamValidator().validate(request, service.operation_model(actions[name]).input_shape)
        assert not report.has_errors(), report.generate_report()


def test_the_role_can_only_touch_its_own_bucket():
    policy = json.loads((AWS / "sagemaker-role-policy.json").read_text())
    for statement in policy["Statement"]:
        actions = statement["Action"] if isinstance(statement["Action"], list) else [statement["Action"]]
        resources = statement["Resource"] if isinstance(statement["Resource"], list) else [statement["Resource"]]
        assert not any("*" in action for action in actions), "no wildcard actions"
        assert not any("Delete" in action for action in actions), "it cannot delete anything"
        if any(action.startswith("s3:") for action in actions):
            assert all("YOUR-BUCKET" in resource for resource in resources)
