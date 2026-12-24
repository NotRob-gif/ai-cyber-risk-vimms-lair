# Learning guide

This page explains every part of the project in plain words: why it exists, how it works, and what it has to do with a risk analyst's job.

**How to use it:** open the dashboard next to this page. Each part ends with something to try and a question. Answer the question in your own words before you open the answer.

**The project in one paragraph:** an attacker swapped the downloads on a game site for malware. This project works out what happened, how bad it was, and what to fix first. Then it tests whether software could have caught it, and decides how far that software should be trusted.

![How the parts fit together](images/architecture.png)

## Where this fits in a real job

GRC stands for governance, risk, and compliance. In short: decide what matters, find what could go wrong, and prove that the protections work.

| Part of the job | Where it is in this project |
|---|---|
| Separate facts from guesses | Parts 1 and 2 |
| Keep a risk register and get owners to agree on the ratings | Part 3 |
| Check whether controls exist and work | Part 4 |
| Track fixes until they are really done | Part 5 |
| Write response plans and run practice exercises | Part 6 |
| Question the numbers a vendor or a team gives you | Parts 7 to 10 |
| Set rules for AI tools | Part 11 |
| Review cloud plans for risk and cost | Part 12 |
| Report to leadership | Part 13 |

The [NICE Framework](https://www.nist.gov/itl/applied-cybersecurity/nice/nice-framework-resource-center/nice-framework-current-versions) is NIST's standard list of cybersecurity work roles. Two of them match this project closely: **Security Control Assessment** (OG-WRL-012) and **Cybersecurity Supply Chain Risk Management** (OG-WRL-017), which was [added in April 2026](https://www.nist.gov/news-events/news/2026/04/nice-releases-nice-framework-components-v220).

---

# The risk work

## Part 1. The fact list

**Why it exists.** Early reports about an attack are messy. If a guess slips into a report as a fact, people make decisions based on it.

**How it works.** Every statement about the attack is one row in [`facts.csv`](../data/incident/facts.csv), with a source and a status: confirmed, reported, assumption, hypothetical, or unknown. The [timeline](../data/incident/timeline.csv) puts everything in one time zone.

**On the job.** Leaders, lawyers, and auditors act on what you write. "One company reported this" and "the owner confirmed this" can lead to very different decisions.

**Try it.** Open **What happened > Facts** in the dashboard and show only the assumptions. For each one, write the question you would ask the site owner to turn it into a fact.

<details>
<summary><b>Question:</b> The way in was SQL injection, according to Censys. Why is that marked "reported" and not "confirmed"?</summary>

One company read it in the attacker's own files. The owner has not said how the attacker got in, and nobody else has published proof. It is probably right, but it still rests on one source.
</details>

## Part 2. The attack path

**Why it exists.** "They got hacked" is not something you can fix. A chain of steps is.

**How it works.** The [attack path](../data/incident/attack_path.csv) breaks the attack into seven steps. Each one lists the weakness it needed, how you could notice it, and what would have stopped it. Each step also points to MITRE ATT&CK (a public list of attacker techniques) and to NIST controls (a public list of protections).

**On the job.** This is how you turn an incident into recommendations. It also shows a manager why one fix is not enough.

**Try it.** Open **What happened > How it worked**. Pick step 4 and imagine only that one was fixed. What could the attacker still do?

<details>
<summary><b>Question:</b> Which fix breaks the chain earliest, and which one helps against an attack nobody predicted?</summary>

Parameterized queries break it earliest, because they close the reported way in. Checking served files against a signed list helps against attacks nobody predicted. It does not care how the attacker got in, only that a file is not the approved one.
</details>

## Part 3. The risk register and the scores

**Why it exists.** You cannot fix everything at once. A register writes every risk the same way so they can be compared.

**How it works.** Each risk is an "if this, then that" sentence with a weakness, an owner, and a rating. The rating follows NIST SP 800-30:

1. How likely is it to **start**, and how likely is it to **do harm**? Table G-5 turns those two into one likelihood.
2. How bad would it be? That is the **impact**.
3. Table I-2 turns likelihood and impact into the **risk level**.

Here is risk R-02, the injection flaw:

| | Will it start? | Will it do harm? | Likelihood | Impact | Risk |
|---|---|---|---|---|---|
| Before any fix | Very High | High | Very High | Very High | **Very High** |
| After every fix | Very High | Very Low | Low | Moderate | **Low** |

The first row is called **inherent risk**. The second is **residual risk**, meaning what is left.

**On the job.** Keeping this list is often the center of a risk analyst's work. The hard part is not the math. It is getting the people who own the systems to agree on the ratings.

**Try it.** Open **Risk register**, pick R-02, and use the **What if?** sliders to get from the first row to the second.

<details>
<summary><b>Question:</b> Why does "will it start?" stay Very High after the fix?</summary>

Fixing your site does not stop people from attacking it. It changes whether the attack works and how much damage it does.
</details>

<details>
<summary><b>Question:</b> Is a score of 20 twice as risky as a score of 10?</summary>

No. The ratings are labels, like small, medium, and large. The score only sorts risks inside a level. Decisions use the level.
</details>

## Part 4. The NIST controls

**Why it exists.** "Are we secure?" has no answer. "Is this protection in place, and how do we know?" does.

**How it works.** Two NIST lists do different jobs:

- **Cybersecurity Framework 2.0** lists outcomes, meaning what you want to be true. This project rates 48 of them from 0 (not in place) to 3 (in place and tested).
- **SP 800-53** is a catalog of specific protections, meaning how you get there. This project checks 44 of them.

Of those 44, public evidence points to a gap in 25, shows 3 partly working, and says nothing about 16.

**On the job.** For each control you ask for evidence: a setting, a log, a screenshot, a conversation. "Not known" is a real finding. It becomes your list of things to ask for.

**Try it.** Open **NIST controls > SP 800-53 controls** and show only "Not known." Pick three and write down what proof you would ask for.

<details>
<summary><b>Question:</b> A manager says "we have backups." What do you ask next?</summary>

When was the last time you restored one, and can I see the record? A backup nobody has restored is a hope, not a control. That is why action A-17 is done only when a full restore has worked in the last 90 days.
</details>

## Part 5. The fix plan

**Why it exists.** A list of risks with no owners and no dates changes nothing.

**How it works.** The plan has 22 actions. Each one has an owner, a deadline, an effort, the risks it helps, and a **done when** test. A risk only drops when every action linked to it is done. Half a fix gets no credit, because half a cleanup is how this attacker got back in.

**On the job.** Following up on fixes takes a lot of an analyst's week. In government work this list is called a POA&M (plan of action and milestones).

**Try it.** Open **Fix tracker** and mark A-06, A-07, and A-21 as done. R-02 drops from Very High to Low, and the other pages follow. You also get a warning, because two of those depend on work that is not finished.

<details>
<summary><b>Question:</b> Why write "a test change is flagged within 15 minutes" instead of "monitoring is set up"?</summary>

Anyone can check the first one and get a yes or a no. The second one can be called finished while it does nothing.
</details>

## Part 6. The response plan

**Why it exists.** Nobody makes a good plan in the middle of an emergency.

**How it works.** The [plan](incident-response-plan.md) follows NIST SP 800-61 Rev. 3. It has a one-page version, severity levels, a public notice template, and a checklist that must be complete before the site reopens. It ends with a practice exercise.

**On the job.** GRC teams often own the plan and run the practice sessions, called tabletop exercises. The lessons go back into the risk register.

**Try it.** Run the practice exercise at the bottom of the plan with a friend. Write down every time you both said "I don't know who does that."

<details>
<summary><b>Question:</b> Why turn downloads off before you know what is wrong?</summary>

Turning them off takes seconds to undo. Malware on a visitor's PC does not undo. When one mistake is cheap and the other is not, make the cheap one.
</details>

---

# The detection work

## Part 7. The pretend site

**Why it exists.** Nobody outside can see the real site's logs, and poking at it would be wrong. A simulator makes activity where the right answers are known.

**How it works.** [`simulate.py`](../riskcase/simulate.py) creates changes to files, links, and pages. Most are honest work, and some of that looks odd on purpose, like a volunteer who comes back after months. Attacks modeled on the real one are mixed in. Learning and grading use separate months, so a detector is never graded on what it studied.

**On the job.** You will be shown test results by vendors and by your own teams. How the test data was made tells you how far to trust them.

**Try it.** Open [`test.csv`](../data/synthetic/test.csv) and find a `returning_volunteer` row and an `account_takeover` row. Cover the last three columns. Could you tell them apart?

<details>
<summary><b>Question:</b> Why leave a few unlabeled attacks in the training data?</summary>

Real logs are never guaranteed to be clean. An attack might already be in there. A test that assumes perfect data would make the model look better than it is.
</details>

## Part 8. Rules against a model

**Why it exists.** Machine learning gets sold as the better answer. This checks whether it is.

**How it works.** Both read the same 13 signals about each change, such as "no ticket" or "the size jumped."

- **Rules:** nine checks a person could do by hand. A serious one is worth 2 points and a mild one is worth 1. At 2 points, it raises an alert.
- **Isolation Forest:** the model builds 200 trees. Each one keeps splitting the records at random until they are apart. A strange record ends up alone after a few splits, and an ordinary one takes many. Think of the game Twenty Questions: something odd is easy to single out. Nobody tells the model which records were attacks.

Both were allowed about the same number of alerts, so neither one wins just by being louder.

**On the job.** When a tool is proposed, ask what it beats. A plain rule that does as well is cheaper, and you can explain it to an auditor.

**Try it.** Open **Alert review** and judge ten random alerts before you look at the answers. Your score is kept at the bottom.

<details>
<summary><b>Question:</b> The rules scored 0.47 and the model scored 0.45. Did the rules win?</summary>

Barely. Over 30 runs the rules were ahead in 21, and the scores overlap a lot. The fair statement is that the model did not beat the rules, so it has not earned its cost and complexity.
</details>

## Part 9. The page reader

**Why it exists.** The real attacker hid a script on every game page. Facts about a change, such as who made it, cannot show you that. Something has to read the code.

**How it works.** It takes the code that was added to a page and cuts it into chunks of 3 to 5 characters. Rare chunks count more. Then it finds the 5 most similar edits that staff made in the past with an approved ticket. If even the closest ones are not very close, it raises an alert.

**On the job.** This is a good example of AI in a narrow job: it reads one kind of thing, it shows the closest match it knows, and a person decides.

**Try it.** Open **Alert review > Changes to page code**. Compare the added code with the closest past edit and see whether you agree with the alert.

<details>
<summary><b>Question:</b> It missed every bad script saved on the site under a normal name. Why, and what caught those?</summary>

The added line looked just like a normal one. The danger was inside the file it pointed to, and the reader never opens that file. The ticket check caught 98 percent of them without reading anything, because nobody had asked for the change.
</details>

## Part 10. Grading the detectors

**Why it exists.** "97 percent accurate" can mean nothing. On this data, a detector that never raises an alert would be right 97 percent of the time, because 97 percent of the changes are fine. It would also catch nothing.

**How it works.** Here is one month for the rules:

| | Alert | No alert |
|---|---|---|
| **Attack** | 284 caught | 31 missed |
| **Honest change** | 559 false alarms | 9,441 left alone |

- **Recall:** of the attacks, how many were caught? 284 out of 315, or 90 percent.
- **Precision:** of the alerts, how many were real? 284 out of 843, or 34 percent.
- **F1:** one number that is only high when both of those are high. Here it is 0.49.

Two more habits keep the numbers honest. The design was written down before anything was scored, and the test was repeated 30 times because one run can be luck.

**On the job.** Ask anyone selling a detection tool three questions: How common were attacks in your test? How many alerts a day will we get? What did it miss?

**Try it.** Open **Detector scores** and move both sliders. Find the number of alerts per day you would be willing to check.

<details>
<summary><b>Question:</b> The rules are right about 1 alert in 3 here. Why would it be more like 1 in 70 at a real site?</summary>

Attacks are about 3 percent of this test. At a real site they would be far rarer. The detector makes just as many false alarms, but there are fewer real attacks to find among them. At 1 attack in 1,000 changes, about 70 alerts would have to be checked for each real one.
</details>

---

# Trust, cloud, and reporting

## Part 11. AI oversight

**Why it exists.** A model can be wrong in ways nobody notices, and people tend to trust a screen.

**How it works.** The [review](ai-governance.md) follows the four parts of NIST's AI Risk Management Framework: Govern (who is responsible), Map (what it is for and who it affects), Measure (how well it works), and Manage (what to do about problems). The most important rule is short: **the models may raise an alert, and they may never act.** Each model also has a [model card](model-card.md), which works like a food label.

**On the job.** Somebody has to decide whether an AI tool is allowed, for what, and who answers for it. That is a governance question before it is a technical one.

**Try it.** Open **AI oversight** and pick one of the four gaps. Write a "done when" test for it, like the ones in the fix plan.

<details>
<summary><b>Question:</b> In the busy holiday month false alarms nearly doubled, but the standard drift score said everything was fine. What do you watch instead?</summary>

Watch what people feel: alerts per day, and the share that turn out to be real. The drift score looks at one signal at a time. Here several signals each moved a little, and together that was enough.
</details>

## Part 12. The AWS design

**Why it exists.** It shows what it would take to run this for real, without spending anything to find out.

**How it works.** A private storage bucket holds the data. A rented computer trains the model for a few minutes and shuts down. A person checks the model and moves it to an `approved/` folder. A nightly job scores new changes with it. [The design](aws-architecture.md) covers security, cost, and cleanup.

**On the job.** You may not build it, but you will review it. Who can change what? What happens if a key leaks? What does it cost if someone forgets to turn it off?

**Try it.** Run `python aws/local_test.py`. It lays the folders out the way AWS would and runs the same scripts on your own computer.

<details>
<summary><b>Question:</b> Why can't the training job write to the approved folder?</summary>

Nothing should be able to approve itself. If the job could write there, one break-in could train a bad model and approve it too. Splitting a task so no one person or program can do all of it is called separation of duties.
</details>

## Part 13. The dashboard, the reports, and the tests

**Why they exist.** Leaders do not open spreadsheets, and a report with a wrong number loses their trust.

**How they work.** The dashboard and the reports are built from the same data files, so they cannot disagree. The tests check the work itself: every NIST ID must exist in NIST's own list, every risk must link to a real action, and saved results must match the code.

**On the job.** Your reader has five minutes. Start with the decision you need, and keep the proof ready for anyone who asks.

**Try it.** Open `data/grc/risk_register.csv`, change one `SI-10` to `SI-99`, and run the tests. The failure names the control that does not exist. Then change it back.

<details>
<summary><b>Question:</b> The Overview page starts with "Risks too high today" and "Decisions needed." Why not start with the timeline?</summary>

The first question a leader has is "what do you need from me?" The story is there for anyone who wants it, one click away.
</details>

---

## The judgment calls

NIST gives you tables, not answers. These are the calls another analyst might make differently. If you disagree with one, change the file, rebuild the reports, and see what moves.

| The call | What was decided | Why | Where to change it |
|---|---|---|---|
| What counts as confirmed? | The owner said it, Censys saw it directly, or two sources agree independently | One source can be wrong, and an attacker's own files can lie | `data/incident/facts.csv` |
| How much risk is acceptable? | Nothing High or Very High | When this goes wrong, visitors get hurt, not only the site | `APPETITE` in `riskcase/risk.py` |
| How is each risk rated? | One analyst's reading of the public facts | In a real company, the people who own the systems would have to agree | `data/grc/risk_register.csv` |
| What are controls worth when nobody can see them? | Rated low, or marked not known | Guessing high would hide the work to do | `data/grc/control_assessment.csv` and `csf_profile.csv` |
| Does half a fix count? | No | Half a cleanup is how the attacker got back in | `level_today` in `riskcase/risk.py` |
| What sets off a rule? | For example, 90 days unused, or more than 100 changes in an hour | Round numbers a small team could explain | `riskcase/settings.py` |
| How many alerts may the model raise? | About as many as the rules | It is the same review time for the same team | `docs/experiment-design.md` explains it |
| How fast should people respond? | Downloads off in 30 minutes, first notice in 4 hours | Proposals for a small site, not industry standards | `docs/incident-response-plan.md` |

Test settings are different from the rest. If you change one in `settings.py`, run the experiment again and say so in the design page, because changing them after seeing the scores is how results get tuned by accident.

## Words used here

| Word | Meaning |
|---|---|
| **Control** | A protection, such as a second person approving bulk changes |
| **Drift** | The world changes and the model does not |
| **Inherent and residual risk** | Risk before any fix, and what is left after |
| **Least privilege** | Give every person and program only the access it needs |
| **Risk appetite** | How much risk leadership is willing to live with |
| **SQL injection** | Tricking a website into running your text as a database command |
| **Supply chain attack** | Reaching victims through something they already trust |
| **Tabletop exercise** | Talking through a pretend emergency to find the holes in the plan |
| **Web shell** | A small program hidden on a web server that lets an attacker give it commands |
