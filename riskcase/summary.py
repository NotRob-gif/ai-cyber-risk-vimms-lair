"""Builds the one-page summary from the same registers and results as the full report.

    python -m riskcase.report     writes this one too

docs/one-page-summary.pdf is exports/one-page-summary.html printed to PDF on Letter paper.
"""

import html

import pandas as pd

from riskcase import report, risk, settings
from riskcase.evaluate import percent

TITLE = "The Vimm's Lair attack: cyber risk on one page"
NOTE = "Educational case study from public sources, as of December 24, 2026. This is not an audit of Vimm's Lair."
SHEET_NOTE = "Educational case study from public sources, as of December 24, 2026. Not an audit of Vimm's Lair."  # leaves room for the byline
BYLINE = "By Jacob Borton."


def content():
    """Every sentence and number on the page. The numbers are read from the data files."""
    register = risk.load_register()
    actions = risk.load_actions(register)
    deadline = actions.set_index("action_id")["phase"]
    times = {name: risk.in_words(t) for name, t in risk.incident_durations(risk.load_incident()["timeline"]).items()}
    before, after = (register[c].value_counts().reindex(risk.LEVELS, fill_value=0) for c in ("level", "residual_level"))
    changes = pd.read_csv(settings.RESULTS / "repeated_summary.csv").query("month == 'Ordinary month'").set_index("detector")
    pages = pd.read_csv(settings.RESULTS / "page_summary.csv").query("training == 'Approved edits only'").set_index("detector")

    scores = [
        ("Plain rules, watching changes to files and links", changes.loc["Rules"]),
        ("Machine learning, watching the same changes", changes.loc["Isolation Forest"]),
        ("Plain rules, reading page code", pages.loc["Page rules"]),
        ("Machine learning, reading page code", pages.loc["Page reader"]),
    ]
    return {
        "bottom": f"**Bottom line:** a download site attacked this way carries **{before['Very High'] + before['High']} risks that are too high "
                  f"to accept.** The {len(actions)} fixes in the full plan bring all {len(register)} risks down to Moderate or Low.",
        "happened": [
            "On December 21, 2026, an attacker directing an AI agent broke in. Censys reports that the way in was SQL injection.",
            f"Malware was reaching visitors **{times['Database rights to first bad download']}** later.",
            f"The first cleanup missed other ways back in. Bad downloads returned **{times['First cleanup until bad downloads returned']}** later.",
            f"Visitors were at risk for **{times['Whole risk window for visitors']}**.",
        ],
        "before": before, "after": after,
        "fixes": [
            f"**{deadline['A-02']}:** rebuild the servers, reset every admin login, and check every file.",
            f"**{deadline['A-06']}:** fix the injection flaws and give the website a limited database account.",
            f"**{deadline['A-11']}:** check served files against a signed list, from a separate server.",
            f"**{deadline['A-12']}:** require a ticket for every change.",
        ],
        "scores": pd.DataFrame([(name, percent(s["recall_mean"]), percent(s["precision_mean"])) for name, s in scores],
                               columns=["Detector", "Attacks caught", "Alerts that were real"]),
        "scores_note": "Averages over 30 runs on simulated data.",
        "advice": "Start with rules and tickets. Try machine learning on page code only, with a person checking every alert.",
        "decisions": [
            "Agree that no High or Very High risk is acceptable.",
            "Keep downloads off until the all-clear checklist is done.",
            "Fund a second administrator and an outside security test.",
        ],
        "limits": "This uses public sources only. The owner has not said how the attacker got in, so that part rests on Censys. "
                  "The detection data is simulated, and nothing was tested on a real site.",
        "methods": "NIST SP 800-30, SP 800-53, SP 800-61 Rev. 3, CSF 2.0, and AI RMF 1.0.",
    }


def build_summary():
    """The page as blocks, for the Markdown version on GitHub."""
    c = content()
    levels = pd.DataFrame([(level, c["before"][level], c["after"][level]) for level in ("Very High", "High", "Moderate", "Low")],
                          columns=["Risk level", "Before any fix", "After every fix"])
    return [
        ("title", TITLE), ("note", f"{NOTE} [Get this page as a PDF](one-page-summary.pdf)."), ("p", c["bottom"]),
        ("h1", "What happened"), ("list", c["happened"]),
        ("h1", "The risks"), ("table", levels),
        ("h1", "What to fix first"), ("numbers", c["fixes"]),
        ("h1", "Decisions needed"), ("list", c["decisions"]),
        ("h1", "Can software catch this?"), ("table", c["scores"]), ("p", f"{c['scores_note']} {c['advice']}"),
        ("h1", "Limits"), ("p", c["limits"]),
        ("p", f"**Methods:** {c['methods']} The [full assessment](grc-assessment.md) has the details."),
        ("p", report.CREDIT),
    ]


