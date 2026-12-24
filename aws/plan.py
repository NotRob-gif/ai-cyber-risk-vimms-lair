"""Writes the exact requests that would run this on AWS. It cannot send them.

    python aws/plan.py --bucket my-bucket --role arn:aws:iam::123456789012:role/change-model

There is no code in this project that creates anything on AWS. This script writes JSON files
you can read first. docs/aws-architecture.md explains how to use them if you decide to.
"""

import argparse
import json
from pathlib import Path

# From AWS's own image list (sagemaker-core 2.34.0, checked December 24, 2026).
IMAGE = "683313688378.dkr.ecr.us-east-1.amazonaws.com/sagemaker-scikit-learn:1.9-0-cpu-py3"
MACHINE = "ml.m5.large"
TAGS = [{"Key": "project", "Value": "vimms-lair-case-study"}]


def _folder(uri):
    return {"S3DataSource": {"S3DataType": "S3Prefix", "S3Uri": uri}}


def build_requests(bucket, role, name="change-model"):
    """Return the three requests, keyed by the AWS action that would use them."""
    s3 = f"s3://{bucket}"
    training = {
        "TrainingJobName": f"{name}-training",
        "AlgorithmSpecification": {"TrainingImage": IMAGE, "TrainingInputMode": "File"},
        "RoleArn": role,
        "InputDataConfig": [
            {"ChannelName": channel, "DataSource": _folder(f"{s3}/data/{channel}/"), "ContentType": "text/csv"}
            for channel in ("train", "validation")
        ],
        "OutputDataConfig": {"S3OutputPath": f"{s3}/models/"},
        "ResourceConfig": {"InstanceType": MACHINE, "InstanceCount": 1, "VolumeSizeInGB": 5},
        "StoppingCondition": {"MaxRuntimeInSeconds": 600},          # a hard stop after 10 minutes
        "HyperParameters": {
            "sagemaker_program": json.dumps("train.py"),
            "sagemaker_submit_directory": json.dumps(f"{s3}/code/sourcedir.tar.gz"),
            "seed": "2026",
        },
        "Tags": TAGS,
    }
    model = {
        "ModelName": name,
        "ExecutionRoleArn": role,
        "PrimaryContainer": {
            "Image": IMAGE,
            "ModelDataUrl": f"{s3}/approved/model.tar.gz",         # a person puts it here after checking it
            "Environment": {
                "SAGEMAKER_PROGRAM": "inference.py",
                "SAGEMAKER_SUBMIT_DIRECTORY": "/opt/ml/model/code",
                "APPROVED_MODEL_SHA256": "PASTE-THE-FINGERPRINT-A-PERSON-APPROVED",
            },
        },
        "EnableNetworkIsolation": True,                             # the scoring computer cannot reach the internet
        "Tags": TAGS,
    }
    scoring = {
        "TransformJobName": f"{name}-nightly",
        "ModelName": name,
        "TransformInput": {"DataSource": _folder(f"{s3}/incoming/"), "ContentType": "text/csv", "SplitType": "None"},
        "TransformOutput": {"S3OutputPath": f"{s3}/alerts/", "Accept": "text/csv"},
        "TransformResources": {"InstanceType": MACHINE, "InstanceCount": 1},
        "MaxPayloadInMB": 20,
        "Tags": TAGS,
    }
    return {"create-training-job": training, "create-model": model, "create-transform-job": scoring}


def main():
    parser = argparse.ArgumentParser(description="Write the AWS requests to files. Nothing is sent.")
    parser.add_argument("--bucket", default="YOUR-BUCKET")
    parser.add_argument("--role", default="arn:aws:iam::123456789012:role/YOUR-ROLE")
    args = parser.parse_args()
    out = Path(__file__).resolve().parent / "local_test_output" / "requests"
    out.mkdir(parents=True, exist_ok=True)
    for action, request in build_requests(args.bucket, args.role).items():
        (out / f"{action}.json").write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {action}.json")
    print("\nNothing was created on AWS and nothing was spent. These are files on your computer.")


if __name__ == "__main__":
    main()
