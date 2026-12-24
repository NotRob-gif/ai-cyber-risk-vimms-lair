# Can software catch this kind of attack?

Two tests on a made-up download site. All data is simulated.

- **Test 1:** nine plain rules against a machine learning model, using facts about each change.
- **Test 2:** a model that reads the code added to web pages, against rules and a simple ticket check.

Both were designed and committed before anything was scored: [test 1 design](experiment-design.md), [test 2 design](follow-up-design.md).

## The answer in five lines

1. In test 1, the plain rules did slightly better than the model.
2. In test 2, the model did clearly better than the rules, because it caught tricks nobody had written a rule for.
3. In both tests, a good habit was worth more than a clever tool: **make sure every change has a ticket.**
4. Both models had blind spots, and neither one said so.
5. None of this replaces checking files against a signed list.

## Test 1: rules against a model

One month on the pretend site: about 10,000 normal changes and 14 attacks modeled on the real one.

| | Rules | Isolation Forest | Either one |
|---|---|---|---|
| Attack records caught (recall) | **90%** (86 to 93) | 76% (71 to 80) | 90% (86 to 93) |
| Alerts that were real (precision) | **34%** (31 to 37) | 30% (27 to 33) | 26% (24 to 29) |
| F1 score | **0.49** | 0.43 | 0.41 |
| False alarms (false positives) | 559 | 554 | 802 |
| Attack records missed (false negatives) | **31** | 77 | 31 |
| Alerts per day | 28 | 26 | 36 |

Ranges are 95 percent intervals.

![Confusion matrices for the rules and the Isolation Forest](images/confusion-matrices.png)

### One run can be luck, so the test ran 30 more times

| Average of 30 runs | Rules | Isolation Forest | Either one |
|---|---|---|---|
| Recall | 87% | 81% | 92% |
| Precision | 33% | 31% | 26% |
| F1 score | 0.47 | 0.45 | 0.41 |
| Alerts per day | 29 | 29 | 39 |

The rules had the higher F1 in 21 of 30 runs. The gap is small, and the two overlap a lot. The fair conclusion is that the model did not beat the rules, not that it is useless.

![F1 scores for 30 runs of each detector](images/score-spread.png)

### They miss different things

![Share of attack records caught by each detector, by kind of attack](images/caught-by-attack.png)

- The rules were weaker on **links pointed elsewhere** when the bad file sat on the site's own server. The host looked approved, so only the missing ticket stood out.
- The model was weaker on **mass page changes** and **programs planted on a server**, where only one or two clues are unusual.
- Both nearly always missed the **patient attacker**, who copies normal behavior. The rules flagged at least one of his changes in 54 of 60 campaigns, but it took them a typical 8.6 days.

Adding the model to the rules caught about 17 more attack records a month and cost about 264 more false alarms. That is roughly 15 false alarms for each extra catch.

### Better paperwork beat a better detector

In the main test, 8 percent of legitimate changes had no ticket, so "no ticket" alone was too noisy to act on. I raised the share of changes with a ticket and made that rule strict.

![Alerts per day as ticket habits improve, for the usual and strict rules](images/ticket-effect.png)

With 99.5 percent of changes ticketed, the strict rule caught **95%** of attack records instead of 87%, for the same 28 alerts a day. Adding the model got to 92% and needed 38 alerts a day.

### When the site changes, the alarms get worse

The same rules and model also ran on a busy holiday month with a hosting move.

| | Ordinary month | Holiday month |
|---|---|---|
| Rules: alerts per day | 29 | 49 |
| Rules: alerts that were real | 33% | 20% |
| Model: alerts per day | 29 | 55 |
| Model: alerts that were real | 31% | 17% |

This is called drift. The standard check for it, the Population Stability Index, **said everything was fine**: no signal scored above 0.05, and the usual warning line is 0.10. The lesson is to watch the number of alerts, not just the drift score.

### Real attacks are rare, and that changes everything

About 3 percent of the test records were attacks. Real life is nowhere near that. The same detectors, with the same skill:

| If attacks are... | Alerts that are real (rules) | Alerts that are real (model) |
|---|---|---|
| 3 in 100 changes | 31% | 30% |
| 1 in 100 | 13% | 12% |
| 1 in 1,000 | 1.4% | 1.3% |
| 1 in 10,000 | 0.1% | 0.1% |

At 1 in 1,000, about 70 alerts have to be checked to find one real attack. Any vendor's accuracy number should come with this question: how common were attacks in your test?

