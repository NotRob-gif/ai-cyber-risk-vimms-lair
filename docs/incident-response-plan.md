# Incident response plan: tampered downloads

An example plan for a small download site, written around the Vimm's Lair attack. It follows the structure in [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final), which organizes incident response by the six CSF 2.0 functions:

- **Prepare** with Govern, Identify, and Protect
- **Respond** with Detect, Respond, and Recover
- **Improve** all the time, using what each incident teaches

It is a template. A real site would fill in names, phone numbers, and legal contacts.

## The one-page version

1. **Turn downloads off.** Do it first, even if you are not sure. It takes seconds to undo.
2. **Save the evidence** before you clean anything.
3. **Tell people** on the official status page within 4 hours.
4. **Find every way in and every way back in.** Not just the bad file.
5. **Rebuild from known-good copies.** Do not clean in place.
6. **Reopen only when every item on the all-clear checklist is done.**

## Before anything happens (Govern, Identify, Protect)

| Role | Job | Backup |
|---|---|---|
| Incident lead | Makes the calls, keeps the log | Second administrator |
| Administrator | Contains, investigates, rebuilds | Second administrator |
| Communicator | Status page, moderators, press | Incident lead |
| Legal contact | Decides which notices are required | Outside counsel |

- Everyone on this list can turn downloads off. (GV.RR-02)
- The status page is hosted apart from the main site. (RC.CO-04)
- Backups and the approved file list are kept offline and tested every 90 days. (PR.DS-11)
- The plan is rehearsed twice a year. (ID.IM-02)

## How bad is it?

| Severity | What it looks like | Who decides | First move |
|---|---|---|---|
| **1. Critical** | A served file or link is bad, or an unknown program is on a server | Anyone on the list | Downloads off within 15 minutes |
| **2. High** | An admin account, database login, or trigger nobody can explain | Administrator | Lock the account, then check served files |
| **3. Moderate** | Odd changes with no ticket, but files still match the approved list | Administrator | Find the owner of the change the same day |
| **4. Low** | A single visitor report with no other evidence | Moderator | Check the file against the approved list |

When unsure, pick the higher one. (DE.AE-08, RS.MA-03)

## Step by step

### 1. Detect and confirm (first 15 minutes)

- Take visitor reports seriously. In this case, visitors appear to have noticed first. (RS.MA-02)
- Compare the reported file with the approved list from a different computer.
- If it does not match, call it Severity 1 and write down the time.

### 2. Contain (first hour)

- Turn all downloads off, not just the bad one. (RS.MI-01)
- Block the website's access to the database and storage.
- Sign out and lock every privileged account except one clean one.
- Take copies before you delete: server disks, the database, logs, and the bad files. Record who took each copy and when. (RS.AN-06, RS.AN-07)

### 3. Tell people (first 4 hours)

Post on the status page, even if you only know a little. (RS.CO-02)

> **Template, not a real notice**
>
> We found that some downloads on [site] were replaced with malware starting around [time, time zone]. We turned all downloads off at [time].
>
> If you downloaded something after [time] and opened it on Windows, disconnect that computer and change your passwords from a different device. We recommend reinstalling Windows.
>
> We do not yet know [what is unknown]. The next update will be here by [time]. We will only post updates on this page.

Rules for updates:

- Say what is known, what is not known, and when the next update is coming.
- Give one risk window. If it changes, say so and explain why.
- Only the communicator posts. Moderators link to the page.

### 4. Get the attacker out (first 72 hours)

Look for every way back in. The Vimm's Lair attacker reportedly set up several at once. (RS.AN-03, RS.MI-02)

- [ ] Administrator accounts nobody can explain
- [ ] Old accounts that woke up
- [ ] Database logins and roles
- [ ] Database triggers and scheduled jobs
- [ ] Programs and scripts on every server, compared with a known-good copy
- [ ] Changed pages, templates, and links
- [ ] Passwords, keys, and tokens, all replaced

Then find the root cause. If you cannot say how the attacker got in, assume they still can.

### 5. Recover (when the root cause is fixed)

- Reinstall servers. Do not clean them in place. (RC.RP-02)
- Check backups for tampering before you restore them. (RC.RP-03)
- Check every file against hashes that did not come from the same server. (RC.RP-05)
- Reopen in small groups of files, not all at once.

**All-clear checklist. Every line must be true:** (RC.RP-06)

- [ ] The root cause is known, fixed, and retested
- [ ] Every privileged account has a named owner and a second factor
- [ ] Every served file matches the approved list
- [ ] Monitoring from a separate server has run for 72 hours with no surprise
- [ ] Someone other than the person who did the work has checked it
- [ ] The status page explains what happened and what changed

### 6. Learn (within two weeks)

Hold one meeting and write down: (ID.IM-03)

- What did we notice, when, and how? What should have told us sooner?
- What did we do that helped? What cost us time?
- Which risks in the register need a new rating?
- Which action goes on the roadmap, who owns it, and when is it due?

## Numbers to track

| Measure | Target | Vimm's Lair, from public sources |
|---|---|---|
| First bad file until someone notices | 15 minutes | About 45 minutes, by visitors |
| First bad file until downloads are off | 30 minutes | 10 hours (the first cleanup came sooner, but left downloads on) |
| First bad file until the first official notice | 4 hours | 2 hours 15 minutes for a short post, about 56 hours for a full statement |
| Cleanups needed | 1 | At least 2 |

The targets are my proposal for a small site. They are not industry standards.

## Practice exercise

Run this as a 45-minute tabletop. Read one line at a time and ask, "What do we do now, and who does it?"

1. A visitor posts that a game downloaded as an .exe. It is 3 PM on a weekday, and the administrator is at work somewhere else.
2. You find 59 changed files. Do you turn everything off, or just those?
3. You remove the files. Four hours later the bad downloads are back.
4. A reporter emails. So does someone claiming to be the site owner.
5. You find a database login nobody recognizes. It can read the user table. **(Hypothetical.)** Do you have to notify anyone?
6. Everything looks clean. Who decides when to reopen, and based on what?
