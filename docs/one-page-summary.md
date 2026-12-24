# The Vimm's Lair attack: cyber risk on one page

> Educational case study from public sources, as of December 24, 2026. This is not an audit of Vimm's Lair. [Get this page as a PDF](one-page-summary.pdf).

**Bottom line:** a download site attacked this way carries **9 risks that are too high to accept.** The 22 fixes in the full plan bring all 14 risks down to Moderate or Low.

## What happened

- On December 21, 2026, an attacker directing an AI agent broke in. Censys reports that the way in was SQL injection.
- Malware was reaching visitors **56 minutes** later.
- The first cleanup missed other ways back in. Bad downloads returned **4 hours 26 minutes** later.
- Visitors were at risk for **25 hours 15 minutes**.

## The risks

| Risk level | Before any fix | After every fix |
|---|---|---|
| Very High | 4 | 0 |
| High | 5 | 0 |
| Moderate | 5 | 8 |
| Low | 0 | 6 |

## What to fix first

1. **First 72 hours:** rebuild the servers, reset every admin login, and check every file.
2. **30 days:** fix the injection flaws and give the website a limited database account.
3. **30 days:** check served files against a signed list, from a separate server.
4. **30 days:** require a ticket for every change.

## Decisions needed

- Agree that no High or Very High risk is acceptable.
- Keep downloads off until the all-clear checklist is done.
- Fund a second administrator and an outside security test.

## Can software catch this?

| Detector | Attacks caught | Alerts that were real |
|---|---|---|
| Plain rules, watching changes to files and links | 87% | 33% |
| Machine learning, watching the same changes | 81% | 31% |
| Plain rules, reading page code | 63% | 72% |
| Machine learning, reading page code | 88% | 79% |

Averages over 30 runs on simulated data. Start with rules and tickets. Try machine learning on page code only, with a person checking every alert.

## Limits

This uses public sources only. The owner has not said how the attacker got in, so that part rests on Censys. The detection data is simulated, and nothing was tested on a real site.

**Methods:** NIST SP 800-30, SP 800-53, SP 800-61 Rev. 3, CSF 2.0, and AI RMF 1.0. The [full assessment](grc-assessment.md) has the details.

Made by Jacob Borton with assistance from Claude.
