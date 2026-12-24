# Project plan

**AI-Assisted Cyber Risk Management: The Vimm's Lair Supply Chain Attack**

Written December 24, 2026, before any code or results existed.

## What this project is

In December 2026 an attacker used an AI agent to swap downloads on Vimm's Lair, a video game archive, for Windows malware. This project uses that incident as a case study for the work a governance, risk, and compliance (GRC) analyst does: sort out what is actually known, rate the risks, map them to controls, plan the fixes, and check whether a detection tool is worth relying on.

It is an independent educational case study. It is not an audit of Vimm's Lair, and nobody at Vimm's Lair, Censys, or NIST has reviewed or approved it.

## Questions it answers

1. What happened, and which parts are confirmed, reported by one source, assumed, or made up for the exercise?
2. Which risks matter most to a download platform, and which controls address them?
3. Can simple monitoring catch this kind of change, and does a machine learning model do better than plain rules?
4. What would it take to run the model on AWS?
5. What oversight does the model need before anyone relies on it?

## Rules for the work

- Read public sources only. No scanning, probing, or testing of any live site.
- Never download, run, or rebuild real malware.
- No paid cloud resources. The AWS part is a design plus scripts that are tested locally.
- All monitoring data is synthetic and labeled that way. Simulated records are dated 2030 so they cannot be mistaken for real logs.
- Existing projects are read, not changed.

## Phases

| Phase | Output |
|---|---|
| 1. Review existing work | [Resource review](resource-review.md) |
| 2. Investigate the incident | [Incident investigation](incident-investigation.md), fact and source registers in `data/incident/` |
| 3. Lock the experiment design | [Experiment design](experiment-design.md), committed before any test data is scored |
| 4. GRC assessment | Risk register, control mappings, response plan, and roadmap in `data/grc/` and `docs/` |
| 5. Detection experiment | Python package `riskcase/`, results in `results/` |
| 6. AI governance | [AI governance review](ai-governance.md) and [model card](model-card.md) |
| 7. AWS design | [AWS architecture](aws-architecture.md), scripts in `aws/` |
| 8. Dashboard | Streamlit app in `dashboard/` |
| 9. Learning guide | [Learning guide](learning-guide.md) |
| 10. Verification | Automated tests, a clean install, and a source check |

## Definition of done

- A new user can install and run everything from the README.
- One command rebuilds the data and results from fixed seeds.
- Every statement about the real incident points to a source and carries a status.
- Every NIST ID used exists in NIST's own published catalog.
- The model results are reported as they came out, including where the model loses.
