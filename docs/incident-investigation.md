# What happened, and how it could have been prevented

Facts as of December 24, 2026. Times are in UTC, with Central time in parentheses where it helps.

Every statement here has a status, because a risk analyst has to separate what is known from what is guessed:

| Status | Meaning |
|---|---|
| **Confirmed** | The site owner said it, Censys observed it directly, or two sources support it independently |
| **Reported** | One source says so, or it comes from the attacker's own files, which Censys read but did not check against the victims' systems |
| **Assumption** | My reading of the reported facts. It may be wrong |
| **Hypothetical** | Made up for the exercise |
| **Unknown** | Nobody has published an answer |

The full list is in [`data/incident/facts.csv`](../data/incident/facts.csv), with sources in [`sources.csv`](../data/incident/sources.csv).

## The attack in one paragraph

On December 21, 2026, someone broke into Vimm's Lair and made its download buttons hand out Windows malware (confirmed). Censys, a security research company, found the attacker's working files sitting open on the internet. The files show a Russian-speaking operator typing short instructions to PentestCode, an open-source AI agent built for security testing (reported). The agent went after 36 websites and got five of them to serve malware in about 38 hours (reported).

## What the person did and what the AI did

| The person | The AI agent |
|---|---|
| Picked the targets and the goal | Found a different way into each site |
| Gave short instructions in Russian | Planted web shells, ran commands, and changed files, pages, and database records |
| Decided to keep coming back to Vimm's Lair | Copied account data from two other companies |

All of this is reported by Censys. The AI model behind the agent is unknown.

**Why it matters for risk (my reading):** the agent did not need a new kind of attack. It found well-known types of flaws, quickly, on many sites at once. A flaw that nobody bothered to exploit last year is now much more likely to be found.

## Timeline

| When (UTC) | What happened | Status |
|---|---|---|
| Dec 21, 19:19 (1:19 PM Central) | Attacker gets full database rights through SQL injection | Reported |
| Dec 21, 20:15 (2:15 PM) | 59 game archives are replaced. Visitors start getting malware | Reported |
| Dec 21, 20:38 | Web shells are placed on two download servers | Reported |
| Dec 21, about 21:00 | Users complain about a strange .exe | Reported |
| Dec 21, 22:30 (4:30 PM) | The owner says he removed the bad code and turned off uploads | Confirmed |
| Dec 22, 01:50 | A hidden script is added to all 129,444 game pages | Reported |
| Dec 22, 02:08 to 02:54 | The attacker sets up several ways back in | Reported |
| Dec 22, 03:07 (9:07 PM) | Malware is back, now named like the game you asked for, ending in .zip | Reported |
| Dec 22, 06:15 (12:15 AM) | Downloads are turned off | Reported |
| Dec 22, 19:17 | A moderator warns that bad download buttons are back | Confirmed |
| Dec 24, 04:14 (Dec 23, 10:14 PM) | The owner posts his first full statement. Downloads are still off | Confirmed |

The full timeline has 23 entries: [`timeline.csv`](../data/incident/timeline.csv).

**What the times say:**

- Break-in to first bad download: **56 minutes**
- First cleanup until the bad downloads returned: **4 hours 26 minutes**
- Whole risk window for visitors: **25 hours 15 minutes**

Sources disagree on one point. The owner wrote that the first wave lasted about an hour. Censys and a moderator put it at 2 hours 26 minutes.

## How one file stood in for every game

The attacker did not replace every game. According to Censys, three changes covered almost everything (reported):

- **59 game archives** were replaced directly.
- **72 of 83 emulator icons** were pointed at the malware.
- **A hidden script on all 129,444 game pages** gave visitors the malware when they clicked download.

It was one malware file, renamed to match whatever game the visitor picked. It was about 15 MB. That could pass for a Nintendo 64 or Game Boy Advance game, but not for a PlayStation 2 or GameCube disc, which usually runs over a gigabyte. No source says the attacker matched the size to each game.

This is why file size is a useful clue but not proof. The detection experiment treats it that way: a size jump raises suspicion, and needs a second clue before it raises an alert.

## How the attack worked, and what would have stopped it

Each step depended on a weakness. Break any link in this chain and the attack stops, or does far less damage. The steps come from the Censys report. The weaknesses and fixes are my reading of those steps.

