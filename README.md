# AI-Assisted Cyber Risk Management: The Vimm's Lair Supply Chain Attack

In December 2026, an attacker used an AI agent to break into Vimm's Lair, a video game archive that has been online since 1997, and swapped its downloads for malware. This project uses that attack as a case study in cyber risk management.

It answers four questions:

1. **What happened?** Which parts are confirmed, and which are only reported, assumed, or unknown?
2. **How could it have been prevented?** Which weakness did each step of the attack depend on?
3. **What should a site like this fix first?** A full risk assessment, scored and mapped to NIST standards.
4. **Can software catch this kind of attack?** A test of simple rules against a machine learning model.

> This is an independent educational case study. It is not an audit of Vimm's Lair, and nobody there has reviewed it. The monitoring data comes from a made-up site and is simulated.

**This project is still being built.** Finished parts are linked below.

## The short version

- **The attack started with a very old flaw.** According to [Censys](https://censys.com/blog/agentic-offensive-framework-rom-game-mod-malware/), the way in was SQL injection, which has had a known fix for decades. Malware was reaching visitors 56 minutes later.
- **The first cleanup did not hold.** The malware was removed, but not every way back in. Bad downloads returned about four and a half hours later.
- **Simple rules slightly beat machine learning at judging changes.** Across 30 repeat runs, the rules scored higher in 21.
- **Machine learning won at reading web pages.** It caught tricks nobody had written a rule for, and completely missed one that looked normal.
- **A better habit beat a better detector.** Making sure every change has a ticket helped more than adding the first model did.

## Read these first

1. [What happened, and how it could have been prevented](docs/incident-investigation.md)
2. [The risk assessment](docs/grc-assessment.md). The first page is the summary, and the rest is the backup for it
3. [Can software catch this kind of attack?](docs/experiment-results.md) The results of both detection tests
4. [The incident response plan](docs/incident-response-plan.md)

## What's in here

| Folder | What it is |
|---|---|
| [`docs/`](docs) | The write-ups. Start here |
| [`data/`](data) | Facts about the real attack, the risk register, and the simulated activity |
| [`results/`](results) | How each detection method scored |
| [`riskcase/`](riskcase) | The Python code |
| [`tests/`](tests) | Automatic checks that the code and data are right |

## Made by

Jacob Borton
