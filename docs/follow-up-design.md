# Second test: design

Written and committed before any of it was scored, like the [first design](experiment-design.md). The first test stays exactly as it was.

It exists because of two questions that came up after the first test:

1. The attacker used **the same malware file every time**. Would a rule for that help?
2. The attacker hid **a script inside every game page**. The first test only looks at facts about a change, such as who made it. Can a model read the page and notice?

## Part 1: the same-file rule

**The rule.** Raise an alert when identical new contents show up on three different items within 24 hours.

**The data.** The first test's 30 repeat runs, plus a contents ID for each file. Equal IDs mean identical files.

- Each attack campaign uses one file, as reported.
- Some legitimate files are shared too: about 30 percent of emulator releases are listed under more than one console, and 5 percent of page edits reuse a placeholder.
- `low_and_slow`, the patient attacker, makes every file different.

**The obvious way around it.** An attacker can change one byte in each copy, and then no two files match. The test runs again with an attacker who does that.

**Expected:** a small improvement, because the nine rules already catch most swapped files. The gain should be biggest for fakes hidden inside a real zip. It should drop to nothing when each copy is different.

## Part 2: the page reader

**The data.** Fake game pages for the same made-up site. Staff make 12 kinds of edits, and some look a little suspicious on purpose: hidden menus, embedded videos, small scripts, and tools from new vendors. Attackers use eight kinds of tampering. All of it is harmless text, and every outside address ends in `.example`.

| Month | Staff edits | Tampered pages | Job |
|---|---|---|---|
| Learn | 3,000 | 0 | The reader learns from edits that had a ticket |
| Budget | 2,400 | 8 | Sets how many alerts the reader may raise |
| Test | 2,400 | 96, 12 of each kind | Final grading |

**The three detectors**

- **Ticket check:** compare each page with the last approved version. Any change without a ticket is an alert. No page reading at all.
- **Page rules:** three checks. Code loaded from an unapproved host, a script with a long block of scrambled text, or an invisible element.
- **Page reader:** a model that breaks added code into tiny chunks and compares it with every approved edit from the past. If nothing similar has been seen, it raises a flag. It ignores the visible words on the page, because words cannot run. The technique is TF-IDF with nearest neighbors.

The reader gets the same alert budget the page rules use in the budget month, with a minimum of 1 percent.

**Two tricks were left out of the rules on purpose:** `picture_trick` and `form_swap`. That favors the reader, the same way the first test favored the rules. The point is to see whether a model can catch something nobody wrote a rule for.

**A dirty training test.** Ten tampered pages slip into what the reader learns from. This shows what happens when an old, unnoticed attack is treated as normal.

**Expected**

- The rules catch the five tricks they know and miss the other three.
- The reader catches the two tricks without a rule, and raises more false alarms on unusual but honest edits.
- Both miss `blends_in`, where the bad script sits on the site itself under a normal name.
- The ticket check catches nearly everything, `blends_in` included, with the most false alarms.
- Dirty training data makes the reader worse.

**What gets measured:** precision, recall, F1, false positives, and false negatives, on one main run and 30 repeats.

## Known sources of bias

- The same project wrote the pages, the tampering, and the detectors.
- Real pages are messier than these. A real site would raise more false alarms.
- The tampering kinds are weighted equally. In real life a few are far more common.

## Changes after the design was locked

**One bug fix, made after seeing the first run.** Checking the reader's false alarms showed that 15 of the 21 in the main run were staff edits where nothing had changed: the simulator "updated" a year to the same year. An edit that changes nothing is not a change, so the simulator now redraws until something does. No detector, threshold, or rule was touched.

The fix helps the reader, so both sets of numbers are here. The first run is also in the commit history. Averages over 30 runs:

| Detector | Precision before | Precision after | Recall before | Recall after | F1 before | F1 after |
|---|---|---|---|---|---|---|
| Ticket check | 33% | 33% | 97% | 97% | 0.49 | 0.49 |
| Page rules | 72% | 72% | 63% | 63% | 0.67 | 0.67 |
| Page reader | 75% | 79% | 82% | 88% | 0.78 | 0.83 |
| Page reader, dirty training | 67% | 71% | 58% | 64% | 0.62 | 0.67 |

The conclusion is the same either way: the reader beat the page rules in 28 of 30 runs before the fix and in all 30 after it.