| Step | What the attacker did | The weakness | What would have prevented it |
|---|---|---|---|
| **1. Break in** | Sent database commands through the site's admin code (SQL injection) | Text from a visitor was mixed into a database command | **Parameterized queries**, which keep input separate from commands. [CISA and the FBI](https://www.ic3.gov/Media/News/2024/240325.pdf) tell software makers to use them |
| **2. Get full control of the database** | Got administrator rights from that one flaw | The website used a database account with far more power than it needed | **Least privilege.** The website's account should not be able to create logins, triggers, or administrators |
| **3. Take over the download servers** | Used a flaw in the upload function to slip extra options into 7-Zip commands, then planted web shells | A command was built from input the attacker controlled, and the servers ran files that were placed on them | **A short list of allowed commands** ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/OS_Command_Injection_Defense_Cheat_Sheet.html)), plus file names the server makes up itself and a separate place to handle uploads ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)) |
| **4. Swap the downloads** | Replaced files and pointed links at malware | Nothing independent checked that the served file was the approved file | **A signed list of approved files**, with the signing key kept offline ([The Update Framework](https://theupdateframework.io/faq) explains why) |
| **5. Survive the cleanup** | Made an admin account, swapped it for two dormant ones, and added a database login and triggers that put deleted changes back | The first fix removed the malware but not every way back in | **Rebuild from known-good copies**, reset every privileged login, and find the root cause before reopening |
| **6. Come back in disguise** | Added a hidden script to every page and named the malware after the game you wanted | One login could change 129,444 pages, and nothing stopped it | **Two people for bulk changes**, and a content security policy that blocks scripts the site did not approve |
| **7. Reach your PC** | Got visitors to run the file, which told Microsoft Defender to look away | Visitors had no independent way to tell a real file from a fake one | **Hashes published somewhere the website cannot change**, and never serving a program from the game section |

Steps 1 through 6 are reported by Censys. Step 7 is confirmed, because Censys analyzed the malware itself. The [attack path file](../data/incident/attack_path.csv) adds how to detect each step, the matching NIST controls, and the MITRE ATT&CK techniques.

### If a site could only do three things

1. **Use parameterized queries.** This closes the front door that was reported. Most of the later steps used the access it gave.
2. **Limit the website's database account.** If the door is left open anyway, one flaw no longer hands over everything.
3. **Check served files against a signed list, from a separate server.** If both of those fail, swapped files get caught in minutes, whoever put them there and however they got in.

The first two would likely have stopped this attack. The third one catches the attack nobody saw coming, which is why it matters most in the long run.

### Prevention has limits

- Nobody finds every flaw. That is why the list above has more than one layer.
- Signed lists only help if something checks them and the key stays offline.
- These fixes match the weaknesses Censys described. The owner has not said how the attacker got in.

### For people who download files

- Do not download anything from Vimm's Lair until the owner says it is safe. The links in this project go to its message board only.
- Turn on file name extensions in Windows. A game file should never end in `.exe`, or be a program pretending to be a `.zip`.
- Compare the file's hash with a list that does not come from the same website.
- If you ran a download from Vimm's Lair between 2:15 PM Central on December 21 and 3:30 PM Central on December 22, follow the [moderator's advice](https://vimm.net/bbs/?Post=40775): disconnect the PC, back up what you need, change your passwords, and reinstall Windows. Change the passwords from a different device. [vimm-check](https://github.com/NotRob-gif/vimm-check) looks for known traces, but a clean result is not proof.

## What the malware does

- It is a Windows program that installs a remote-control bot, tells Microsoft Defender to skip its folders, and runs commands the attacker sends (confirmed).
- The owner and a moderator call it MopsStealer. The Censys write-up does not use that name, but it lists some of the same servers and network ports that [StepSecurity](https://www.stepsecurity.io/blog/mops-stealer-detection-claude-developer-machines) ties to the same family (reported).
- That family is known for stealing browser passwords, cookies, and chat and game sessions (reported). What was taken from people who ran these files is unknown.

## Who could be hurt, and how

**Visitors**

- Someone else controlling their PC
- Stolen passwords and signed-in sessions, including email, banking, and game accounts
- Lost time: the advice for anyone who ran the file is to reinstall Windows

**The business**

- Downloads off for days, which means lost visitors and income
- Lost trust, which takes longer to rebuild than a server
- A large cleanup for a small team
- Possible legal duties if account data was copied. Nobody has said it was

**Unknown:** how many people ran the file, and whether account data was copied. VirusTotal received 525 uploads of the malware from 453 sources by December 22. That counts submissions, not infected people.

## How the response went

This is not a criticism. A small site was up against an attacker with an AI agent.

**What worked**

- The owner acted the same day.
- Volunteers warned people and gave clear advice.
- Downloads were turned off, which stopped the harm.

**What the timeline suggests could be better**

- Turn downloads off first, then investigate.
- Do not reopen until the root cause is found.
- Give people one official place for updates. Early posts gave different risk windows, and a moderator had to warn that an account named VimmAdmin was not the owner.

The [incident response plan](incident-response-plan.md) turns these into steps.

## What this project did not do

It only read public pages. It did not scan or test any website, download or run malware, or contact anyone involved.
