# AWS scripts

Optional. Read [the design](../docs/aws-architecture.md) first. **Nothing in this folder can contact AWS or cost money.**

| File | What it does |
|---|---|
| `local_test.py` | Runs the whole thing on your computer, laid out the way SageMaker would |
| `train.py` | Trains the change model |
| `inference.py` | Scores new changes. Refuses a model file that was not approved |
| `plan.py` | Writes the exact AWS requests to files, so you can read them |
| `sagemaker-role-policy.json` | The permissions the jobs would get |

```
python aws/local_test.py
python aws/plan.py --bucket YOUR-BUCKET --role YOUR-ROLE-ARN
```
