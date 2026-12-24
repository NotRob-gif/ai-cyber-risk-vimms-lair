"""Builds the risk assessment and the AI review from the registers and the experiment results.

    python -m riskcase.report

The report is written once, as a list of simple blocks (headings, paragraphs, tables). Three
small functions then turn that list into Markdown, a web page, or a Word document. Because
every number is read from the data files, the report cannot drift away from the registers.
"""

import html
import io
import json
import re

import pandas as pd

from riskcase import risk, settings
from riskcase.evaluate import percent

TITLE = "Cyber Risk Assessment: Download Site Supply Chain Attack"
LABEL = (
    "Independent educational case study based on public reports about Vimm's Lair, as of December 24, 2026. "
    "This is not an audit, and nobody at Vimm's Lair has reviewed it."
)
AUTHOR = "Jacob Borton"
CREDIT = "Made by Jacob Borton with assistance from Claude."


# ---------------------------------------------------------------------------
# The report content
# ---------------------------------------------------------------------------
def _pick(table, columns):
    """Choose columns, give them readable names, and write ID lists as "R-01, R-06"."""
    chosen = table[list(columns)].copy()
    for column in {"risks", "source_ids"} & set(chosen.columns):
        chosen[column] = chosen[column].str.replace(";", ", ")
    return chosen.rename(columns=columns)


def _titled(ids, names):
    """A-06 becomes "A-06 Fix the injection flaws in the admin code"."""
    return [f"{i} {names[i]}" for i in ids]


