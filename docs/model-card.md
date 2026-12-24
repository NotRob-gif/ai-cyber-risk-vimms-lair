# Model cards

A model card is a label for a model, like the one on food. It says what the model is for, what went into it, how well it works, and when not to use it.

## Change model

| | |
|---|---|
| **What it does** | Scores how unusual a change to a file, link, or page looks |
| **Type** | Isolation Forest, 200 trees, unsupervised (it never sees which records were attacks) |
| **Input** | 13 signals about each change, such as size change, ticket, and login location ([list](../riskcase/signals.py)) |
| **Output** | A score, and an alert when the score passes the cutoff |
| **Training data** | 20,046 simulated changes over 60 days. 46 are unlabeled attacks, left in on purpose |
| **Results, average of 30 runs** | Caught 81% of attack records. 31% of alerts were real. F1 0.45 |
| **Compared with plain rules** | Slightly worse. The rules scored 0.47 |
| **Weak spots** | Patient attackers (3% caught), programs planted on a server (42%), mass page changes (69%) |
| **Unfair to** | Returning volunteers, who are flagged far more than others |
| **Decision** | Do not use for now |

## Page reader

| | |
|---|---|
| **What it does** | Flags code added to a web page that looks like nothing staff have added before |
| **Type** | Character chunks weighted by rarity (TF-IDF), compared with the 5 closest past edits |
| **Input** | The lines that were added to a page. It ignores visible words, because words cannot run |
| **Output** | A strangeness score from 0 to 1, an alert when it passes the cutoff, and the closest past edit |
| **Training data** | About 2,760 simulated page edits that had an approved ticket |
| **Results, average of 30 runs** | Caught 88% of tampered pages. 79% of alerts were real. F1 0.83 |
| **Compared with page rules** | Better in all 30 runs. The rules scored 0.67 |
| **Weak spots** | Misses every bad script saved on the site under a normal name. Learns bad habits from dirty training data |
| **Decision** | Worth a silent trial beside the rules |

## Both models

- **Use them for:** a second look at changes on a download site, with a person reviewing every alert.
- **Do not use them for:** blocking anything automatically, judging people, or any other kind of website without new tests.
- **Tested on:** simulated data only. Real results will be worse.
- **Owner:** not assigned. This is a prototype.
- **Version:** December 2026, scikit-learn 1.10.0, main seed 2026.
- **More:** [results](experiment-results.md), [oversight review](ai-governance.md)
