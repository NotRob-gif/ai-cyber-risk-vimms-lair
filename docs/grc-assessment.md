# Cyber Risk Assessment: Download Site Supply Chain Attack

> Independent educational case study based on public reports about Vimm's Lair, as of December 24, 2026. This is not an audit, and nobody at Vimm's Lair has reviewed it.

Prepared by Jacob Borton

## 1. Executive summary

**Bottom line.** A download site attacked this way carries 9 risks above what a business should accept: 4 Very High and 5 High. The 22 actions in this plan bring all 14 risks down to Moderate or Low.

**What happened.** On December 21, 2026, an attacker directing an AI agent broke into Vimm's Lair and made its downloads serve malware. Bad files were reaching visitors 56 minutes after the break-in. The first cleanup did not hold, and they returned 4 hours 26 minutes later.

**What to fix first.**

- **Close the way in.** Fix the injection flaws and give the website a limited database account (A-06, A-07).
- **Make swapped files impossible to miss.** Keep a signed list of approved files and check it from a separate server (A-10, A-11).
- **Do not reopen early.** Rebuild, reset every privileged login, and check every file first (A-02, A-03, A-04).

**Decisions needed from leadership.**

- Approve the risk appetite in section 4: nothing High or Very High is acceptable.
- Agree that downloads stay off until the all-clear checklist in the response plan is complete.
- Fund a second administrator and one independent security test.

## 2. Scope and evidence

**What was assessed.** A download site modeled on the public reports about Vimm's Lair: its website, database, download servers, staff accounts, and the visitors who trust it.

**What was not.** Nobody outside can see the real site's internal controls. Where the public record is silent, this report says so instead of guessing. Whether the site's content is lawful to share is out of scope.

Every fact carries a status:

| Status | Meaning |
|---|---|
| Confirmed | The owner said it, Censys observed it directly, or two sources support it independently |
| Reported | One source says so, or it comes from the attacker's own files |
| Assumption | A reading of the reported facts that may be wrong |
| Hypothetical | Made up for the exercise |
| Unknown | Nobody has published an answer |
| Simulated | Measured in this project on synthetic data |

## 3. Incident timeline

| When (UTC) | What happened | Status | Sources |
|---|---|---|---|
| Oct 23 | A server later used to control the malware is already online. | Confirmed | S01 |
| Dec 20, 20:38 | First recorded break-in of the campaign, at a different company. | Reported | S01 |
| Dec 21, 13:56 | Malware is served from the first download site, MyRealGames. | Reported | S01 |
| Dec 21, 19:19 | The attacker gains database administrator rights at Vimm's Lair through SQL injection. | Reported | S01, S06 |
| Dec 21, 20:15 | 59 game archives are replaced. Visitors start receiving malware. | Reported | S01, S06 |
| Dec 21, 20:38 | Web shells are placed on two download servers. The second is in place by 20:54. | Reported | S01 |
| about Dec 21, 21:00 | Users complain about an unexpected .exe on the message board. | Reported | S10 |
| Dec 21, 22:30 | The owner posts that he removed the bad download code and turned off ROM uploads. | Confirmed | S02, S08 |
| Dec 21, 22:41 | The attacker loses the download servers but still has database access. | Reported | S01 |
| Dec 22, 01:50 | A script is added to all 129,444 game pages. | Reported | S01, S06 |
| Dec 22, 02:08 | Ways back in are set up until 02:54: an admin account, two dormant accounts, a database login, restore triggers, and a watchdog. | Reported | S01 |
| Dec 22, 03:07 | Malware is served again, now named after the requested game with a .zip ending. | Reported | S01, S06 |
| Dec 22, 06:15 | Downloads are turned off. | Reported | S04, S10 |
| Dec 22, 08:51 | The attacker's watchdog reports repeated failures. | Reported | S01 |
| Dec 22, 10:06 | A volunteer moderator posts a warning with cleanup advice. | Confirmed | S04, S08 |
| Dec 22, 10:36 | Censys finds the attacker's working files open on the internet. | Confirmed | S01 |
| Dec 22, 10:53 | Last entry in the attacker's files. | Reported | S01 |
| Dec 22, 19:17 | The moderator warns that bad download buttons are back. | Confirmed | S05, S08 |
| Dec 22, 21:30 | End of the risk window the moderator later gave. | Reported | S06 |
| Dec 23, 02:00 | Censys publishes its findings. | Confirmed | S01 |
| Dec 23, 07:57 | The moderator widens the risk window and tells anyone who ran a file to reinstall Windows. | Confirmed | S06, S08 |
| Dec 23, 21:55 | The moderator says the flaws are believed fixed. | Confirmed | S07, S08 |
| Dec 24, 04:14 | The owner posts his first full statement. Downloads stay off while hardening continues. | Confirmed | S03, S08 |

**How long things took**

| Measure | Time |
|---|---|
| Database rights to first bad download | 56 minutes |
| First wave of bad downloads | 2 hours 26 minutes |
| First cleanup until bad downloads returned | 4 hours 26 minutes |
| Second wave until downloads were turned off | 3 hours 8 minutes |
| Whole risk window for visitors | 25 hours 15 minutes |
| First bad download to the owner's full statement | 55 hours 59 minutes |

The owner wrote that the first wave lasted about an hour. Censys and a moderator put it at 2 hours 26 minutes. This report uses the longer figure.

## 4. How risks were rated

