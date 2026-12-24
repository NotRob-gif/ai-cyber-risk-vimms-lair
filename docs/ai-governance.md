# AI oversight review

> A review of the two models in this project, using the NIST AI Risk Management Framework 1.0. All results are from simulated data.

The two models:

- **Change model** (Isolation Forest): scores how unusual a change to a file, link, or page looks, using facts such as who made it and when.
- **Page reader** (nearest neighbors): reads the code added to a page and compares it with approved edits from the past.

## The short version

- **Decision: neither model should be a main control.** Rules, tickets, and signed file lists come first.
- **The page reader is worth a trial.** It caught tricks nobody had written a rule for.
- **The change model is not, for now.** Plain rules did slightly better and are easier to explain.
- Of 30 points reviewed, 16 are done, 10 are partly done, and 4 are gaps. The biggest gap is that nothing has been tested on real data.

## The ground rules

| The models may | The models may never |
|---|---|
| Raise an alert | Block, delete, or change anything |
| Sort alerts so the strangest come first | Lock an account |
| Show why something looks unusual | Be the only reason someone is accused |

Automatic shutoff is allowed for one thing only: a high **rule** may turn downloads off. That is easy to undo, and serving malware is not. A model score may never do it, because a score cannot explain itself.

## Six questions that matter most

### Is it reliable?

Not enough to trust alone. Over 30 runs, the change model caught between 63% and 91% of attack records, depending on the month. The page reader was steadier, but it missed one kind of tampering every single time. Always report a range, never one number.

### Who is in charge?

A person decides on every alert. The model only changes the order they look in. Three roles are needed:

| Role | Job | Who it would be |
|---|---|---|
| Model owner | Decides whether it runs, and answers for it | Platform owner |
| Reviewer | Looks at each alert and records the outcome | Security analyst |
| Checker | Repeats the tests before any change goes live | Someone who did not build it |

### What do false alarms cost?

Most alerts are false. Only 31% of the change model's alerts were real, in a test where attacks were common. If attacks were 1 in 1,000 changes, about 75 alerts would have to be checked to find one.

They also land unfairly. Returning volunteers had 37% of their changes flagged by the model, against 1.4% for everyday changes. An alert is a reason to look, not proof of anything.

### What happens when the site changes?

It gets worse, quietly. In a busy holiday month, the change model's alerts went from 29 to 55 a day, and the rules went from 29 to 49. The standard drift score never reached its warning line: the highest was 0.05, and the line is 0.10. So the plan below watches the number of alerts too.

### Is the data any good?

It is clean, small, and made up, which is the biggest limit of this project. The page reader also depends on clean history. When 10 tampered pages slipped into what it learned from, it caught 64% instead of 88%. Train only on changes with an approved ticket, and check a sample by hand first.

### What if people trust it too much?

This is the risk that is easiest to miss (R-13 in the risk register). A quiet screen feels safe, but both models missed anything that looked normal. Three habits help:

- Show the known blind spots next to the alerts.
- Test it with a harmless fake change every month, and see whether anyone notices.
- Never remove another control because the model is running.

## Monitoring plan

| What to check | How often | Warning line | What to do |
|---|---|---|---|
| Alerts per day | Weekly | 50 percent above the usual number | Look for a change on the site before blaming the model |
| Share of alerts that were real | Monthly | Below 1 in 10 | Raise the cutoff or switch it off |
| Drift score for each signal | Monthly | 0.10 to look into it, 0.25 to act | Retrain on recent approved changes, then test again |
| Alerts by group of people | Monthly | One group flagged three times more than others | Review the cause and tell reviewers |
| Attacks found some other way | Every time | Any | Find out why the model missed it |
| Harmless fake change | Monthly | Not noticed within a day | Fix the process, not only the model |

The warning lines are my proposals, apart from 0.10 and 0.25, which are common rules of thumb for the drift score.

## When to switch it off

- Alerts per day double for a week and nobody can say why.
- An attack is found that the model should have caught.
- Its training data may include an attack.
- Reviewers cannot keep up.

Any administrator can do it without asking. The rules and the ticket check keep running, so the basic protection stays.

## The full review

### Govern: Who is responsible, and what are the rules?

| Framework ID | Question | Answer | Status | Next step |
|---|---|---|---|---|
| GOVERN 1.1 | Do we know which laws and rules apply? | The prototype has no personal data. A live version would log staff logins and locations, so privacy and workplace rules would apply. | Partly | Get a privacy review before using real logs |
| GOVERN 1.4 | Are the rules for using the model written down? | Yes. It may raise an alert. It may not block, delete, or lock anything. | Done | Review the rule whenever the model gets a new job |
| GOVERN 1.5 | Is someone checking on it regularly? | A monthly check is defined, but nobody is assigned to it. | Partly | Name an owner and put the date on a calendar |
| GOVERN 1.6 | Is there a list of the models in use? | Yes. Both models have a model card. | Done | Add any new model to the list before it is used |
| GOVERN 1.7 | Can it be switched off safely? | Yes. The rules and ticket check run without it, so switching it off removes extra alerts and nothing else. | Done | Practice switching it off once a year |
| GOVERN 2.1 | Does everyone know who is responsible? | Roles are written down but not filled. | Partly | Assign a person to each role |
| GOVERN 3.2 | Is it clear what the person decides and what the model decides? | Yes. The model sorts, a person decides. | Done | Repeat this in reviewer training |
| GOVERN 6.1 | Are risks from outside software covered? | The project pins exact versions of open-source libraries. Moving to AWS would add a supplier. | Partly | Add libraries and AWS to the component list |

