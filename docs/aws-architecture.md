# Running this on AWS (optional)

**Nothing in this project has been created on AWS, and nothing has been spent.** This page is a design. The scripts in [`aws/`](../aws) run on your own computer to prove they work, and none of them can contact AWS.

![AWS design](images/aws-architecture.png)

## Do you even need it?

For this project, no. The model trains in a few seconds on an ordinary computer. A real site might want AWS for three reasons:

- The site and its monitoring live on separate systems, so one break-in does not take out both. That is a direct lesson from this attack.
- Every training run and every approval leaves a record.
- It runs on a schedule without somebody's laptop being on.

## What each piece does

| Piece | Job | Why it is there |
|---|---|---|
| **Amazon S3** | Stores the data, code, models, and alerts | One private place, with old versions kept |
| **SageMaker training job** | Rents a computer, runs `train.py`, saves the model, shuts down | You pay for minutes, not months |
| **An `approved/` folder** | Holds the one model that scoring may use | A person puts it there after checking it. The AWS jobs can read this folder but not write to it, so nothing can approve itself |
| **SageMaker batch transform** | Scores one night's changes with `inference.py`, then shuts down | Nothing is left running |
| **IAM role** | Says exactly what the jobs may touch | [The policy](../aws/sagemaker-role-policy.json) covers one bucket. It cannot delete anything, and it can write to only two folders |
| **CloudTrail and CloudWatch** | Record who did what, and keep the logs | You cannot investigate what was never written down |
| **AWS Budgets** | Emails you when spending passes a limit | Set up first, before anything that costs money |

**What stays off AWS:** the rules and the ticket check. They run next to the site, so detection does not stop if AWS or the model does.

**Why not an always-on endpoint?** SageMaker can also keep a model running around the clock and answer instantly. That costs money the whole time it is on, even when nobody uses it. A nightly job fits a second-line check. If alerts ever need to be instant, serverless inference is the next thing to look at.

## The version problem

I expected to copy the trained model file to AWS. That does not work, and testing showed why.

A saved scikit-learn model only opens safely in the version that saved it. This project uses 1.10.0, and AWS offers older ones:

| Test | Result |
|---|---|
| Open the local model file with scikit-learn 1.9.0 | **Fails with an error** |
| Open the local model file with scikit-learn 1.4.2 | **Fails with an error** |
| Retrain with the same script on 1.9.0, then score the test month | Works. 0 of 10,315 alerts differ |
| Retrain with the same script on 1.4.2, then score the test month | Works. 0 of 10,315 alerts differ |

**So move the script, not the model.** Retrain on AWS, then compare the alerts with the local ones before trusting it.

AWS's own sources disagree about the newest version. The [developer guide](https://docs.aws.amazon.com/sagemaker/latest/dg/sklearn.html) lists 1.4-2, while AWS's software kit (`sagemaker-core` 2.34.0) already lists 1.9-0. The plan uses 1.9-0. Check both before you start.

## How the move would go

**Before anything else:** get permission from whoever pays the bill, and create a budget alert in AWS Budgets.

1. **Create a private S3 bucket.** Block public access, turn on versioning, and keep the default encryption on.
2. **Create the IAM role** with [`sagemaker-role-policy.json`](../aws/sagemaker-role-policy.json). Replace `YOUR-BUCKET`.
3. **Package the code** and upload it to `code/`:
   ```
   tar -czf sourcedir.tar.gz -C aws train.py inference.py -C .. riskcase
   ```
4. **Upload the data** to `data/train/train.csv` and `data/validation/validation.csv`.
5. **Write the requests** and read them:
   ```
   python aws/plan.py --bucket YOUR-BUCKET --role YOUR-ROLE-ARN
   ```
6. **Run the training job.** This is the first step that costs money. You would run it yourself with the AWS command line:
   ```
   aws sagemaker create-training-job --cli-input-json file://aws/local_test_output/requests/create-training-job.json
   ```
7. **Approve the model.** Download it from `models/`, score the test month on your own computer, and compare the alerts with the local results. If they match, copy the package to `approved/` and paste its fingerprint into the model request.
8. **Create the model and run one scoring job.** Check the alerts that land in `alerts/`.
9. **Schedule it** only after a few manual runs go well.

**Why two checks?** The scoring script compares the model with the approved fingerprint, which catches mix-ups. It would not stop someone who swapped the whole package, because the check is inside the package. The folder permission covers that. This is the same lesson as the attack itself: a check does not help if the attacker can edit the check.

## What costs money

| Item | How it is billed | How to keep it small |
|---|---|---|
| Training job | By the second while it runs | The request stops it after 10 minutes |
| Batch transform | By the second while it runs | Once a night, not every hour |
| S3 storage | By the gigabyte each month | This project is under 10 MB |
| CloudWatch logs | By the gigabyte | Delete logs after 90 days |
| **An endpoint left running** | **The whole time it is on, used or not** | This design does not use one |
| **A notebook left running** | **The whole time it is on, used or not** | This design does not use one |

Prices change, so none are listed here. Check the [SageMaker AI pricing page](https://aws.amazon.com/sagemaker/ai/pricing/) first. In December 2026 it listed a free allowance for the first two months. Make sure your account qualifies before counting on it. If your course gives you an AWS Academy lab, that is the safest place to try this.

## Cleaning up

- [ ] No endpoints and no notebooks are running
- [ ] No jobs are scheduled
- [ ] The model, the role, and the bucket are deleted if you are done
- [ ] The next bill is what you expected

## Security choices

| Choice | NIST SP 800-53 control |
|---|---|
| A narrow role that cannot delete anything | AC-6 Least Privilege |
| Encryption for stored files | SC-28 Protection of Information at Rest |
| A person approves each model | CM-3 Configuration Change Control |
| The jobs cannot write to `approved/` | CM-5 Access Restrictions for Change |
| A fingerprint check before a model loads | SI-7 Software, Firmware, and Information Integrity |
| The scoring computer has no internet access | SC-7 Boundary Protection |
| Old versions of every file are kept, in case one is overwritten | CP-9 System Backup |
| CloudTrail records every action | AU-12 Audit Record Generation |

## New risks this would add

- **Another supplier.** AWS becomes something the site depends on (R-12).
- **A bucket set to public by accident.** This is a common cause of leaks. Block public access at the account level.
- **A surprise bill.** A budget alert warns you. It does not stop the spending.
- **Staff activity stored in the cloud.** Send only the columns the model needs.

## What was tested, and what was not

**Tested locally**

- `train.py` and `inference.py` run in SageMaker's folder layout and give the same alerts as the main experiment.
- They also run with the library versions in AWS's containers.
- All three requests match AWS's own description of its API.
- A swapped model file is refused.

**Not tested**

- Nothing has run on real AWS. Expect small surprises with permissions, regions, and account limits.