Ratings follow [NIST SP 800-30 Rev. 1](https://csrc.nist.gov/pubs/sp/800/30/r1/final).

1. **Will it start, and will it do harm?** Each gets a rating from Very Low to Very High. NIST Table G-5 combines the two into one likelihood.
2. **How bad would it be?** That is the impact, on the same scale.
3. **NIST Table I-2 combines likelihood and impact** into the risk level.

**Inherent risk** gives no credit to any control. **Residual risk** is what should be left once the linked actions are finished and working. Controls rarely change whether someone attacks, so for attacker risks the chance of an attack starting stays the same. Only the chance of harm and the impact come down.

The score (likelihood times impact, 1 to 25) only sorts risks inside a level. The level is what decisions use.

**NIST Table I-2: risk level**

| Likelihood | Very Low impact | Low impact | Moderate impact | High impact | Very High impact |
|---|---|---|---|---|---|
| Very High | Very Low | Low | Moderate | High | Very High |
| High | Very Low | Low | Moderate | High | Very High |
| Moderate | Very Low | Low | Moderate | Moderate | High |
| Low | Very Low | Low | Low | Low | Moderate |
| Very Low | Very Low | Very Low | Very Low | Low | Low |

**Proposed risk appetite**

| Level | Decision |
|---|---|
| Very High | Not acceptable. Act now. |
| High | Not acceptable. Fix within 30 days. |
| Moderate | Acceptable for now with an owner, a plan, and a review every 90 days. |
| Low | Acceptable. Review once a year. |
| Very Low | Acceptable. |

## 5. Risk register

Before treatment: 4 Very High, 5 High, 5 Moderate. After treatment: 8 Moderate, 6 Low.

| ID | Risk | Inherent | Score | Residual | Score after | Owner |
|---|---|---|---|---|---|---|
| R-01 | Tampered downloads reach visitors | Very High | 25 | Moderate | 12 | Platform owner |
| R-02 | Injection flaw hands over the database | Very High | 25 | Low | 6 | Developer |
| R-06 | Visitors lose accounts or control of their PC | Very High | 25 | Moderate | 12 | Platform owner |
| R-03 | Upload handling runs attacker code | Very High | 20 | Moderate | 9 | Developer |
| R-04 | Attacker survives the cleanup | High | 20 | Moderate | 9 | Administrator |
| R-05 | Tampering goes unnoticed | High | 20 | Moderate | 9 | Administrator |
| R-09 | Long outage | High | 20 | Moderate | 9 | Administrator |
| R-10 | Attacks move faster than people | High | 20 | Moderate | 12 | Administrator |
| R-07 | One person holds all the access | High | 16 | Low | 6 | Platform owner |
| R-08 | Wrong or fake information spreads | Moderate | 12 | Low | 6 | Platform owner |
| R-11 | Account data is exposed | Moderate | 12 | Low | 6 | Administrator |
| R-12 | A weak add-on opens the door | Moderate | 12 | Moderate | 9 | Administrator |
| R-13 | The detection model is trusted too much | Moderate | 12 | Low | 6 | Security analyst |
| R-14 | Legal and reporting duties are missed | Moderate | 12 | Low | 6 | Platform owner |

Details for each risk are in Appendix A.

## 6. Control assessment

### NIST Cybersecurity Framework 2.0

Each outcome is rated from 0 (not in place) to 3 (in place and tested). Current ratings lean on assumptions, because most controls cannot be seen from outside.

| Function | Outcomes | Average today | Average target |
|---|---|---|---|
| Govern | 7 | 0.4 | 2.1 |
| Identify | 9 | 0.2 | 2.6 |
| Protect | 13 | 0.5 | 2.8 |
| Detect | 6 | 0.3 | 2.8 |
| Respond | 8 | 0.9 | 2.8 |
| Recover | 5 | 0.4 | 3.0 |

The full profile is in Appendix C.

### NIST SP 800-53 Rev. 5

Of 44 controls reviewed, public evidence points to a gap in 25, shows 3 partly working, and says nothing about 16. "Not known" is a real answer: it is the list of questions an auditor would ask first.

The full list is in Appendix B.

## 7. Remediation roadmap

Actions are grouped by deadline, then sorted by the worst risk they reduce and the least effort. Progress shown here is simulated.

### First 72 hours

| ID | Action | Effort | Owner | Risks | Done when | Status |
|---|---|---|---|---|---|---|
| A-01 | Turn downloads off and save the evidence | Small | Platform owner | R-01, R-06 | No downloads are served, and copies of logs and systems are stored offline | Done |
| A-05 | Set up one official status page | Small | Platform owner | R-06, R-08 | The first notice goes out within 4 hours of a confirmed incident | Done |
| A-04 | Check every file and link before reopening | Large | Administrator | R-01 | All served files match a trusted list, or stay offline | Not started |
| A-03 | Reset every privileged login and remove every way back in | Medium | Administrator | R-04, R-11 | Each remaining privileged account has a named owner | In progress |
| A-02 | Rebuild servers from known-good copies | Large | Administrator | R-04, R-09 | Every server was reinstalled, and no old web file was copied back unchecked | In progress |

### 30 days

| ID | Action | Effort | Owner | Risks | Done when | Status |
|---|---|---|---|---|---|---|
| A-12 | Require a ticket for every change and two people for bulk changes | Small | Platform owner | R-01, R-05 | At least 99 percent of changes match a ticket | Not started |
| A-13 | Add a content security policy | Small | Developer | R-01 | An unapproved test script does not run on a game page | Not started |
| A-06 | Fix the injection flaws in the admin code | Medium | Developer | R-02 | No query is built from input, confirmed by a code search and a retest | In progress |
| A-07 | Give the website a limited database account | Medium | Administrator | R-02, R-11 | The website account cannot create logins, triggers, or administrators | Not started |
| A-09 | Isolate upload handling | Medium | Developer | R-03 | A harmless test script cannot run after upload | Not started |
| A-10 | Publish a signed list of approved files | Medium | Administrator | R-01, R-06 | A file that is not on the list is not served | Not started |
| A-11 | Check files and links from a separate server | Medium | Administrator | R-01, R-03, R-05, R-10 | A test change is flagged within 15 minutes | Not started |
| A-08 | Require multi-factor sign-in and disable unused accounts | Small | Administrator | R-04 | Every staff account uses a second factor, and none has been idle for 90 days | Not started |

### 90 days

| ID | Action | Effort | Owner | Risks | Done when | Status |
|---|---|---|---|---|---|---|
| A-19 | Adopt the incident response plan and rehearse it | Small | Platform owner | R-04, R-06, R-07, R-08, R-14 | Two exercises a year, with findings tracked to completion | Not started |
| A-15 | Turn downloads off automatically on a high alert | Medium | Developer | R-05, R-06, R-10 | Downloads stop within 5 minutes of a high rule firing | Not started |
| A-18 | Train a second administrator and share on-call duty | Small | Platform owner | R-07 | Someone who can turn downloads off is reachable at all hours | Not started |
| A-14 | Send logs to a separate system and alert on account changes | Medium | Administrator | R-04, R-05 | Creating a test administrator raises an alert | Not started |
| A-17 | Keep offline backups and practice restoring them | Medium | Administrator | R-09 | A full restore was completed in the last 90 days | Not started |
| A-20 | List the personal data held and plan for notices | Small | Platform owner | R-11, R-14 | Each data field has a reason, and notice deadlines are written down | Not started |
| A-16 | Track and patch every component | Medium | Administrator | R-12 | Critical patches are applied within 7 days | Not started |

### 180 days

| ID | Action | Effort | Owner | Risks | Done when | Status |
|---|---|---|---|---|---|---|
| A-21 | Get an independent security test | Large | Platform owner | R-02, R-10, R-12 | No high findings remain open | Not started |
| A-22 | Pilot the anomaly model as a second line | Medium | Security analyst | R-05, R-13 | It catches something the rules missed, at a workload the team accepts | Not started |

A risk only moves to its residual level when every linked action is done. Right now that is 0 of 14.

## 8. Can monitoring catch this?

A simulated site was used to compare nine plain rules with a machine learning model (Isolation Forest). Averages over 30 runs:

| Detector | Alerts that were real | Attack records caught | F1 | Alerts per day |
|---|---|---|---|---|
| Rules | 33% | 87% | 0.47 | 29 |
| Isolation Forest | 31% | 81% | 0.45 | 29 |

- The rules scored higher in 21 of 30 runs, by a small margin.
- Reliable change tickets helped more. When 99.5 percent of real changes had a ticket, a stricter rule caught 95% of attack records instead of 87%, with the same 28 alerts a day.
- A second model that reads the code added to web pages did better. It caught 88% of tampered pages, against 63% for page rules, but it missed every script stored on the site under a normal name.
- Recommendation: start with rules, tickets, and outside file checks. Pilot the models later, as a second line only.

These numbers come from synthetic data and show what is possible, not what a real site would get.

## 9. Limits of this assessment

- It uses public sources only. The owner has not said how the attacker got in, so the entry point rests on one company's analysis.
- Many numbers come from the attacker's own files, which Censys read but did not check against the victims' systems.
- Ratings are judgment calls. Another analyst could reasonably move some of them one step up or down.
- Residual ratings assume every action is finished and works. That has to be tested, not trusted.
- The incident was still unfolding on December 24, 2026. New facts may change this report.

## Appendix A. Risk details

### R-01 Tampered downloads reach visitors

If an attacker can change files or links, then visitors download malware from a site they trust.

- **Weakness:** Served files and links are not checked against an independent approved list.
- **Evidence:** Confirmed (F01, F08, F25)
- **Inherent: Very High.** Starts: Very High. Does harm: Very High. Impact: Very High. It already happened, and the same attacker kept trying to get back in. Everyone who downloads is exposed.
- **Residual: Moderate.** Starts: Very High. Does harm: Low. Impact: High. A signed list and outside checks stop most swaps and catch the rest within minutes. A few visitors could still be hit before the alert.
- **Response:** Mitigate. Owner: Platform owner
- **Actions:** A-01 Turn downloads off and save the evidence; A-04 Check every file and link before reopening; A-10 Publish a signed list of approved files; A-11 Check files and links from a separate server; A-12 Require a ticket for every change and two people for bulk changes; A-13 Add a content security policy
- **Controls:** SI-7, SI-7(1), SI-7(6), CM-3, CM-5, CM-14, SC-18, SR-4. CSF: PR.DS-01, ID.RA-07, ID.RA-09, DE.CM-09
- **Warning sign to track:** Files or links that do not match the approved list

### R-02 Injection flaw hands over the database

If input is mixed into database commands, then one request can hand over the whole database.

- **Weakness:** Admin code builds queries from input, and the site's database account has full rights.
- **Evidence:** Reported (F06)
- **Inherent: Very High.** Starts: Very High. Does harm: High. Impact: Very High. This was the reported way in. Automated tools look for this flaw on every site they can reach.
- **Residual: Low.** Starts: Very High. Does harm: Very Low. Impact: Moderate. Parameterized queries remove this type of flaw. A limited database account caps the damage if one is missed.
- **Response:** Mitigate. Owner: Developer
- **Actions:** A-06 Fix the injection flaws in the admin code; A-07 Give the website a limited database account; A-21 Get an independent security test
- **Controls:** SI-10, SA-11, RA-5, AC-6, SC-7. CSF: PR.PS-06, ID.RA-01, PR.AA-05
- **Warning sign to track:** Open high findings from code review or testing

### R-06 Visitors lose accounts or control of their PC

If a visitor runs a tampered file, then an attacker can control their PC and may take their passwords.

- **Weakness:** Visitors cannot check a file independently, and the malware tells Defender to ignore it.
- **Evidence:** Reported (F14, F16, F17)
- **Inherent: Very High.** Starts: High. Does harm: Very High. Impact: Very High. The malware gives remote control. How many people ran it is unknown.
- **Residual: Moderate.** Starts: High. Does harm: Low. Impact: High. Fewer bad files get out and warnings go out faster. Anyone who still runs one is hurt just as badly, so impact stays High.
- **Response:** Mitigate. Owner: Platform owner
- **Actions:** A-01 Turn downloads off and save the evidence; A-05 Set up one official status page; A-10 Publish a signed list of approved files; A-15 Turn downloads off automatically on a high alert; A-19 Adopt the incident response plan and rehearse it
- **Controls:** SI-3, SI-7(12), SI-7(15), IR-6. CSF: RS.CO-02, RS.CO-03, GV.OC-02
- **Warning sign to track:** Reports of unexpected file types from visitors

### R-03 Upload handling runs attacker code

If uploads are processed on the servers that hand out files, then a bad upload can take those servers over.

- **Weakness:** Input reaches a command line, and upload folders can run code.
- **Evidence:** Reported (F07)
- **Inherent: Very High.** Starts: High. Does harm: High. Impact: Very High. This was the reported way onto both download servers.
- **Residual: Moderate.** Starts: High. Does harm: Low. Impact: Moderate. An isolated worker with fixed commands blocks the known method. Unpacking files from strangers always carries some risk.
- **Response:** Mitigate. Owner: Developer
- **Actions:** A-09 Isolate upload handling; A-11 Check files and links from a separate server
- **Controls:** SI-10, SI-3, SI-7, CM-7, SC-39. CSF: PR.PS-01, PR.PS-05, PR.IR-01
- **Warning sign to track:** New programs or scripts in upload folders

### R-04 Attacker survives the cleanup

If the cleanup removes the malware but not every way back in, then the attack starts again.

- **Weakness:** Unused accounts stay active, and nobody reviews new logins or database triggers.
- **Evidence:** Confirmed (F10, F11)
- **Inherent: High.** Starts: Very High. Does harm: High. Impact: High. The bad downloads came back after the first fix.
- **Residual: Moderate.** Starts: Very High. Does harm: Low. Impact: Moderate. Rebuilding and resetting every login removes most ways back in, and new ones raise an alert.
- **Response:** Mitigate. Owner: Administrator
- **Actions:** A-02 Rebuild servers from known-good copies; A-03 Reset every privileged login and remove every way back in; A-08 Require multi-factor sign-in and disable unused accounts; A-14 Send logs to a separate system and alert on account changes; A-19 Adopt the incident response plan and rehearse it
- **Controls:** AC-2, AC-2(3), IA-2(1), SI-2(7), IR-4, CP-10. CSF: RS.MI-02, RS.AN-03, RC.RP-05, PR.AA-01
- **Warning sign to track:** Privileged accounts, logins, or triggers nobody can explain

### R-05 Tampering goes unnoticed

If nobody is watching for changes, then malware stays up until visitors complain.

- **Weakness:** Files, links, pages, and admin activity are not monitored independently.
- **Evidence:** Assumption (F23, F25)
- **Inherent: High.** Starts: Very High. Does harm: High. Impact: High. Users appear to have noticed first, about 45 minutes after the first bad file.
- **Residual: Moderate.** Starts: Very High. Does harm: Low. Impact: Moderate. Outside checks and account alerts cut the time to notice to minutes. A patient attacker could still slip through.
- **Response:** Mitigate. Owner: Administrator
- **Actions:** A-11 Check files and links from a separate server; A-12 Require a ticket for every change and two people for bulk changes; A-14 Send logs to a separate system and alert on account changes; A-15 Turn downloads off automatically on a high alert; A-22 Pilot the anomaly model as a second line
- **Controls:** SI-4, SI-7(1), AU-6, AU-9, AU-12, CA-7, CM-3. CSF: DE.CM-01, DE.CM-03, DE.CM-09, DE.AE-02, PR.PS-04
- **Warning sign to track:** Minutes from a change to the first alert

### R-09 Long outage

If downloads stay off while the site is rebuilt, then visitors leave and income stops.

- **Weakness:** Recovery starts from scratch, with no rehearsed restore.
- **Evidence:** Confirmed (F11, F20)
- **Inherent: High.** Starts: High. Does harm: Very High. Impact: High. Downloads were still off more than two days after the attack.
- **Residual: Moderate.** Starts: High. Does harm: Moderate. Impact: Moderate. Tested backups turn a rebuild of days into one of hours.
- **Response:** Mitigate. Owner: Administrator
- **Actions:** A-02 Rebuild servers from known-good copies; A-17 Keep offline backups and practice restoring them
- **Controls:** CP-2, CP-4, CP-9, CP-10. CSF: PR.DS-11, PR.IR-03, RC.RP-02, RC.RP-03
- **Warning sign to track:** Days since the last successful restore test

### R-10 Attacks move faster than people

If attackers use AI agents, then damage is done before a person can respond.

- **Weakness:** Containment depends on a person seeing the problem and acting.
- **Evidence:** Reported (F03, F04)
- **Inherent: High.** Starts: Very High. Does harm: High. Impact: High. Malware was being served 56 minutes after the attacker gained database rights.
- **Residual: Moderate.** Starts: Very High. Does harm: Moderate. Impact: Moderate. Automatic shutoff handles the obvious cases. Attackers will keep getting faster.
- **Response:** Mitigate. Owner: Administrator
- **Actions:** A-11 Check files and links from a separate server; A-15 Turn downloads off automatically on a high alert; A-21 Get an independent security test
- **Controls:** IR-4(1), SI-4, SC-7, RA-3. CSF: RS.MI-01, DE.AE-06, ID.RA-02
- **Warning sign to track:** Minutes from the first high alert to downloads being off

### R-07 One person holds all the access

If the only person with server access is asleep or away, then nobody can stop an attack.

- **Weakness:** There is one administrator, no backup, and no on-call plan.
- **Evidence:** Assumption (F22, F24)
- **Inherent: High.** Starts: High. Does harm: High. Impact: High. The moderator who warned the public says he has no access to the server.
- **Residual: Low.** Starts: Low. Does harm: Moderate. Impact: Moderate. A second administrator makes the gap rare. One trained backup is still a small bench.
- **Response:** Mitigate. Owner: Platform owner
- **Actions:** A-18 Train a second administrator and share on-call duty; A-19 Adopt the incident response plan and rehearse it
- **Controls:** AC-5, CP-2, IR-2, IR-8. CSF: GV.RR-02, GV.RR-03, PR.AT-02
- **Warning sign to track:** Hours with nobody available who can turn downloads off

### R-08 Wrong or fake information spreads

If there is no official place for updates, then visitors follow rumors or an impostor.

- **Weakness:** Updates came from volunteers, and one account name was mistaken for the owner.
- **Evidence:** Reported (F12, F21, F22)
- **Inherent: Moderate.** Starts: High. Does harm: High. Impact: Moderate. Early posts gave different risk windows, and a moderator had to warn about an account that was not the owner.
- **Residual: Low.** Starts: High. Does harm: Low. Impact: Low. Rumors will always start. An official page gives people somewhere to check.
- **Response:** Mitigate. Owner: Platform owner
- **Actions:** A-05 Set up one official status page; A-19 Adopt the incident response plan and rehearse it
- **Controls:** IR-4, IR-6, IR-8. CSF: RS.CO-02, RS.CO-03, RC.CO-04
- **Warning sign to track:** Hours from the first confirmed alert to the first official notice

### R-11 Account data is exposed

If the attacker copied the user table, then visitors' emails and passwords could be used elsewhere.

- **Weakness:** The attacker had the rights to read every table.
- **Evidence:** Hypothetical (F18, F28)
- **Inherent: Moderate.** Starts: Moderate. Does harm: High. Impact: High. No source says data was copied. It was possible.
- **Residual: Low.** Starts: Moderate. Does harm: Low. Impact: Moderate. Limited database rights and less stored data leave less to take.
- **Response:** Mitigate. Owner: Administrator
- **Actions:** A-03 Reset every privileged login and remove every way back in; A-07 Give the website a limited database account; A-20 List the personal data held and plan for notices
- **Controls:** AC-6, IA-5, SC-28, IR-6. CSF: PR.DS-01, ID.AM-07, GV.OC-03
- **Warning sign to track:** Personal data fields stored without a reason

### R-12 A weak add-on opens the door

If plugins and helper tools are not tracked and patched, then a flaw in one of them lets an attacker in.

- **Weakness:** There is no list of components or patch deadline.
- **Evidence:** Reported (F07, F27)
- **Inherent: Moderate.** Starts: High. Does harm: Moderate. Impact: High. Another site in the same campaign was entered through a plugin.
- **Residual: Moderate.** Starts: High. Does harm: Low. Impact: Moderate. Tracking and patching close known flaws. Unknown flaws remain, so the level does not drop.
- **Response:** Mitigate. Owner: Administrator
- **Actions:** A-16 Track and patch every component; A-21 Get an independent security test
- **Controls:** CM-8, SI-2, RA-5, SA-22, SR-3. CSF: ID.AM-02, PR.PS-02, GV.SC-04, ID.RA-01
- **Warning sign to track:** Components past their patch deadline

### R-13 The detection model is trusted too much

If people rely on the anomaly model alone, then attacks it cannot see go unnoticed and false alarms wear people out.

- **Weakness:** The model misses some attacks completely and raises false alarms every day.
- **Evidence:** Simulated
- **Inherent: Moderate.** Starts: Very High. Does harm: Moderate. Impact: Moderate. Measured in this project. Model errors are certain, so only the damage can be managed.
- **Residual: Low.** Starts: Very High. Does harm: Low. Impact: Low. The rules stay in charge, a person reviews each alert, and the model can be switched off without losing protection.
- **Response:** Mitigate. Owner: Security analyst
- **Actions:** A-22 Pilot the anomaly model as a second line
- **Controls:** CA-7, SI-4, RA-3. CSF: GV.RR-02, DE.AE-02, ID.IM-03
- **Warning sign to track:** False alarms per day, and attacks found by anything other than the model

### R-14 Legal and reporting duties are missed

If personal data was taken, then late or missing notices can bring legal trouble.

- **Weakness:** Nobody has written down what must be reported, to whom, or by when.
- **Evidence:** Hypothetical (F18, F28)
- **Inherent: Moderate.** Starts: Moderate. Does harm: Moderate. Impact: High. No source says notices are due. Nobody outside can tell.
- **Residual: Low.** Starts: Moderate. Does harm: Low. Impact: Moderate. A data list and written deadlines make the decision quick. A lawyer still has to make the call.
- **Response:** Mitigate. Owner: Platform owner
- **Actions:** A-19 Adopt the incident response plan and rehearse it; A-20 List the personal data held and plan for notices
- **Controls:** IR-6, IR-8. CSF: GV.OC-03, RS.CO-02
- **Warning sign to track:** Days taken to decide whether notice is required

## Appendix B. SP 800-53 controls

| Control | NIST title | What it means here | Finding | Evidence | Why |
|---|---|---|---|---|---|
| AC-2 | Account Management | Know every account and who owns it. | Gap | Reported | An admin account was added and two dormant accounts were taken over. |
| AC-2(3) | Account Management: Disable Accounts | Shut off accounts nobody uses. | Gap | Reported | The dormant accounts still worked. |
| AC-5 | Separation of Duties | No single person should be able to change everything. | Gap | Assumption | No source mentions a second approver or a second administrator. |
| AC-6 | Least Privilege | Give each account only the access it needs. | Gap | Reported | One flaw in the website gave full database rights. |
| AU-6 | Audit Record Review, Analysis, and Reporting | Someone, or something, reviews the logs. | Gap | Assumption | Users appear to have noticed first. |
| AU-9 | Protection of Audit Information | Keep logs where an attacker cannot erase them. | Not known | Unknown | No source says where logs are kept. |
| AU-12 | Audit Record Generation | Record the events that matter. | Not known | Unknown | No source says what is logged. |
| CA-7 | Continuous Monitoring | Keep checking that controls still work. | Gap | Assumption | No source mentions ongoing checks. |
| CM-3 | Configuration Change Control | Changes are reviewed and approved. | Gap | Reported | 129,444 pages changed and no approval step stopped it. |
| CM-5 | Access Restrictions for Change | Only certain people and systems can make changes. | Gap | Reported | The website itself could change what visitors download. |
| CM-7 | Least Functionality | Turn off anything a server does not need. | Gap | Reported | Upload handling could run code on the download servers. |
| CM-8 | System Component Inventory | Keep a list of every component. | Not known | Unknown | No source says whether tools like 7-Zip were tracked. |
| CM-14 | Signed Components | Refuse files that are not signed. | Gap | Assumption | Swapped files were served, so nothing rejected them. |
| CP-2 | Contingency Plan | Plan for keeping the service going. | Not known | Unknown | No public plan. |
| CP-4 | Contingency Plan Testing | Practice the plan. | Not known | Unknown | No source mentions a restore test. |
| CP-9 | System Backup | Keep good backups. | Not known | Unknown | The owner has not said whether clean backups exist. |
| CP-10 | System Recovery and Reconstitution | Restore to a state you know is clean. | Partly working | Confirmed | Recovery is under way, but the first one did not hold. |
| IA-2(1) | Identification and Authentication (Organizational Users): Multi-factor Authentication to Privileged Accounts | Administrators sign in with a second factor. | Not known | Unknown | No source says. |
| IA-5 | Authenticator Management | Protect and replace passwords and keys. | Not known | Unknown | No source says how passwords are stored or whether they were reset. |
| IR-2 | Incident Response Training | People know their part before an incident. | Not known | Unknown | No source says. |
| IR-4 | Incident Handling | Handle an incident from start to finish. | Partly working | Confirmed | The owner acted the same day, but the attacker came back. |
| IR-4(1) | Incident Handling: Automated Incident Handling Processes | Contain obvious attacks automatically. | Gap | Assumption | No sign of automatic containment. |
| IR-6 | Incident Reporting | Tell the right people quickly. | Partly working | Confirmed | Volunteers posted warnings. The first full owner statement came about 56 hours after the first bad file. |
| IR-8 | Incident Response Plan | Have a written response plan. | Gap | Assumption | No public sign of one. |
| RA-3 | Risk Assessment | Assess risks on a schedule. | Not known | Unknown | No source says. This project is an example of one. |
| RA-5 | Vulnerability Monitoring and Scanning | Look for flaws before attackers do. | Gap | Reported | An attacker found the injection flaw first. |
| SA-11 | Developer Testing and Evaluation | Test code for security flaws. | Gap | Assumption | The flaw was in the site's own admin code. |
| SA-22 | Unsupported System Components | Replace components nobody supports anymore. | Not known | Unknown | No source says. |
| SC-7 | Boundary Protection | Limit who can reach sensitive areas. | Not known | Unknown | No source says who could reach the admin area. |
| SC-18 | Mobile Code | Control which scripts run in the browser. | Gap | Reported | A script the site did not approve ran on every game page. |
| SC-28 | Protection of Information at Rest | Protect stored data. | Not known | Unknown | No source says how account data is stored. |
| SC-39 | Process Isolation | Keep risky processes separate. | Gap | Reported | Uploads were processed on the servers that hand out files. |
| SI-2 | Flaw Remediation | Patch known flaws on time. | Not known | Unknown | No source says. |
| SI-2(7) | Flaw Remediation: Root Cause Analysis | Find and fix the root cause, not just the symptom. | Gap | Confirmed | The bad downloads came back after the first fix. |
| SI-3 | Malicious Code Protection | Scan for malware. | Not known | Unknown | No source says whether uploads are scanned. |
| SI-4 | System Monitoring | Watch systems for signs of attack. | Gap | Assumption | No source mentions monitoring. |
| SI-7 | Software, Firmware, and Information Integrity | Detect changes that nobody approved. | Gap | Reported | 59 archives were replaced and still served. |
| SI-7(1) | Software, Firmware, and Information Integrity: Integrity Checks | Run those checks on a schedule. | Gap | Assumption | A scheduled check would have flagged the swap. |
| SI-7(6) | Software, Firmware, and Information Integrity: Cryptographic Protection | Use cryptography to prove a file is unchanged. | Gap | Assumption | No signed list of files is mentioned. |
| SI-7(12) | Software, Firmware, and Information Integrity: Integrity Verification | Let people verify a file before they run it. | Gap | Assumption | Visitors had no independent way to check. |
| SI-7(15) | Software, Firmware, and Information Integrity: Code Authentication | Prove who a program came from before it is installed. | Gap | Assumption | Emulator downloads could be swapped without a warning. |
| SI-10 | Information Input Validation | Never trust input. | Gap | Reported | SQL injection and option injection were the two reported ways in. |
| SR-3 | Supply Chain Controls and Processes | Manage risk from suppliers and tools. | Not known | Unknown | No source says. |
| SR-4 | Provenance | Know where each file came from and who approved it. | Gap | Assumption | Swapped files were not told apart from approved ones. |

## Appendix C. CSF 2.0 profile

| Outcome | NIST wording | Today | Target | Evidence | Why |
|---|---|---|---|---|---|
| GV.OC-02 | Internal and external stakeholders are understood, and their needs and expectations regarding cybersecurity risk management are understood and considered | 1 | 2 | Assumption | Volunteers spoke for the site, without one official channel. |
| GV.OC-03 | Legal, regulatory, and contractual requirements regarding cybersecurity - including privacy and civil liberties obligations - are understood and managed | 0 | 2 | Assumption | No public sign that reporting duties were checked. |
| GV.RM-02 | Risk appetite and risk tolerance statements are established, communicated, and maintained | 0 | 2 | Assumption | No public risk appetite. This project proposes one. |
| GV.RM-06 | A standardized method for calculating, documenting, categorizing, and prioritizing cybersecurity risks is established and communicated | 0 | 2 | Assumption | No public method. This register is an example of one. |
| GV.RR-02 | Roles, responsibilities, and authorities related to cybersecurity risk management are established, communicated, understood, and enforced | 1 | 3 | Assumption | One owner, plus volunteers with no server access. |
| GV.RR-03 | Adequate resources are allocated commensurate with the cybersecurity risk strategy, roles, responsibilities, and policies | 1 | 2 | Assumption | A small team ran a very large site. |
| GV.SC-04 | Suppliers are known and prioritized by criticality | 0 | 2 | Assumption | No list of suppliers or components is mentioned. |
| ID.AM-02 | Inventories of software, services, and systems managed by the organization are maintained | 1 | 3 | Assumption | No component list is mentioned. |
| ID.AM-07 | Inventories of data and corresponding metadata for designated data types are maintained | 0 | 2 | Assumption | No source says what personal data is held. |
| ID.RA-01 | Vulnerabilities in assets are identified, validated, and recorded | 0 | 3 | Reported | An attacker found the flaws first. |
| ID.RA-02 | Cyber threat intelligence is received from information sharing forums and sources | 0 | 1 | Assumption | No source mentions threat intelligence. |
| ID.RA-07 | Changes and exceptions are managed, assessed for risk impact, recorded, and tracked | 0 | 3 | Reported | Mass changes were not stopped or questioned. |
| ID.RA-09 | The authenticity and integrity of hardware and software are assessed prior to acquisition and use | 0 | 3 | Assumption | Swapped files were served. |
| ID.IM-02 | Improvements are identified from security tests and exercises, including those done in coordination with suppliers and relevant third parties | 0 | 2 | Assumption | No exercises are mentioned. |
| ID.IM-03 | Improvements are identified from execution of operational processes, procedures, and activities | 1 | 3 | Confirmed | The owner is hardening the site after the attack. |
| ID.IM-04 | Incident response plans and other cybersecurity plans that affect operations are established, communicated, maintained, and improved | 0 | 3 | Assumption | No public sign of a response plan. |
| PR.AA-01 | Identities and credentials for authorized users, services, and hardware are managed by the organization | 1 | 3 | Reported | Dormant accounts were taken over. |
| PR.AA-03 | Users, services, and hardware are authenticated | 1 | 3 | Assumption | No source says whether a second factor was required. |
| PR.AA-05 | Access permissions, entitlements, and authorizations are defined in a policy, managed, enforced, and reviewed, and incorporate the principles of least privilege and separation of duties | 0 | 3 | Reported | The website had full database rights. |
| PR.AT-02 | Individuals in specialized roles are provided with awareness and training so that they possess the knowledge and skills to perform relevant tasks with cybersecurity risks in mind | 0 | 2 | Assumption | No trained backup is mentioned. |
| PR.DS-01 | The confidentiality, integrity, and availability of data-at-rest are protected | 0 | 3 | Reported | Stored files and pages were changed. |
| PR.DS-11 | Backups of data are created, protected, maintained, and tested | 1 | 3 | Assumption | The owner has not said whether clean backups exist. |
| PR.IR-01 | Networks and environments are protected from unauthorized logical access and usage | 1 | 2 | Assumption | Uploads and downloads shared the same servers. |
| PR.IR-03 | Mechanisms are implemented to achieve resilience requirements in normal and adverse situations | 0 | 2 | Confirmed | Downloads were off for days. |
| PR.PS-01 | Configuration management practices are established and applied | 1 | 3 | Reported | Upload folders could run code. |
| PR.PS-02 | Software is maintained, replaced, and removed commensurate with risk | 1 | 3 | Assumption | No patch process is mentioned. |
| PR.PS-04 | Log records are generated and made available for continuous monitoring | 1 | 3 | Assumption | No source says what is logged. |
| PR.PS-05 | Installation and execution of unauthorized software are prevented | 0 | 3 | Reported | Web shells and an injected script ran. |
| PR.PS-06 | Secure software development practices are integrated, and their performance is monitored throughout the software development life cycle | 0 | 3 | Reported | The admin code allowed SQL injection. |
| DE.CM-01 | Networks and network services are monitored to find potentially adverse events | 0 | 2 | Assumption | No network monitoring is mentioned. |
| DE.CM-03 | Personnel activity and technology usage are monitored to find potentially adverse events | 0 | 3 | Assumption | Account takeovers raised no public alarm. |
| DE.CM-09 | Computing hardware and software, runtime environments, and their data are monitored to find potentially adverse events | 0 | 3 | Assumption | File swaps raised no public alarm. |
| DE.AE-02 | Potentially adverse events are analyzed to better understand associated activities | 0 | 3 | Assumption | No alert review is mentioned. |
| DE.AE-06 | Information on adverse events is provided to authorized staff and tools | 1 | 3 | Assumption | Reports reached the owner through a message board. |
| DE.AE-08 | Incidents are declared when adverse events meet the defined incident criteria | 1 | 3 | Assumption | No criteria for calling an incident are mentioned. |
| RS.MA-01 | The incident response plan is executed in coordination with relevant third parties once an incident is declared | 1 | 3 | Assumption | The response looked improvised. |
| RS.MA-02 | Incident reports are triaged and validated | 1 | 3 | Reported | The owner posted a fix about 90 minutes after users complained. |
| RS.AN-03 | Analysis is performed to establish what has taken place during an incident and the root cause of the incident | 1 | 3 | Confirmed | The first fix missed the root cause, and the attack came back. |
| RS.AN-07 | Incident data and metadata are collected, and their integrity and provenance are preserved | 0 | 2 | Assumption | No source says whether evidence was saved. |
| RS.CO-02 | Internal and external stakeholders are notified of incidents | 1 | 3 | Confirmed | Volunteers gave the first warnings. |
| RS.CO-03 | Information is shared with designated internal and external stakeholders | 1 | 2 | Confirmed | The owner and moderators shared the Censys findings. |
| RS.MI-01 | Incidents are contained | 1 | 3 | Confirmed | Downloads were turned off, but only after a second wave. |
| RS.MI-02 | Incidents are eradicated | 1 | 3 | Confirmed | The attacker still had access after the first cleanup. |
| RC.RP-02 | Recovery actions are selected, scoped, prioritized, and performed | 1 | 3 | Confirmed | Recovery is under way. |
| RC.RP-03 | The integrity of backups and other restoration assets is verified before using them for restoration | 0 | 3 | Assumption | No source says whether restored files are checked first. |
| RC.RP-05 | The integrity of restored assets is verified, systems and services are restored, and normal operating status is confirmed | 0 | 3 | Assumption | The first recovery did not hold. |
| RC.RP-06 | The end of incident recovery is declared based on criteria, and incident-related documentation is completed | 0 | 3 | Assumption | No criteria for an all-clear are public. |
| RC.CO-04 | Public updates on incident recovery are shared using approved methods and messaging | 1 | 3 | Confirmed | The owner posted an update on December 24. |

## Appendix D. Sources

| ID | Source | Kind | Published |
|---|---|---|---|
| S01 | [Censys ARC, research post on the PentestCode campaign (Andrew Northern and Mark Ellzey)](https://censys.com/blog/agentic-offensive-framework-rom-game-mod-malware/) | Primary | 2026-12-22 |
| S02 | [Vimm (site owner), post ".exe file removed"](https://vimm.net/bbs/?Post=39691) | Primary | 2026-12-21 |
| S03 | [Vimm (site owner), post "News: December 23, 2026"](https://vimm.net/bbs/?Post=40801) | Primary | 2026-12-24 |
| S04 | [sks316 (volunteer moderator), post "Regarding the security incident"](https://vimm.net/bbs/?Post=39757) | Primary | 2026-12-22 |
| S05 | [sks316 (volunteer moderator), post "Security incident still ongoing"](https://vimm.net/bbs/?Post=39774) | Primary | 2026-12-22 |
| S06 | [sks316 (volunteer moderator), post "New information regarding the security incident"](https://vimm.net/bbs/?Post=40775) | Primary | 2026-12-23 |
| S07 | [sks316 (volunteer moderator), post "Additional websites breached"](https://vimm.net/bbs/?Post=40784) | Primary | 2026-12-23 |
| S08 | [Vimm's Lair message board index (post titles only)](https://vimm.net/bbs/?Board=1) | Primary | 2026-12-24 |
| S09 | [StepSecurity, detection guidance for Mops Stealer](https://www.stepsecurity.io/blog/mops-stealer-detection-claude-developer-machines) | Secondary | 2026-12-08 |
| S10 | [Dexerto, news report](https://www.dexerto.com/gaming/vimms-lair-downloads-taken-offline-after-hacker-turns-roms-into-malware-3438803/) | Secondary | 2026-12-22 |
| S11 | [The Hacker News, news report](https://thehackernews.com/2026/12/attacker-uses-ai-to-hijack-five-gaming.html) | Secondary | 2026-12-23 |
| P01 | [CISA and FBI, Secure by Design Alert: Eliminating SQL Injection Vulnerabilities in Software](https://www.cisa.gov/news-events/alerts/2024/03/25/cisa-and-fbi-release-secure-design-alert-urge-manufacturers-eliminate-sql-injection-vulnerabilities) | Guidance | 2024-03-25 |
| P02 | [OWASP, OS Command Injection Defense Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html) | Guidance | Living page |
| P03 | [OWASP, File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) | Guidance | Living page |
| P04 | [NSA and ASD, Detect and Prevent Web Shell Malware](https://media.defense.gov/2020/Jun/09/2002313081/-1/-1/0/CSI-DETECT-AND-PREVENT-WEB-SHELL-MALWARE-20200422.PDF) | Guidance | 2020-04-21 |
| P05 | [The Update Framework, security design principles](https://theupdateframework.io/security/) | Guidance | Living page |
| P06 | [MITRE, CWE-89 (SQL injection) and CWE-88 (argument injection)](https://cwe.mitre.org/data/definitions/88) | Guidance | Living page |
| P07 | [MITRE ATT&CK Enterprise v20.2](https://attack.mitre.org/) | Guidance | 2026-12-23 |
| N01 | [NIST SP 800-30 Rev. 1, Guide for Conducting Risk Assessments](https://csrc.nist.gov/pubs/sp/800/30/r1/final) | Standard | 2012-09 |
| N02 | [NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | Standard | 2025-04-03 |
| N03 | [NIST Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework) | Standard | 2024-02-26 |
| N04 | [NIST SP 800-53 Rev. 5, Release 5.2.0](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) | Standard | 2025-08-27 |
| N05 | [NIST AI Risk Management Framework 1.0](https://www.nist.gov/itl/ai-risk-management-framework) | Standard | 2023-01-26 |
| N06 | [NIST draft Super Intelligence Risk Management Framework 2.0 (public comment until 2027-02-08)](https://www.nist.gov/itl/si-risk-management-framework) | Draft standard | 2026-12-09 |
| A01 | [AWS, Resources for using Scikit-learn with Amazon SageMaker AI](https://docs.aws.amazon.com/sagemaker/latest/dg/sklearn.html) | Vendor docs | Living page |
| A02 | [AWS, SageMaker Scikit-learn container source code](https://github.com/aws/sagemaker-scikit-learn-container) | Vendor docs | Living page |
| A03 | [AWS, Amazon SageMaker AI pricing](https://aws.amazon.com/sagemaker/ai/pricing/) | Vendor docs | Living page |
| M01 | [Liu, Ting, and Zhou, "Isolation Forest", IEEE ICDM 2008](https://doi.org/10.1109/ICDM.2008.17) | Research paper | 2008-12 |
| M02 | [scikit-learn, IsolationForest documentation](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html) | Software docs | Living page |
