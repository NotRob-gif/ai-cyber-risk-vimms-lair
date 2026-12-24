# Data

| Folder | What it holds | Real or simulated |
|---|---|---|
| `incident/` | Sources, facts, timeline, and attack path for the real incident | Real, from public sources. Each row has a status |
| `grc/` | Risk register, control assessment, CSF profile, roadmap, AI governance review | My analysis. Progress on roadmap actions is simulated |
| `nist/` | Control and outcome lists copied from NIST | Real, published by NIST |
| `synthetic/` | Monitoring records for a made-up site | Simulated. All dates are in 2030 |

## What the statuses mean

| Status | Meaning |
|---|---|
| Confirmed | The site owner said it, Censys observed it directly, or two sources support it independently |
| Reported | One source says so, or it comes from the attacker's own files, which Censys read but did not check against the victims' systems |
| Assumption | My reading of the reported facts. It may be wrong |
| Hypothetical | Made up for the exercise |
| Unknown | Nobody has published an answer |
| Simulated | Measured in this project on synthetic data |

## NIST lists

Extracted from the machine-readable catalogs NIST publishes at [usnistgov/oscal-content](https://github.com/usnistgov/oscal-content), both last modified October 22, 2026:

- `sp800-53-controls.csv`: SP 800-53 Rev. 5, Release 5.2.0. 1,014 active controls and enhancements.
- `csf-2.0-subcategories.csv`: CSF 2.0. 106 subcategories.

`ai-rmf-1.0-ids.csv` holds the 72 subcategory IDs of the [AI Risk Management Framework 1.0](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/), IDs only.

The tests compare every control and subcategory used in this project with these lists.

## Synthetic records

`python -m riskcase.experiment` rebuilds these files exactly. The columns are explained in [experiment-design.md](../docs/experiment-design.md).