### Who gets flagged by mistake

False alarms do not land evenly. Volunteers coming back after months away had 56 percent of their changes flagged by the rules and 37 percent by the model. Staff on ordinary days had about 1 percent. A person reviewing alerts should know that before accusing anyone.

## Test 2: reading the page

Test 1 only knew facts about a change. The real attacker hid a script in every game page, so this test looks at the code itself.

| Average of 30 runs | Ticket check | Page rules | Page reader |
|---|---|---|---|
| Tampered pages caught (recall) | **97%** | 63% | 88% |
| Alerts that were real (precision) | 33% | 72% | **79%** |
| F1 score | 0.49 | 0.67 | **0.83** |
| False alarms per month | 191 | 23 | 23 |

The page reader beat the page rules in all 30 runs. Here is why:

| Kind of tampering | Ticket check | Page rules | Page reader |
|---|---|---|---|
| Script loaded from an outside site | Caught | Caught | Caught |
| Hidden scrambled script (closest to the real attack) | Caught | Caught | Caught |
| Download link swapped | Caught | Caught | Caught |
| Automatic redirect | Caught | Caught | Caught |
| Invisible link over the page | Caught | Caught | Caught |
| Script hidden in a broken picture | Caught | **Missed** | Caught |
| Download button that sends you elsewhere | Caught | **Missed** | Caught |
| Bad script stored on the site under a normal name | Caught | **Missed** | **Missed** |

"Caught" means at least 96 percent of the time. "Missed" means every time.

- **What the model is good at:** noticing something it has never seen. Nobody wrote a rule for two of these tricks, on purpose, and it caught both.
- **What it cannot do:** notice something that looks normal. The last row was missed every single time. The ticket check, which cannot read at all, caught 98 percent of them.
- **What can break it:** its training data. When 10 tampered pages slipped into what it learned from, it caught 64 percent instead of 88 percent. It had learned that tampering was normal.

Seven perfect rows are a warning sign, not a triumph. The fake pages are much tidier than real ones, so real results would likely be worse.

### The same-file rule

The attacker used one malware file for every game. A rule that flags identical contents on three different items within a day:

| | Nine rules | Plus the same-file rule |
|---|---|---|
| Swapped files caught | 97% | 99.7% |
| Swapped files hidden inside a real zip | 90% | 99% |
| Extra false alarms | | About 2 a day |
| If the attacker changes each copy slightly | 97% | 97%, no help at all |

It does exactly what it was meant to do, and one small change by the attacker defeats it. It is cheap, so it is worth having, but it cannot be the plan.

## What I would tell a boss

1. **Fix the ticket habit first.** It costs little and helped more than adding the model did.
2. **Use rules as the main alarm.** They are easy to explain, and every alert comes with a reason.
3. **Use a model to read page changes, not to judge people's behavior.** That is where it earned its place.
4. **Keep a person in charge.** Most alerts are false, and some people get flagged far more than others.
5. **Put the money into signed file lists checked from a separate server.** That stops the attack that no detector saw.

## What I expected, and what happened

| I expected | What happened |
|---|---|
| The rules would win on patterns they were written for | Mostly. The model was better at spotting changed links |
| `installer_swap` would be a weak spot for the rules | **Wrong.** They caught 93 percent, because the file size and missing ticket gave it away |
| Both would miss the patient attacker | Yes |
| Drift would raise false alarms | Yes, and the standard drift check missed it |
| The page reader would raise false alarms on unusual but honest edits | **Wrong.** Its false alarms came from picture descriptions |
| Both would miss a bad script with a normal name | Yes, every time |

## Limits

- **The data is made up.** The site, the attacks, and the detectors all come from this project. That is the biggest weakness here, and only real data can fix it.
- **Test 1 favors the rules and test 2 favors the model.** The rules were written with the attack in mind. Two tricks in test 2 were left out of the rules on purpose.
- **The models were not tuned.** A better-tuned model might do better. Tuning after seeing the scores would have made the numbers mean less.
- **Attackers adapt.** Only two scenarios involve one who tries to blend in, and both mostly worked.
- **Percentages are for records, not break-ins.** One big campaign counts more than a small one.

## Run it yourself

```
python -m riskcase.experiment
python -m riskcase.follow_up
python -m riskcase.figures
```

The first takes about 2 minutes and the second about 1.5. With the library versions in `requirements.txt`, the numbers will match these, because every run uses fixed seeds.