### Map: What is it for, and who could it affect?

| Framework ID | Question | Answer | Status | Next step |
|---|---|---|---|---|
| MAP 1.1 | Is the purpose clear? | Yes. A second line of alerts about changes to a download site. It is not for judging people. | Done | Refuse new uses until this review is repeated |
| MAP 1.5 | How much risk are we willing to take with it? | The model gets the same alert budget as the rules, so it cannot swamp the reviewers. | Done | Ask reviewers whether the budget is realistic |
| MAP 2.2 | Do people know what it cannot see? | Yes. It misses anything that looks normal, such as a bad script stored on the site under a normal name. | Done | Show the known blind spots next to every alert list |
| MAP 2.3 | Was it tested in a trustworthy way? | Yes. The design was locked before scoring, training and test data are separate, and one bug fix is documented with both sets of numbers. | Done | Have someone else repeat the test |
| MAP 3.2 | What do its mistakes cost? | Reviewer time, and wrongly suspecting volunteers. A miss means malware reaches visitors. | Done | Track the hours spent on false alarms |
| MAP 3.5 | Is human review built in? | Every alert needs a person. There is no timed target for how fast. | Partly | Set a review time for each kind of alert |
| MAP 5.1 | Who could be harmed by it? | Returning volunteers. In test 1, 37 percent of their changes were flagged by the model, against about 1 percent for everyday staff changes. | Done | Tell reviewers, and never punish anyone based on an alert alone |

### Measure: How well does it work, and how do we know?

| Framework ID | Question | Answer | Status | Next step |
|---|---|---|---|---|
| MEASURE 1.1 | Are we measuring the right things? | Yes. Missed attacks, false alarms, and workload, not just one score. | Done | Add the time from change to alert in a live pilot |
| MEASURE 2.1 | Are the tests documented? | Yes. Data, code, settings, and results are all in the project. | Done | Keep results for every new version |
| MEASURE 2.3 | Was it tested in conditions like real use? | No. All data is simulated. | Gap | Run it silently beside the rules on real changes for 90 days |
| MEASURE 2.4 | Will we notice if it stops working? | Partly. The standard drift score stayed quiet while false alarms nearly doubled. | Partly | Watch alerts per day as well as the drift score |
| MEASURE 2.5 | Are its results reliable? | Only within the simulation. Scores moved a lot between runs in test 1. | Partly | Report a range, never a single number |
| MEASURE 2.6 | Does it fail safely? | Yes. If it breaks, the rules and ticket check still work. | Done | Alert when the model has not run |
| MEASURE 2.7 | Can an attacker fool or poison it? | Yes. Ten tampered pages in its training data cut what the page reader caught from 88 to 64 percent. | Gap | Train only on ticketed changes, and check a sample by hand first |
| MEASURE 2.9 | Can we explain its alerts? | Partly. The first model lists unusual signals and the page reader shows the closest past edit. Neither shows the exact math. | Partly | Ask reviewers whether the reasons help |
| MEASURE 2.10 | Is privacy protected? | Accounts here are fake. Real logs would show who worked when and where. | Partly | Keep only what is needed, and delete it on a schedule |
| MEASURE 2.11 | Does it treat people fairly? | No. It flags returning volunteers far more than others. | Gap | Review false alarms by group every month |

### Manage: What do we do about the problems?

| Framework ID | Question | Answer | Status | Next step |
|---|---|---|---|---|
| MANAGE 1.1 | Should it be used at all? | Not as the main control. The page reader is worth a pilot. The change model is not, because plain rules did as well. | Done | Decide again after the 90-day trial |
| MANAGE 2.1 | Is there a simpler way? | Yes, and it comes first: tickets, rules, and signed file lists. | Done | Finish those before any pilot |
| MANAGE 2.4 | Who can turn it off, and when? | Any administrator. The conditions are listed in the oversight review. | Done | Test the switch |
| MANAGE 4.1 | What happens after it goes live? | A monitoring plan exists, but it has never been used. | Gap | Start with the silent trial |
| MANAGE 4.3 | Will mistakes be shared and learned from? | Missed attacks and false alarms are part of the lessons-learned step in the response plan. | Partly | Add a model section to the incident report |

Questions and answers are in my own words. The IDs point to the matching parts of the framework.

## Which version of the framework?

This review uses version 1.0 from January 2023, which is still the final version. On December 9, 2026, NIST released a draft replacement, the [Super Intelligence Risk Management Framework 2.0](https://www.nist.gov/itl/si-risk-management-framework), and is taking comments until February 8, 2027. NIST says it keeps the same four functions and works with version 1.0, so this review should carry over. It needs another look once the draft is final.