def build_report(status=None):
    """Return the report as a list of (kind, content) blocks.

    status can hold action statuses from the dashboard, for example {"A-01": "Done"}.
    """
    register = risk.load_register()
    actions = risk.load_actions(register)
    if status:
        actions["status"] = actions["action_id"].map(status).fillna(actions["status"])
    controls, csf, incident = risk.load_controls(), risk.load_csf(), risk.load_incident()
    durations = {k: risk.in_words(v) for k, v in risk.incident_durations(incident["timeline"]).items()}
    action_names = dict(zip(actions["action_id"], actions["action"]))
    today = risk.level_today(register, dict(zip(actions["action_id"], actions["status"])))

    before, after = register["level"].value_counts(), register["residual_level"].value_counts()
    above = int(before.get("Very High", 0) + before.get("High", 0))
    repeats = pd.read_csv(settings.RESULTS / "repeated_summary.csv").query("month == 'Ordinary month'").set_index("detector")
    summary = json.loads((settings.RESULTS / "summary.json").read_text(encoding="utf-8"))
    tickets = pd.read_csv(settings.RESULTS / "ticket_experiment.csv").set_index(["ticket_rate", "policy", "detector"])
    usual = tickets.loc[(0.92, "R3 is a medium rule", "Rules")]
    strict = tickets.loc[(0.995, "R3 is a high rule", "Rules")]
    page = pd.read_csv(settings.RESULTS / "page_summary.csv").query("training == 'Approved edits only'").set_index("detector")

    b = [("title", TITLE), ("note", LABEL), ("p", CREDIT)]

    # 1 ----------------------------------------------------------------------
    b += [
        ("h1", "1. Executive summary"),
        ("p", f"**Bottom line.** A download site attacked this way carries {above} risks above what a business should "
              f"accept: {before.get('Very High', 0)} Very High and {before.get('High', 0)} High. The {len(actions)} "
              f"actions in this plan bring all {len(register)} risks down to Moderate or Low."),
        ("p", f"**What happened.** On December 21, 2026, an attacker directing an AI agent broke into Vimm's Lair and made "
              f"its downloads serve malware. Bad files were reaching visitors {durations['Database rights to first bad download']} "
              f"after the break-in. The first cleanup did not hold, and they returned "
              f"{durations['First cleanup until bad downloads returned']} later."),
        ("p", "**What to fix first.**"),
        ("list", [
            "**Close the way in.** Fix the injection flaws and give the website a limited database account (A-06, A-07).",
            "**Make swapped files impossible to miss.** Keep a signed list of approved files and check it from a separate server (A-10, A-11).",
            "**Do not reopen early.** Rebuild, reset every privileged login, and check every file first (A-02, A-03, A-04).",
        ]),
        ("p", "**Decisions needed from leadership.**"),
        ("list", [
            "Approve the risk appetite in section 4: nothing High or Very High is acceptable.",
            "Agree that downloads stay off until the all-clear checklist in the response plan is complete.",
            "Fund a second administrator and one independent security test.",
        ]),
    ]

    # 2 ----------------------------------------------------------------------
    b += [
        ("h1", "2. Scope and evidence"),
        ("p", "**What was assessed.** A download site modeled on the public reports about Vimm's Lair: its website, "
              "database, download servers, staff accounts, and the visitors who trust it."),
        ("p", "**What was not.** Nobody outside can see the real site's internal controls. Where the public record is silent, "
              "this report says so instead of guessing. Whether the site's content is lawful to share is out of scope."),
        ("p", "Every fact carries a status:"),
        ("table", pd.DataFrame([
            ["Confirmed", "The owner said it, Censys observed it directly, or two sources support it independently"],
            ["Reported", "One source says so, or it comes from the attacker's own files"],
            ["Assumption", "A reading of the reported facts that may be wrong"],
            ["Hypothetical", "Made up for the exercise"],
            ["Unknown", "Nobody has published an answer"],
            ["Simulated", "Measured in this project on synthetic data"],
        ], columns=["Status", "Meaning"])),
    ]

    # 3 ----------------------------------------------------------------------
    timeline = incident["timeline"].copy()
    timeline["When (UTC)"] = [
        t.strftime("%b %d") if p == "day" else ("about " if p == "about" else "") + t.strftime("%b %d, %H:%M")
        for t, p in zip(timeline["time_utc"], timeline["precision"])
    ]
    b += [
        ("h1", "3. Incident timeline"),
        ("table", _pick(timeline, {"When (UTC)": "When (UTC)", "event": "What happened", "status": "Status", "source_ids": "Sources"})),
        ("p", "**How long things took**"),
        ("table", pd.DataFrame(durations.items(), columns=["Measure", "Time"])),
        ("p", "The owner wrote that the first wave lasted about an hour. Censys and a moderator put it at "
              f"{durations['First wave of bad downloads']}. This report uses the longer figure."),
    ]

    # 4 ----------------------------------------------------------------------
    b += [
        ("h1", "4. How risks were rated"),
        ("p", "Ratings follow [NIST SP 800-30 Rev. 1](https://csrc.nist.gov/pubs/sp/800/30/r1/final)."),
        ("numbers", [
            "**Will it start, and will it do harm?** Each gets a rating from Very Low to Very High. NIST Table G-5 combines the two into one likelihood.",
            "**How bad would it be?** That is the impact, on the same scale.",
            "**NIST Table I-2 combines likelihood and impact** into the risk level.",
        ]),
        ("p", "**Inherent risk** gives no credit to any control. **Residual risk** is what should be left once the linked actions "
              "are finished and working. Controls rarely change whether someone attacks, so for attacker risks the chance of an "
              "attack starting stays the same. Only the chance of harm and the impact come down."),
        ("p", "The score (likelihood times impact, 1 to 25) only sorts risks inside a level. The level is what decisions use."),
        ("p", "**NIST Table I-2: risk level**"),
        ("table", pd.DataFrame([[row, *risk.RISK_LEVEL[row]] for row in reversed(risk.LEVELS)],
                               columns=["Likelihood", *[f"{level} impact" for level in risk.LEVELS]])),
        ("p", "**Proposed risk appetite**"),
        ("table", pd.DataFrame([[level, risk.APPETITE[level]] for level in reversed(risk.LEVELS)], columns=["Level", "Decision"])),
    ]

    # 5 ----------------------------------------------------------------------
    b += [
        ("h1", "5. Risk register"),
        ("p", f"Before treatment: {_counts(before)}. After treatment: {_counts(after)}."),
        ("table", _pick(register, {"risk_id": "ID", "title": "Risk", "level": "Inherent", "score": "Score",
                                   "residual_level": "Residual", "residual_score": "Score after", "owner": "Owner"})),
        ("p", "Details for each risk are in Appendix A."),
    ]

    # 6 ----------------------------------------------------------------------
    by_function = csf.groupby("function", sort=False).agg(
        Outcomes=("subcategory_id", "size"), Current=("current", "mean"), Target=("target", "mean")).round(1).reset_index()
    findings = controls["finding"].value_counts()
    b += [
        ("h1", "6. Control assessment"),
        ("h2", "NIST Cybersecurity Framework 2.0"),
        ("p", "Each outcome is rated from 0 (not in place) to 3 (in place and tested). Current ratings lean on assumptions, "
              "because most controls cannot be seen from outside."),
        ("table", by_function.rename(columns={"function": "Function", "Current": "Average today", "Target": "Average target"})),
        ("p", "The full profile is in Appendix C."),
        ("h2", "NIST SP 800-53 Rev. 5"),
        ("p", f"Of {len(controls)} controls reviewed, public evidence points to a gap in {findings.get('Gap', 0)}, shows "
              f"{findings.get('Partly working', 0)} partly working, and says nothing about {findings.get('Not known', 0)}. "
              "\"Not known\" is a real answer: it is the list of questions an auditor would ask first."),
        ("p", "The full list is in Appendix B."),
    ]

    # 7 ----------------------------------------------------------------------
    b += [("h1", "7. Remediation roadmap"),
          ("p", "Actions are grouped by deadline, then sorted by the worst risk they reduce and the least effort. "
                "Progress shown here is simulated.")]
    for phase in risk.PHASES:
        rows = actions[actions["phase"] == phase]
        b += [("h2", phase), ("table", _pick(rows, {
            "action_id": "ID", "action": "Action", "effort": "Effort", "owner": "Owner", "risks": "Risks",
            "done_when": "Done when", "status": "Status"}))]
    treated = int(today["treated"].sum())
    b += [("p", f"A risk only moves to its residual level when every linked action is done. Right now that is {treated} of {len(register)}.")]

    # 8 ----------------------------------------------------------------------
    r, m = repeats.loc["Rules"], repeats.loc["Isolation Forest"]
    wins = summary["repeats"]["runs"] - summary["repeats"]["runs_where_model_had_higher_f1"]
    b += [
        ("h1", "8. Can monitoring catch this?"),
        ("p", "A simulated site was used to compare nine plain rules with a machine learning model (Isolation Forest). "
              f"Averages over {summary['repeats']['runs']} runs:"),
        ("table", pd.DataFrame([
            [name, percent(x.precision_mean), percent(x.recall_mean), f"{x.f1_mean:.2f}", f"{x.alerts_per_day_mean:.0f}"]
            for name, x in (("Rules", r), ("Isolation Forest", m))],
            columns=["Detector", "Alerts that were real", "Attack records caught", "F1", "Alerts per day"])),
        ("list", [
            f"The rules scored higher in {wins} of {summary['repeats']['runs']} runs, by a small margin.",
            f"Reliable change tickets helped more. When 99.5 percent of real changes had a ticket, a stricter rule caught "
            f"{percent(strict.recall_mean)} of attack records instead of {percent(usual.recall_mean)}, with the same "
            f"{strict.alerts_per_day_mean:.0f} alerts a day.",
            f"A second model that reads the code added to web pages did better. It caught {percent(page.recall_mean['Page reader'])} of "
            f"tampered pages, against {percent(page.recall_mean['Page rules'])} for page rules, but it missed every script stored on the "
            "site under a normal name.",
            "Recommendation: start with rules, tickets, and outside file checks. Pilot the models later, as a second line only.",
        ]),
        ("p", "These numbers come from synthetic data and show what is possible, not what a real site would get."),
    ]

    # 9 ----------------------------------------------------------------------
    b += [
        ("h1", "9. Limits of this assessment"),
        ("list", [
            "It uses public sources only. The owner has not said how the attacker got in, so the entry point rests on one company's analysis.",
            "Many numbers come from the attacker's own files, which Censys read but did not check against the victims' systems.",
            "Ratings are judgment calls. Another analyst could reasonably move some of them one step up or down.",
            "Residual ratings assume every action is finished and works. That has to be tested, not trusted.",
            "The incident was still unfolding on December 24, 2026. New facts may change this report.",
        ]),
    ]

    # Appendices --------------------------------------------------------------
    b += [("h1", "Appendix A. Risk details")]
    for x in register.itertuples():
        b += [
            ("h2", f"{x.risk_id} {x.title}"),
            ("p", x.statement),
            ("list", [
                f"**Weakness:** {x.weakness}",
                f"**Evidence:** {x.evidence}" + (f" ({', '.join(risk.split_ids(x.fact_ids))})" if x.fact_ids else ""),
                f"**Inherent: {x.level}.** Starts: {x.start}. Does harm: {x.harm}. Impact: {x.impact}. {x.why}",
                f"**Residual: {x.residual_level}.** Starts: {x.residual_start}. Does harm: {x.residual_harm}. "
                f"Impact: {x.residual_impact}. {x.residual_why}",
                f"**Response:** {x.treatment}. Owner: {x.owner}",
                f"**Actions:** {'; '.join(_titled(risk.split_ids(x.actions), action_names))}",
                f"**Controls:** {', '.join(risk.split_ids(x.controls))}. CSF: {', '.join(risk.split_ids(x.csf))}",
                f"**Warning sign to track:** {x.warning_sign}",
            ]),
        ]
    b += [
        ("h1", "Appendix B. SP 800-53 controls"),
        ("table", _pick(controls, {"control_id": "Control", "title": "NIST title", "what_it_means_here": "What it means here",
                                   "finding": "Finding", "evidence": "Evidence", "basis": "Why"})),
        ("h1", "Appendix C. CSF 2.0 profile"),
        ("table", _pick(csf, {"subcategory_id": "Outcome", "outcome": "NIST wording", "current": "Today", "target": "Target",
                              "evidence": "Evidence", "basis": "Why"})),
        ("h1", "Appendix D. Sources"),
        ("table", pd.DataFrame([[s.source_id, f"[{s.source}]({s.url})", s.kind, s.published] for s in incident["sources"].itertuples()],
                               columns=["ID", "Source", "Kind", "Published"])),
    ]
    return b