CSS = """
@page{size:Letter;margin:0}*{box-sizing:border-box}
body{margin:0 auto;width:8.5in;padding:.55in .65in .45in;font:11pt/1.38 Calibri,Carlito,"Segoe UI",Arial,sans-serif;color:#191919;background:#fff}
h1{font-size:23pt;line-height:1.15;margin:0 0 4pt}h2{font-size:14pt;margin:0 0 5pt}h2 span{font-size:11pt;font-weight:400;color:#5c5c5c;margin-left:6pt}p{margin:0}
.note{font-size:11pt;color:#5c5c5c;margin-bottom:12pt}.bottom{background:#eaf3fe;border-left:4px solid #257de0;padding:9pt 12pt;font-size:13pt;margin-bottom:15pt}
.columns{display:grid;grid-template-columns:1fr 1fr;gap:15pt 26pt}ul,ol{margin:0;padding-left:15pt}li{margin-bottom:4pt}
.bar{display:flex;gap:2px;margin:3pt 0 8pt}.bar div{padding:5pt 0;text-align:center;font-size:11pt;white-space:nowrap}.label{font-size:11pt;color:#5c5c5c}
.very-high{background:#f3b4b4}.high{background:#f9cdb8}.moderate{background:#fce3a1}.low{background:#b9e6c0}
.wide{margin-top:13pt}table{border-collapse:collapse;width:100%;font-size:11pt;margin:2pt 0 6pt}th,td{text-align:left;padding:4pt 8pt 4pt 0;border-bottom:1px solid #dedede}
th{border-bottom:1.5px solid #8a8a8a;font-weight:600}th+th,td+td{text-align:right;width:1.55in;padding-right:0}
footer{margin-top:13pt;padding-top:8pt;border-top:1px solid #c2c2c2;font-size:10.5pt;color:#5c5c5c}
"""


def to_page():
    """The page as one sheet of paper, ready to print."""
    c = content()

    def rich(text):
        return "".join(f"<strong>{html.escape(part)}</strong>" if kind == "bold" else html.escape(part) for kind, part, _ in report._pieces(text))

    def items(tag, lines):
        return f"<{tag}>" + "".join(f"<li>{rich(line)}</li>" for line in lines) + f"</{tag}>"

    def bar(label, counts):
        parts = "".join(f'<div class="{level.lower().replace(" ", "-")}" style="flex:{counts[level]}">{counts[level]} {level}</div>'
                        for level in reversed(risk.LEVELS) if counts[level])
        return f'<div class="label">{label}</div><div class="bar">{parts}</div>'

    head = "".join(f"<th>{name}</th>" for name in c["scores"].columns)
    rows = "".join("<tr>" + "".join(f"<td>{html.escape(cell)}</td>" for cell in row) + "</tr>" for row in c["scores"].to_numpy())
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>{html.escape(TITLE)}</title><style>{CSS}</style></head><body>
<h1>{html.escape(TITLE)}</h1><p class="note"><strong>{BYLINE}</strong> {html.escape(SHEET_NOTE)}</p>
<p class="bottom">{rich(c["bottom"])}</p>
<div class="columns">
<section><h2>What happened</h2>{items("ul", c["happened"])}</section>
<section><h2>What to fix first</h2>{items("ol", c["fixes"])}</section>
<section><h2>The {c["before"].sum()} risks</h2>{bar("Before any fix", c["before"])}{bar("After every fix", c["after"])}</section>
<section><h2>Decisions needed</h2>{items("ul", c["decisions"])}</section>
</div>
<section class="wide"><h2>Can software catch this? <span>{rich(c["scores_note"])}</span></h2><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>
<p>{rich(c["advice"])}</p></section>
<section class="wide"><h2>Limits</h2><p>{rich(c["limits"])}</p></section>
<footer><p>Methods: {html.escape(c["methods"])}</p>
<p>Full project: github.com/NotRob-gif/ai-cyber-risk-vimms-lair</p></footer>
</body></html>
"""
