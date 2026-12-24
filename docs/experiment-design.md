# Experiment design

This page was written and committed before any test data was scored. It says what will be measured and how, so the results cannot be quietly tuned afterward. Anything changed later is listed at the bottom with the reason.

## The question

A game download site wants to know when a file, link, or page has been tampered with. Does a machine learning model do a better job than a short list of rules?

## What one record is

One row is one change to one item: which item changed, what changed, how busy the item was, and what the account that made the change looked like. The site is made up, every host name ends in `.example`, and all dates are in 2030.

| What the project asked for | Columns that cover it |
|---|---|
| File metadata | `item_type`, `file_ext`, `detected_type`, `size_mb`, `previous_size_mb` |
| File integrity changes | `hash_changed`, `has_ticket` |
| Download URL changes | `url_changed`, `url_host` |
| Download volume | `downloads_last_hour`, `downloads_typical_hour` |
| Administrative account activity | `actor`, `actor_role`, `days_since_last_login`, `failed_logins_24h`, `new_location`, `changes_last_hour`, `timestamp` |
| Unexpected executable files | `detected_type` compared with `item_type` and `file_ext` |

Three more columns (`is_attack`, `scenario`, `campaign_id`) are the answer key. They are only used for grading. A test checks that neither detector ever receives them.

## Four separate datasets

Each one comes from its own random stream and its own time period.

| Dataset | Period | Normal records | Attacks mixed in | Job |
|---|---|---|---|---|
| Train | Jan and Feb 2030 | 20,000 | 3 random campaigns, unlabeled | The model learns what is common |
| Validation | Mar 2030 | 10,000 | 2 random campaigns, unlabeled | Sets how many alerts the model may raise |
| Test | Apr 2030 | 10,000 | 14 campaigns, 2 of each kind | Final grading |
| Drift | Dec 2030 | 10,000 | 14 campaigns, 2 of each kind | Same staff, busy holiday month and a hosting move |

Training data has a few unlabeled attacks in it on purpose. Real logs are never guaranteed to be clean.

## Normal activity that looks suspicious

An easy test would make every normal record boring. These are the legitimate activities that should cause false alarms:

- **Bulk maintenance:** staff re-upload hundreds of files in an hour.
- **Mirror moves:** links change to a new server. One time in five, the approved list has not been updated yet.
- **Emulator releases:** real programs that are supposed to be programs.
- **Popular items:** downloads jump 8 to 60 times after a streamer mentions a game.
- **Returning volunteers:** real people come back after months, often from a new place.
- **Urgent fixes:** staff skip the ticket, often late at night.
- **Server upkeep:** admins change server files, and some of those are real scripts.

On top of that, 8 percent of all legitimate changes have no ticket, because real teams forget.

## Attack scenarios

| Scenario | What the monitoring tool sees | Basis |
|---|---|---|
| `archive_swap` | Game files become a program of about 15 MB | Reported: 59 archives at Vimm's Lair |
| `link_redirect` | Download links change, half the time to an outside host | Reported: 72 of 83 emulator icons at Vimm's Lair |
| `mass_injection` | The same small change on thousands of pages | Reported: 129,444 pages at Vimm's Lair |
| `account_takeover` | A long-unused account logs in and changes files | Reported: two dormant accounts at Vimm's Lair |
| `server_file_drop` | A program appears on a download server | Reported: two Vimm's Lair download servers |
| `installer_swap` | A real installer is replaced by a bad one | Reported: 508 programs at MyRealGames |
| `low_and_slow` | A patient attacker copies normal behavior for weeks | Hypothetical, added to see where both detectors fail |

The scenarios copy the pattern of what was reported. The exact numbers inside them are assumptions.

## The two detectors

Both read the same 13 signals.

**Rules.** Nine checks. A high rule is worth 2 points and a medium rule 1. A record raises an alert at 2 points.

| Rule | Level | Fires when |
|---|---|---|
| R1 Program where none belongs | High | The content is a program or script, and the item is not an emulator labeled `.exe` |
| R2 Link points to an unapproved host | High | The link changed to a host that is not on the approved list |
| R3 Change has no approved ticket | Medium | The file or link changed and no ticket matches |
| R4 Dormant account made a change | Medium | 90 or more days since the last login |
| R5 Risky login | Medium | New location, or 5 or more failed logins in 24 hours |
| R6 Burst of changes | Medium | More than 100 changes by one account in an hour |
| R7 File size jumped | Medium | More than 1.5 times bigger or smaller |
| R8 Download spike | Medium | More than 10 times a typical hour |
| R9 Change made off hours | Medium | Between midnight and 6 AM |

**Isolation Forest.** 200 trees, 256 records per tree, trained on the training set with no labels. It gives every record a score for how unusual it is.

**Making it a fair fight.** The model needs a cutoff. It is set on the validation set so that the model flags the same share of records as the rules do there. Both detectors then cost the team the same amount of review time. No labels are used to set it.

A third option, **either one**, raises an alert when the rules or the model do.

## What gets measured

1. **Main comparison** on the test set: precision, recall, F1, false positives, false negatives, and a confusion matrix for each detector, with 95 percent ranges.
2. **By scenario:** how much of each kind of attack was caught, and how fast each campaign was first noticed.
3. **Repeats:** the whole experiment again with 30 other seeds, to see how much of the result is luck. This is the number to trust over any single run.
4. **Drift:** the same trained model and rules on the holiday month.
5. **Reliable tickets:** ten of those runs again with 80, 92, 97, and 99.5 percent of legitimate changes having a ticket, once with R3 as a medium rule and once as a high rule. This asks whether a better process beats a better detector.
6. **Rare attacks:** what precision would be if attacks were as rare as they are in real life.

## What should happen, written before running it

- The rules should win on the patterns they were written for.
- Both should miss most of `low_and_slow`.
- `installer_swap` should be a weak spot for the rules, because a program is allowed there.
- Drift should raise false alarms for both.
- Precision should fall sharply when attacks are rare.

## Known sources of bias

- **The same project wrote the attacks and the rules.** The rules know what these attacks look like, which favors them. Real attackers do not read the rulebook first, or they do and work around it.
- **Hindsight.** The rules were written after the incident was public.
- **Made-up rates.** Nobody outside knows how often a real site changes files or skips tickets.
- **Too many attacks.** About 3 percent of test records are attacks. In real logs it would be far lower, which is why measurement 6 exists.
- **Big campaigns dominate.** One 60-record campaign counts more than a 2-record one, so results are also given per campaign.
- **No smart evasion.** Apart from `low_and_slow`, the attacker does not adapt to the monitoring.

## Changes after the design was locked

No detector, threshold, or dataset changed. Two numbers were added to the summary after the first run: the range of the F1 gap across runs, and how many extra attacks and false alarms the model adds on top of the rules.

A [second test](follow-up-design.md) was added later. It has its own design page and does not change this one.