def _counts(levels):
    return ", ".join(f"{levels[level]} {level}" for level in reversed(risk.LEVELS) if level in levels)


# ---------------------------------------------------------------------------
# Turning the blocks into files
# ---------------------------------------------------------------------------
INLINE = re.compile(r"\*\*(?P<bold>.+?)\*\*|\[(?P<text>[^\]]+)\]\((?P<url>[^)]+)\)")


def _pieces(text):
    """Split text into (kind, text, url) pieces so bold and links work in every format."""
    text, position = str(text), 0
    for match in INLINE.finditer(text):
        if match.start() > position:
            yield "plain", text[position:match.start()], None
        if match["bold"]:
            yield "bold", match["bold"], None
        else:
            yield "link", match["text"], match["url"]
        position = match.end()
    if position < len(text):
        yield "plain", text[position:], None


def to_markdown(blocks):
    lines = []
    for kind, content in blocks:
        if kind == "title":
            lines += [f"# {content}", ""]
        elif kind in ("h1", "h2"):
            lines += [f"{'##' if kind == 'h1' else '###'} {content}", ""]
        elif kind == "note":
            lines += [f"> {content}", ""]
        elif kind == "p":
            lines += [content, ""]
        elif kind in ("list", "numbers"):
            lines += [f"{'-' if kind == 'list' else f'{i}.'} {item}" for i, item in enumerate(content, 1)] + [""]
        elif kind == "table":
            clean = content.astype(str).map(lambda cell: cell.replace("|", "\\|"))
            lines.append("| " + " | ".join(clean.columns) + " |")
            lines.append("|" + "---|" * len(clean.columns))
            lines += ["| " + " | ".join(row) + " |" for row in clean.to_numpy()] + [""]
    return "\n".join(lines).rstrip() + "\n"


