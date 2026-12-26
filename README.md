# AI-Assisted Cyber Risk Management: The Vimm's Lair Supply Chain Attack

In December 2026, an attacker used an AI agent to break into Vimm's Lair, a video game archive that has been online since 1997, and swapped its downloads for malware. This project uses that attack as a case study in cyber risk management.

It answers four questions:

1. **What happened?** Which parts are confirmed, and which are only reported, assumed, or unknown?
2. **How could it have been prevented?** Which weakness did each step of the attack depend on?
3. **What should a site like this fix first?** A full risk assessment, scored and mapped to NIST standards.
4. **Can software catch this kind of attack?** Two tests of machine learning against simple rules.

> This is an independent educational case study. It is not an audit of Vimm's Lair, and nobody there has reviewed it. All monitoring data comes from a made-up site.

![The dashboard overview: 9 of 14 risks are too high today, and none are after every fix](docs/images/dashboard-overview.png)

## What I found

- **The attack started with a very old flaw.** According to [Censys](https://censys.com/blog/agentic-offensive-framework-rom-game-mod-malware/), the way in was SQL injection, which has had a known fix for decades. Malware was reaching visitors 56 minutes later.
- **The first cleanup did not hold.** The malware was removed, but not every way back in. Bad downloads returned about four and a half hours later.
- **Machine learning did not beat simple rules at judging changes.** Across 30 repeat runs, the rules scored higher in 21.
- **It did win at reading web pages.** It caught tricks nobody had written a rule for. It also missed every bad script that had a normal-looking name.
- **A better habit beat a better detector.** Making sure every change has a ticket helped more than adding the first model did.

## Read these first

1. [The one-page summary](docs/one-page-summary.md), also as a [PDF](docs/one-page-summary.pdf)
2. [What happened, and how it could have been prevented](docs/incident-investigation.md)
3. [The risk assessment](docs/grc-assessment.md)
4. [Can software catch this kind of attack?](docs/experiment-results.md)
5. [The learning guide](docs/learning-guide.md), which explains every part in plain words

<details>
<summary>All the write-ups</summary>

| Page | What it covers |
|---|---|
| [One-page summary](docs/one-page-summary.md) | The whole project on one sheet of paper |
| [Incident investigation](docs/incident-investigation.md) | Facts, timeline, how the attack worked, and what would have stopped it |
| [Risk assessment](docs/grc-assessment.md) | 14 risks, 44 controls, and 22 fixes in order |
| [Incident response plan](docs/incident-response-plan.md) | What to do next time, with a practice exercise |
| [Experiment results](docs/experiment-results.md) | How the rules and both models scored |
| [First design](docs/experiment-design.md) and [second design](docs/follow-up-design.md) | What would be measured, written before scoring |
| [AI oversight review](docs/ai-governance.md) and [model cards](docs/model-card.md) | What the models may do, and when to switch them off |
| [AWS design](docs/aws-architecture.md) | How to run it in the cloud. Nothing has been created |
| [Learning guide](docs/learning-guide.md) | Every part explained, with questions to test yourself |
| [Project plan](docs/project-plan.md) and [resource review](docs/resource-review.md) | How it started |

</details>

## Run it yourself

You need [Python](https://www.python.org/downloads/) 3.12, 3.13, or 3.14. Nothing here contacts Vimm's Lair or costs money.

**1. Get the files.** Click the green **Code** button, then **Download ZIP**, and unzip it. Or clone it with Git.

**2. Open a terminal in that folder and set it up.** This downloads about 160 MB of Python packages.

On Windows:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

On a Mac or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

**3. Start the dashboard.** It opens in your browser. Press `Ctrl+C` in the terminal to stop it.

```powershell
.venv\Scripts\python -m streamlit run app.py
```

On a Mac or Linux, use `.venv/bin/python` here and below.

### Everything else you can run

| Command | What it does | Time |
|---|---|---|
| `.venv\Scripts\python -m pytest` | Runs the automated tests | Under a minute |
| `.venv\Scripts\python -m riskcase.experiment` | Rebuilds the data and reruns the first test | About 2 minutes |
| `.venv\Scripts\python -m riskcase.follow_up` | Reruns the second test | About 1.5 minutes |
| `.venv\Scripts\python -m riskcase.report` | Rebuilds the reports, with Word and web copies in `exports/` | Seconds |
| `.venv\Scripts\python -m riskcase.figures` | Redraws the charts | Seconds |
| `.venv\Scripts\python aws/local_test.py` | Tries the AWS scripts on your own computer | Seconds |

Every random number comes from a fixed seed, so you should get the same results I did.

## How it fits together

![Public sources feed the fact list, risk registers, and scoring. A pretend site feeds the detectors, grading, and results. Both feed the dashboard and reports](docs/images/architecture.png)

| Folder | What it is |
|---|---|
| [`docs/`](docs) | The write-ups |
| [`data/`](data) | Facts about the real attack, the risk registers, and the simulated activity |
| [`riskcase/`](riskcase) | The Python code: scoring, simulation, detectors, grading, and reports |
| [`dashboard/`](dashboard) and `app.py` | The dashboard |
| [`results/`](results) | How each detector scored |
| [`aws/`](aws) | Scripts for the optional cloud version. They cannot contact AWS |
| [`tests/`](tests) | Automatic checks on the code and the data |

## Limits

- **Public sources only.** The owner has not said how the attacker got in, so the entry point rests on one company's analysis.
- **The attack is recent.** Facts are as of December 24, 2026, and may change.
- **The detection data is made up.** The site, the attacks, and the detectors all come from this project. Real scores would likely be lower.
- **Risk ratings are judgment calls.** The [learning guide](docs/learning-guide.md#the-judgment-calls) lists the ones most open to debate.
- **Nothing ran on AWS.** The scripts were only tested locally.

No live website was tested, and no malware was downloaded, run, or rebuilt.

## Sources

The facts about the attack come from [Censys](https://censys.com/blog/agentic-offensive-framework-rom-game-mod-malware/), the site owner's and moderators' posts on the [Vimm's Lair message board](https://vimm.net/bbs/?Board=1), and [StepSecurity](https://www.stepsecurity.io/blog/mops-stealer-detection-claude-developer-machines). The standards are NIST [CSF 2.0](https://www.nist.gov/cyberframework), [SP 800-30](https://csrc.nist.gov/pubs/sp/800/30/r1/final), [SP 800-53](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), [SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final), and the [AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework). All 29 sources, with dates and what each was used for, are in [`sources.csv`](data/incident/sources.csv).

**Be careful:** the links to Vimm's Lair go to its message board only. Do not download anything from the site until the owner says it is safe.

## Authorship and AI Disclosure
Project author and analyst: Jacob Borton

AI documentation assistance: Anthropic Claude

I independently conducted the research, evaluated the available evidence, developed the risk analysis, made the analytical judgments, designed the experiments, reviewed the results, and directed the overall project.

Claude was used to generate the project's written documentation, including reports, summaries, and supporting documents. I independently performed the research, cybersecurity analysis, risk assessments, experiment design, testing, evaluation of results, and overall project development. All analytical decisions and conclusions were my own.

AI-generated documentation was reviewed and incorporated as part of my work. Claude should not be considered the author of the underlying research or independent analytical conclusions.

**Author:** Jacob Borton | **AI tools:** Claude