CSS = """
body{font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:#191919;background:#fff;max-width:1000px;margin:40px auto;padding:0 24px}
h1{font-size:30px;line-height:1.2;margin:0 0 12px}h2{font-size:22px;margin:40px 0 10px}h3{font-size:17px;margin:26px 0 8px}
.note{border-left:4px solid #257de0;background:#f3f8fe;padding:10px 14px;margin:14px 0}
table{border-collapse:collapse;width:100%;font-size:14px;margin:12px 0 20px}th,td{text-align:left;vertical-align:top;padding:7px 9px;border-bottom:1px solid #e7e7e7}
th{border-bottom:2px solid #c2c2c2}a{color:#1b64be}.level{display:inline-block;padding:1px 8px;border-radius:10px;white-space:nowrap}
.very-high{background:#f7cfcf}.high{background:#fbdccd}.moderate{background:#fdeec4}.low{background:#d3f0d8}.very-low{background:#edf7ee}
@media print{body{margin:0;max-width:none;font-size:12px}table{font-size:10.5px}tr{break-inside:avoid}h2,h3{break-after:avoid}}
"""


def to_html(blocks):
    def inline(text):
        out = []
        for kind, part, url in _pieces(text):
            part = html.escape(part)
            out.append({"bold": f"<strong>{part}</strong>", "link": f'<a href="{html.escape(url or "")}">{part}</a>'}.get(kind, part))
        return "".join(out)

    def cell(value):
        if value in risk.LEVELS:
            return f'<span class="level {value.lower().replace(" ", "-")}">{value}</span>'
        return inline(value)

    body = []
    for kind, content in blocks:
        if kind == "table":
            head = "".join(f"<th>{html.escape(str(c))}</th>" for c in content.columns)
            rows = "".join("<tr>" + "".join(f"<td>{cell(v)}</td>" for v in row) + "</tr>" for row in content.to_numpy())
            body.append(f"<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>")
        elif kind in ("list", "numbers"):
            tag = "ul" if kind == "list" else "ol"
            body.append(f"<{tag}>" + "".join(f"<li>{inline(i)}</li>" for i in content) + f"</{tag}>")
        else:
            tag = {"title": "h1", "h1": "h2", "h2": "h3", "p": "p", "note": 'p class="note"'}[kind]
            body.append(f"<{tag}>{inline(content)}</{tag.split()[0]}>")
    return (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>{html.escape(TITLE)}</title>'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style></head>'
            f"<body>{''.join(body)}</body></html>\n")


def to_word(blocks):
    """Return the report as the bytes of a .docx file."""
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor

    fills = {"Very High": "F7CFCF", "High": "FBDCCD", "Moderate": "FDEEC4", "Low": "D3F0D8", "Very Low": "EDF7EE"}
    # Columns that hold long text get more room than ones holding an ID or a rating.
    wide = {"What happened": 4, "Meaning": 6, "Decision": 6, "Risk": 3.5, "Action": 3.5, "Done when": 3.5, "Why": 3.5,
            "NIST wording": 5, "NIST title": 2.5, "What it means here": 3, "Source": 6, "Measure": 4, "Risks": 1.3, "Owner": 1.6,
            "Detector": 2, "When (UTC)": 1.6, "Sources": 1.2, "Evidence": 1.5, "Status": 1.4, "Published": 1.4, "Kind": 1.4,
            "Today": 0.8, "Target": 0.8, "Score": 0.8, "ID": 0.8,
            "Framework ID": 1.4, "Question": 2.6, "Answer": 4.5, "Next step": 2.6, "What to check": 2, "Warning line": 2.2, "What to do": 3,
            "Job": 3, "Who it would be": 2}

    document = Document()
    document.settings.element.find(qn("w:zoom")).set(qn("w:percent"), "100")
    section = document.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE                       # the tables need the width
    section.page_width, section.page_height = Inches(11), Inches(8.5)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(section, side, Inches(0.8))
    usable = 11 - 1.6
    document.core_properties.title, document.core_properties.author = TITLE, AUTHOR

    def style(name, size, before, after, bold=False):
        s = document.styles[name]
        s.font.name, s.font.size, s.font.bold, s.font.color.rgb = "Calibri", Pt(size), bold, RGBColor(0x19, 0x19, 0x19)
        fonts = s.element.get_or_add_rPr().get_or_add_rFonts()
        for attribute in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            fonts.attrib.pop(qn(attribute), None)
        s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(after)

    style("Normal", 11, 0, 6)
    style("Title", 24, 0, 8, bold=True)
    style("Heading 1", 17, 20, 6, bold=True)
    style("Heading 2", 13, 14, 4, bold=True)
    for name in ("List Bullet", "List Number"):
        style(name, 11, 0, 3)

    def write(paragraph, text, size=None, bold=False):
        for kind, part, url in _pieces(text):
            if kind == "link":
                link = OxmlElement("w:hyperlink")
                link.set(qn("r:id"), document.part.relate_to(
                    url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True))
                run = paragraph.add_run(part)
                run.font.color.rgb, run.font.underline = RGBColor(0x1B, 0x64, 0xBE), True
                link.append(run._r)
                paragraph._p.append(link)
            else:
                run = paragraph.add_run(part)
                run.bold = True if (bold or kind == "bold") else None
            if size:
                run.font.size = Pt(size)

    def shade(cell, color):
        fill = OxmlElement("w:shd")
        for key, value in (("val", "clear"), ("color", "auto"), ("fill", color)):
            fill.set(qn(f"w:{key}"), value)
        cell._tc.get_or_add_tcPr().append(fill)

    def light_borders(table):
        borders = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            line = OxmlElement(f"w:{side}")
            for key, value in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", "D0D0D0")):
                line.set(qn(f"w:{key}"), value)
            borders.append(line)
        table._tbl.tblPr.find(qn("w:tblLayout")).addprevious(borders)   # Word expects this order

    def add_table(content):
        weights = [wide.get(str(c), 1) for c in content.columns]
        widths = [Inches(usable * w / sum(weights)) for w in weights]
        table = document.add_table(rows=1, cols=len(content.columns))
        table.style, table.autofit = "Table Grid", False
        repeat = OxmlElement("w:tblHeader")
        table.rows[0]._tr.get_or_add_trPr().append(repeat)          # repeat the header row on every page
        for cell, name in zip(table.rows[0].cells, content.columns):
            write(cell.paragraphs[0], str(name), size=9.5, bold=True)
            shade(cell, "EFEFEF")
        for row in content.to_numpy():
            cells = table.add_row().cells
            for cell, value in zip(cells, row):
                write(cell.paragraphs[0], value, size=9.5)
                if value in fills:
                    shade(cell, fills[value])
        light_borders(table)
        small = len(content) <= 9                                   # keep small tables on one page
        for i, row in enumerate(table.rows):
            row._tr.get_or_add_trPr().insert(0, OxmlElement("w:cantSplit"))
            for cell, width in zip(row.cells, widths):
                cell.width = width
                cell.paragraphs[0].paragraph_format.space_after = Pt(2)
                if small and i < len(content):
                    cell.paragraphs[0].paragraph_format.keep_with_next = True
        for column, width in zip(table.columns, widths):
            column.width = width
        document.add_paragraph().paragraph_format.space_after = Pt(4)

    for i, (kind, content) in enumerate(blocks):
        introduces_table = i + 1 < len(blocks) and blocks[i + 1][0] in ("table", "list", "numbers")
        if kind == "table":
            add_table(content)
        elif kind in ("list", "numbers"):
            for item in content:
                write(document.add_paragraph(style="List Bullet" if kind == "list" else "List Number"), item)
        elif kind == "title":
            document.add_paragraph(content, style="Title")
        elif kind in ("h1", "h2"):
            document.add_heading(content, level=1 if kind == "h1" else 2)
        else:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.keep_with_next = introduces_table
            write(paragraph, content)

    stream = io.BytesIO()
    document.save(stream)
    return stream.getvalue()


def main():
    from riskcase.ai_review import build_ai_review
    from riskcase.summary import build_summary, to_page

    blocks = build_report()
    docs = settings.ROOT / "docs"
    (docs / "grc-assessment.md").write_text(to_markdown(blocks), encoding="utf-8", newline="\n")
    (docs / "ai-governance.md").write_text(to_markdown(build_ai_review()), encoding="utf-8", newline="\n")
    (docs / "one-page-summary.md").write_text(to_markdown(build_summary()), encoding="utf-8", newline="\n")
    exports = settings.ROOT / "exports"
    exports.mkdir(exist_ok=True)
    (exports / "grc-assessment.html").write_text(to_html(blocks), encoding="utf-8", newline="\n")
    (exports / "grc-assessment.docx").write_bytes(to_word(blocks))
    (exports / "one-page-summary.html").write_text(to_page(), encoding="utf-8", newline="\n")
    print("Wrote one-page-summary.md, grc-assessment.md, and ai-governance.md in docs/, and copies to print or send in exports/")


if __name__ == "__main__":
    main()
