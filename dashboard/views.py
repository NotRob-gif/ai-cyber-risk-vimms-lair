"""One function per dashboard page.

The pages only show things. All of the math lives in riskcase/, where it is tested.
"""

import io
import json
import zipfile

import pandas as pd
import streamlit as st

from dashboard import charts
from riskcase import evaluate, report, risk, settings
from riskcase.ai_review import build_ai_review, load_review
from riskcase.figures import SCENARIO_NAMES

QUIET = {"displayModeBar": False}
TALL = 72                                 # row height, in pixels, for tables with sentences in them
STATUS_CHOICES = ["Not started", "In progress", "Done"]
TAMPERING_NAMES = {
    "outside_script": "Script from an outside site",
    "hidden_script": "Hidden scrambled script",
    "link_swap": "Download link swapped",
    "redirect": "Automatic redirect",
    "invisible_link": "Invisible link over the page",
    "picture_trick": "Script in a broken picture",
    "form_swap": "Download button sent elsewhere",
    "blends_in": "Bad script with a normal name",
}


# ---------------------------------------------------------------------------
# Loading and small helpers
# ---------------------------------------------------------------------------
@st.cache_data
def load_registers():
    register = risk.load_register()
    return register, risk.load_actions(register), risk.load_controls(), risk.load_csf(), risk.load_incident()


@st.cache_data
def load_result(name):
    return pd.read_csv(settings.RESULTS / f"{name}.csv", keep_default_na=False)


@st.cache_data
def load_summary(name):
    return json.loads((settings.RESULTS / f"{name}.json").read_text(encoding="utf-8"))


def current_status():
    """Action statuses. They start from the data file and change when someone edits the fix tracker."""
    if "status" not in st.session_state:
        actions = load_registers()[1]
        st.session_state["status"] = dict(zip(actions["action_id"], actions["status"]))
    return st.session_state["status"]


def color_levels(table, columns):
    """Give risk levels their color. The word is always there too, so color is never the only clue."""
    def paint(value):
        return f"background-color: {charts.TINT[value]}; color: {charts.DARK}" if value in charts.TINT else ""
    return table.style.map(paint, subset=columns)


def simulated(text="All records on this page are simulated. No real site, account, or person is shown."):
    st.info(text, icon=":material/science:")


def short_time(words):
    """25 hours 15 minutes becomes 25 h 15 min, so it fits in a tile."""
    for long, short in ((" hours", " h"), (" hour", " h"), (" minutes", " min"), (" minute", " min")):
        words = words.replace(long, short)
    return words


def bullet_list(items):
    st.markdown("\n".join(f"- {item}" for item in items))


# ---------------------------------------------------------------------------
# Risk pages
# ---------------------------------------------------------------------------
def overview():
    register, actions, controls, _, incident = load_registers()
    status = current_status()
    today = risk.level_today(register, status)
    too_high = ["Very High", "High"]
    above_now = int(today["level_today"].isin(too_high).sum())
    done = sum(value == "Done" for value in status.values())

    st.title("Cyber risk overview")
    st.markdown("A download site attacked the way Vimm's Lair was in December 2026: what could go wrong, how bad it is, and what to fix first.")

    a, b, c, d = st.columns(4)
    a.metric("Risks too high today", f"{above_now} of {len(register)}", border=True, help="Rated High or Very High, which is more than the proposed risk appetite allows.")
    b.metric("Too high after every fix", f"{int(register['residual_level'].isin(too_high).sum())} of {len(register)}", border=True)
    c.metric("Fixes done (simulated)", f"{done} of {len(status)}", border=True)
    d.metric("Controls with a known gap", f"{int((controls['finding'] == 'Gap').sum())} of {len(controls)}", border=True,
             help="Based on public evidence. Another group of controls cannot be judged from outside.")

    left, right = st.columns([3, 2], gap="large")
    with left:
        st.subheader("Where the risks sit")
        st.plotly_chart(charts.level_bars([
            ("Before any fix", register["level"].value_counts()),
            ("Today", today["level_today"].value_counts()),
            ("After every fix", register["residual_level"].value_counts()),
        ]), config=QUIET, key="overview_levels")
        st.caption("A risk only moves when every fix linked to it is done. Half a fix gets no credit.")
    with right:
        st.subheader("Decisions needed")
        bullet_list([
            "Approve the risk appetite: nothing High or Very High is acceptable.",
            "Keep downloads off until the all-clear checklist is complete.",
            "Fund a second administrator and one independent security test.",
        ])
        times = {k: risk.in_words(v) for k, v in risk.incident_durations(incident["timeline"]).items()}
        st.subheader("Why speed matters")
        st.markdown(f"Bad files were reaching visitors **{times['Database rights to first bad download']}** after the break-in. "
                    f"They came back **{times['First cleanup until bad downloads returned']}** after the first cleanup.")

    st.subheader("Fix these next")
    todo = actions[actions["action_id"].map(status) != "Done"].head(6)
    table = todo.assign(status=todo["action_id"].map(status))[["action_id", "action", "phase", "effort", "owner", "highest_risk", "status"]]
    st.dataframe(color_levels(table, ["highest_risk"]), hide_index=True, column_config={
        "action_id": st.column_config.TextColumn("ID", width=52), "action": st.column_config.TextColumn("Fix", width=395),
        "phase": st.column_config.TextColumn("Deadline", width=100), "effort": st.column_config.TextColumn("Effort", width=66),
        "owner": st.column_config.TextColumn("Owner", width=110), "highest_risk": st.column_config.TextColumn("Worst risk", width=85),
        "status": st.column_config.TextColumn("Status", width=92)})


def incident():
    data = load_registers()[4]
    st.title("What happened")
    st.markdown("Public facts about the December 2026 attack on Vimm's Lair, as of December 24, 2026. "
                "Every row says how well it is supported.")

    times = {k: risk.in_words(v) for k, v in risk.incident_durations(data["timeline"]).items()}
    a, b, c = st.columns(3)
    a.metric("Break-in to first bad download", short_time(times["Database rights to first bad download"]), border=True)
    b.metric("Cleanup until it came back", short_time(times["First cleanup until bad downloads returned"]), border=True)
    c.metric("Risk window for visitors", short_time(times["Whole risk window for visitors"]), border=True)

    how, when, facts, sources = st.tabs(["How it worked and how to prevent it", "Timeline", "Facts", "Sources"])
    with how:
        st.markdown("Break any link in this chain and the attack stops, or does far less damage.")
        for step in data["attack_path"].itertuples():
            with st.expander(f"**{step.step}. {step.name}**", expanded=step.step == 1):
                st.markdown(step.what_happened)
                left, right = st.columns(2)
                left.markdown(f"**The weakness**  \n{step.weakness}")
                left.markdown(f"**How to notice it**  \n{step.detect}")
                right.markdown(f"**How to prevent it**  \n{step.prevent}")
                right.markdown(f"**NIST controls:** {', '.join(risk.split_ids(step.controls))}  \n"
                               f"**Fixes:** {', '.join(risk.split_ids(step.actions))}  \n**ATT&CK:** {step.techniques}")
                st.caption(f"{step.status}. Sources: {', '.join(risk.split_ids(step.source_ids))}")
    with when:
        table = data["timeline"].assign(
            Central=data["timeline"]["time_central"].dt.strftime("%b %d, %I:%M %p"),
            UTC=data["timeline"]["time_utc"].dt.strftime("%b %d, %H:%M"))
        st.dataframe(table[["Central", "UTC", "side", "event", "status"]], hide_index=True, height=600, row_height=52, column_config={
            "Central": "Central time", "side": "Who", "event": st.column_config.TextColumn("What happened", width="large"), "status": "Status"})
    with facts:
        choices = ["Confirmed", "Reported", "Assumption", "Hypothetical", "Unknown"]
        picked = st.pills("Show", choices, selection_mode="multi", default=choices, key="fact_status")
        shown = data["facts"][data["facts"]["status"].isin(picked)]
        st.dataframe(shown[["status", "topic", "statement", "basis"]], hide_index=True, height=560, row_height=TALL, column_config={
            "status": "Status", "topic": "Topic", "statement": st.column_config.TextColumn("Statement", width="large"),
            "basis": st.column_config.TextColumn("Why it has that status", width="large")})
    with sources:
        st.dataframe(data["sources"], hide_index=True, height=520, column_config={
            "source_id": "ID", "source": st.column_config.TextColumn("Source", width="large"), "kind": "Kind", "published": "Published",
            "url": st.column_config.LinkColumn("Link", display_text="Open"), "used_for": "Used for"})


def register():
    table, actions, _, _, _ = load_registers()
    today = risk.level_today(table, current_status())
    st.title("Risk register")

    left, middle, right = st.columns(3)
    levels = left.multiselect("Level before fixes", list(reversed(risk.LEVELS)), placeholder="All levels")
    owners = middle.multiselect("Owner", sorted(table["owner"].unique()), placeholder="All owners")
    evidence = right.multiselect("Evidence", sorted(table["evidence"].unique()), placeholder="All kinds")
    shown = today
    for column, picked in (("level", levels), ("owner", owners), ("evidence", evidence)):
        if picked:
            shown = shown[shown[column].isin(picked)]

    view = shown[["risk_id", "title", "level", "level_today", "residual_level", "owner", "evidence"]]
    st.dataframe(color_levels(view, ["level", "level_today", "residual_level"]), hide_index=True, column_config={
        "risk_id": "ID", "title": st.column_config.TextColumn("Risk", width="large"), "level": "Before fixes", "level_today": "Today",
        "residual_level": "After fixes", "owner": "Owner", "evidence": "Evidence"})
    if shown.empty:
        st.info("No risks match those filters.")
        return

    st.subheader("Look closer")
    names = dict(zip(table["risk_id"], table["title"]))
    chosen = st.selectbox("Risk", shown["risk_id"], format_func=lambda i: f"{i} {names[i]}")
    r = table.set_index("risk_id").loc[chosen]
    st.markdown(f"**{r['statement']}**")
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown(f"**Weakness**  \n{r['weakness']}")
        st.markdown(f"**Before fixes: {r['level']}**  \n{r['why']}")
        st.markdown(f"**After fixes: {r['residual_level']}**  \n{r['residual_why']}")
        st.markdown(f"**Warning sign to track**  \n{r['warning_sign']}")
    with right:
        action_names = dict(zip(actions["action_id"], actions["action"]))
        st.markdown("**Fixes**")
        bullet_list(f"{a} {action_names[a]} ({current_status()[a].lower()})" for a in risk.split_ids(r["actions"]))
        st.markdown(f"**NIST SP 800-53:** {', '.join(risk.split_ids(r['controls']))}")
        st.markdown(f"**CSF 2.0:** {', '.join(risk.split_ids(r['csf']))}")

    with st.container(border=True):
        st.markdown("**What if?** Change a rating and see what the NIST tables say. Nothing is saved.")
        a, b, c = st.columns(3)
        start = a.select_slider("Will it start?", risk.LEVELS, value=r["start"], key=f"start_{chosen}")
        harm = b.select_slider("Will it do harm?", risk.LEVELS, value=r["harm"], key=f"harm_{chosen}")
        impact = c.select_slider("How bad?", risk.LEVELS, value=r["impact"], key=f"impact_{chosen}")
        likelihood, level, score = risk.rate(start, harm, impact)
        st.markdown(f"Likelihood is **{likelihood}** (Table G-5). Risk is **{level}** (Table I-2), with a sorting score of {score}. "
                    f"Decision: {risk.APPETITE[level]}")


def matrix():
    table = risk.level_today(load_registers()[0], current_status())
    st.title("Risk matrix")
    views = {"Before fixes": ("likelihood", "impact", "level"), "Today": ("likelihood_today", "impact_today", "level_today"),
             "After fixes": ("residual_likelihood", "residual_impact", "residual_level")}
    choice = st.segmented_control("Show", list(views), default="Before fixes", required=True, key="matrix_view")
    likelihood, impact, level = views[choice]
    left, right = st.columns([3, 2], gap="large")
    with left:
        event = st.plotly_chart(charts.risk_matrix(table, likelihood, impact), config=QUIET, on_select="rerun",
                                selection_mode="points", key=f"matrix_{choice}")
        st.caption("Colors follow NIST SP 800-30 Table I-2. Impact counts for more than likelihood, which is why the grid is lopsided.")
    points = event.selection.points if event else []
    with right:
        shown = table
        if points:
            row, column = points[0]["y"], points[0]["x"]
            shown = table[(table[likelihood] == row) & (table[impact] == column)]
            st.subheader(f"{row} likelihood, {column} impact")
            st.markdown(f"**{risk.risk_level(row, column)}.** {risk.APPETITE[risk.risk_level(row, column)]}")
        else:
            st.subheader("All risks")
            st.markdown("Click a square to see only the risks in it.")
        view = shown[["risk_id", "title", level]].rename(columns={level: "Level"})
        st.dataframe(color_levels(view, ["Level"]), hide_index=True, height="auto" if points else 520, row_height=52,
                     column_config={"risk_id": "ID", "title": st.column_config.TextColumn("Risk", width="medium")})


def controls():
    _, _, control_table, profile, _ = load_registers()
    st.title("NIST controls")
    st.markdown("Most controls cannot be seen from outside. \"Not known\" and \"Assumption\" are honest answers here, "
                "and the first questions an auditor would ask.")
    csf_tab, catalog_tab = st.tabs(["Cybersecurity Framework 2.0", "SP 800-53 controls"])
    with csf_tab:
        st.subheader("Average rating today and the target")
        st.plotly_chart(charts.csf_gap(profile), config=QUIET, key="csf_gap")
        functions = list(profile["function"].unique())
        picked = st.pills("Function", functions, selection_mode="multi", default=functions, key="csf_function")
        shown = profile[profile["function"].isin(picked)]
        view = shown.assign(today=shown["current"].map(risk.CSF_SCALE), goal=shown["target"].map(risk.CSF_SCALE))
        st.dataframe(view[["subcategory_id", "outcome", "today", "goal", "evidence", "basis", "actions"]], hide_index=True, height=560, row_height=TALL,
                     column_config={"subcategory_id": "ID", "outcome": st.column_config.TextColumn("NIST outcome", width="large"), "today": "Today",
                                    "goal": "Target", "evidence": "Evidence", "basis": st.column_config.TextColumn("Why", width="medium"), "actions": "Fixes"})
    with catalog_tab:
        counts = control_table["finding"].value_counts()
        a, b, c = st.columns(3)
        a.metric("Gap", int(counts.get("Gap", 0)), border=True)
        b.metric("Partly working", int(counts.get("Partly working", 0)), border=True)
        c.metric("Not known", int(counts.get("Not known", 0)), border=True)
        findings = ["Gap", "Partly working", "Not known"]
        picked = st.pills("Finding", findings, selection_mode="multi", default=findings, key="control_finding")
        shown = control_table[control_table["finding"].isin(picked)]
        st.dataframe(shown[["control_id", "title", "what_it_means_here", "finding", "evidence", "basis", "actions"]], hide_index=True, height=560, row_height=TALL,
                     column_config={"control_id": "Control", "title": st.column_config.TextColumn("NIST title", width="medium"),
                                    "what_it_means_here": st.column_config.TextColumn("What it means here", width="medium"), "finding": "Finding",
                                    "evidence": "Evidence", "basis": st.column_config.TextColumn("Why", width="large"), "actions": "Fixes"})


def tracker():
    table, actions, _, _, _ = load_registers()
    status = current_status()
    st.title("Fix tracker")
    simulated("Progress is simulated. Change a status and the overview, matrix, and reports follow. Changes last until you close the page.")

    with st.container(border=True):
        names = dict(zip(actions["action_id"], actions["action"]))
        left, right = st.columns([3, 2], vertical_alignment="bottom")
        chosen = left.selectbox("Pick a fix", actions["action_id"], format_func=lambda i: f"{i} {names[i]}", key="tracker_fix")
        picked = right.segmented_control("Its status", STATUS_CHOICES, default=status[chosen], required=True, key=f"tracker_status_{chosen}")
        if picked != status[chosen]:
            status = {**status, chosen: picked}
            st.session_state["status"] = status
        fix = actions.set_index("action_id").loc[chosen]
        st.markdown(f"{fix['detail']}  \n**Done when:** {fix['done_when']}.  \n"
                    f"**Helps with:** {', '.join(risk.split_ids(fix['risks']))}. **Needs first:** {', '.join(risk.split_ids(fix['depends_on'])) or 'nothing'}.")

    too_early = [f"{a.action_id} is done, but {need} is not." for a in actions.itertuples() for need in risk.split_ids(a.depends_on)
                 if status[a.action_id] == "Done" and status[need] != "Done"]
    if too_early:
        st.warning("Out of order: " + " ".join(too_early), icon=":material/warning:")

    today = risk.level_today(table, status)
    dropped = today[today["treated"]]
    st.subheader("What it changes")
    st.markdown(f"Risks that dropped to a lower rating: **{len(dropped)} of {len(table)}**. A risk drops when every fix linked to it is done.")
    if len(dropped):
        bullet_list(f"{r.risk_id} {r.title}: {r.level} to **{r.level_today}**" for r in dropped.itertuples())

    st.subheader("Progress by deadline")
    for column, phase in zip(st.columns(len(risk.PHASES)), risk.PHASES):
        ids = actions.loc[actions["phase"] == phase, "action_id"]
        done = sum(status[i] == "Done" for i in ids)
        column.metric(phase, f"{done} of {len(ids)}", border=True)
        column.progress(done / len(ids))

    st.subheader("Every fix")
    everything = actions.assign(status=actions["action_id"].map(status))[
        ["action_id", "action", "status", "phase", "effort", "owner", "depends_on", "risks", "done_when"]]
    st.dataframe(everything, hide_index=True, height=560, column_config={
        "action_id": "ID", "action": st.column_config.TextColumn("Fix", width=400), "status": "Status", "phase": "Deadline", "effort": "Effort",
        "owner": "Owner", "depends_on": "Needs first", "risks": "Risks", "done_when": st.column_config.TextColumn("Done when", width="medium")})
    st.download_button("Download as CSV", everything.to_csv(index=False), "fix-tracker.csv", "text/csv", icon=":material/download:", on_click="ignore")


# ---------------------------------------------------------------------------
# Detection pages
# ---------------------------------------------------------------------------
def _practice(key, truth, explanation):
    """Let the reader make the call before seeing the answer."""
    st.markdown("**Your call.** Decide before you look.")
    call = st.radio("Is this a real attack?", ["Real attack", "False alarm"], index=None, horizontal=True, key=f"call_{key}")
    if call:
        right = (call == "Real attack") == bool(truth)
        st.session_state.setdefault("practice", {})[key] = right
        answer = "a real attack" if truth else "a false alarm"
        (st.success if right else st.error)(f"{'Right' if right else 'Not this time'}. It was {answer}. {explanation}",
                                            icon=":material/check:" if right else ":material/close:")
    results = st.session_state.get("practice", {})
    if results:
        st.caption(f"Your score so far: {sum(results.values())} of {len(results)}")


def _pick_one(table, picked, id_column, key):
    """The row someone clicked, or a random one if they asked for it, or the first."""
    if st.button("Give me a random alert to judge", key=f"random_{key}", icon=":material/casino:"):
        st.session_state[f"chosen_{key}"] = table[id_column].sample(1).iloc[0]
    rows = picked.selection.rows if picked else []
    if rows:
        return table.iloc[rows[0]]
    match = table[table[id_column] == st.session_state.get(f"chosen_{key}")]
    return match.iloc[0] if len(match) else table.iloc[0]


def alerts():
    st.title("Alert review")
    simulated()
    changes_tab, pages_tab = st.tabs(["Changes to files and links", "Changes to page code"])

    with changes_tab:
        records = load_result("scored_test_records")
        which = st.segmented_control("Raised by", ["Rules", "Isolation Forest", "Both"], default="Rules", required=True, key="alert_source")
        by_rules, by_model = records["rules_alert"] == 1, records["model_alert"] == 1
        shown = records[{"Rules": by_rules, "Isolation Forest": by_model, "Both": by_rules & by_model}[which]]
        order = ["rule_points", "anomaly_score"] if which == "Rules" else ["anomaly_score"]
        shown = shown.sort_values(order, ascending=False).reset_index(drop=True)

        a, b, c = st.columns(3)
        a.metric("Alerts this month", f"{len(shown):,}", border=True)
        b.metric("Alerts per day", f"{len(shown) / settings.PERIODS['test'][1]:.0f}", border=True)
        c.metric("Turned out to be real", f"{shown['is_attack'].mean():.0%}", border=True, help="Known only because the data is simulated.")

        view = shown[["event_id", "timestamp", "item_id", "item_type", "actor", "rule_points", "rules_fired", "anomaly_score"]]
        picked = st.dataframe(view, hide_index=True, height=320, on_select="rerun", selection_mode="single-row", key=f"alerts_{which}", column_config={
            "event_id": "Alert", "timestamp": "When", "item_id": "Item", "item_type": "Kind", "actor": "Account", "rule_points": "Points",
            "rules_fired": st.column_config.TextColumn("Rules that fired", width="large"),
            "anomaly_score": st.column_config.NumberColumn("Anomaly score", format="%.3f", help="Higher means more unusual.")})
        r = _pick_one(shown, picked, "event_id", "change")

        with st.container(border=True):
            st.subheader(f"{r['event_id']}: {r['item_type'].replace('_', ' ')} changed by {r['actor']}")
            left, middle, right = st.columns(3)
            left.markdown(f"**File**  \n{r['file_ext']} file, contents are {r['detected_type']}  \n{r['previous_size_mb']:,.1f} MB before, {r['size_mb']:,.1f} MB now")
            middle.markdown(f"**Account**  \nLast used {r['days_since_last_login']} days ago  \n{r['failed_logins_24h']} failed logins, "
                            f"{'new' if r['new_location'] else 'usual'} location  \n{r['changes_last_hour']:,} changes in the last hour")
            right.markdown(f"**Change**  \n{'Has a ticket' if r['has_ticket'] else 'No ticket'}  \nLink {'changed, now ' + r['url_host'] if r['url_changed'] else 'unchanged'}  \n"
                           f"{r['downloads_last_hour']:,} downloads, {r['downloads_typical_hour']:g} in a typical hour")
            st.markdown(f"**Why the rules care:** {r['rules_fired'] or 'No rule fired.'}")
            st.markdown(f"**Why the model cares:** {r['model_reasons'] or 'Not unusual enough to alert.'}")
            _practice(r["event_id"], r["is_attack"], f"Scenario: {r['scenario'].replace('_', ' ')}.")

    with pages_tab:
        changes = load_result("scored_page_changes")
        shown = changes[changes["either_alert"] == 1].sort_values("strangeness", ascending=False).reset_index(drop=True)
        st.markdown(f"{len(changes):,} page changes this month. The page rules or the page reader flagged {len(shown)} of them.")
        view = shown.assign(ticket=shown["has_ticket"].map({1: "Yes", 0: "No"}))[["change_id", "added_code", "ticket", "rules_found", "strangeness"]]
        picked = st.dataframe(view, hide_index=True, height=300, on_select="rerun", selection_mode="single-row", key="page_alerts", column_config={
            "change_id": "Change", "added_code": st.column_config.TextColumn("Code that was added", width="large"), "ticket": "Ticket",
            "rules_found": st.column_config.TextColumn("Rules that fired", width="medium"),
            "strangeness": st.column_config.ProgressColumn("Strangeness", min_value=0, max_value=1, format="%.2f", help="0 looks like past edits. 1 looks like nothing before.")})
        r = _pick_one(shown, picked, "change_id", "page")
        with st.container(border=True):
            st.subheader(f"{r['change_id']}: code added to a page")
            st.code(r["added_code"], language="html", wrap_lines=True)
            st.markdown("**The closest edit staff have made before**")
            st.code(r["closest_past_edit"], language="html", wrap_lines=True)
            _practice(r["change_id"], r["is_tampered"], f"Kind: {r['kind'].replace('_', ' ')}.")


def scores():
    st.title("Detector scores")
    simulated("Both tests use simulated data. They show what is possible, not what a real site would get.")
    first, second = st.tabs(["Test 1: judging changes", "Test 2: reading page code"])

    with first:
        repeats = load_result("repeated_summary").query("month == 'Ordinary month'").set_index("detector")
        summary = load_summary("summary")["repeats"]
        wins = summary["runs"] - summary["runs_where_model_had_higher_f1"]
        st.markdown(f"**The rules came out slightly ahead.** They had the higher F1 in {wins} of {summary['runs']} runs, but the two overlap a lot.")
        main = load_result("main_metrics")
        view = pd.DataFrame({
            "Detector": main["detector"], "Attacks caught (recall)": main["recall"] * 100, "Alerts that were real (precision)": main["precision"] * 100,
            "F1": main["f1"], "False alarms": main["false_positives"], "Attacks missed": main["false_negatives"], "Alerts per day": main["alerts_per_day"]})
        st.dataframe(view, hide_index=True, column_config={
            "Attacks caught (recall)": st.column_config.NumberColumn(format="%.0f%%"), "Alerts that were real (precision)": st.column_config.NumberColumn(format="%.0f%%"),
            "F1": st.column_config.NumberColumn(format="%.2f"), "Alerts per day": st.column_config.NumberColumn(format="%.0f")})

        left, right = st.columns(2, gap="large")
        for column, name in ((left, "Rules"), (right, "Isolation Forest")):
            column.markdown(f"**{name}**")
            column.plotly_chart(charts.confusion_matrix(main.set_index("detector").loc[name]), config=QUIET, key=f"confusion_{name}")

        st.subheader("Every dot is one of 30 runs")
        st.plotly_chart(charts.run_dots(load_result("repeated_runs"), ["Isolation Forest", "Rules"]), config=QUIET, key="run_dots")

        st.subheader("They miss different attacks")
        kinds = load_result("repeated_by_scenario").rename(columns={"scenario": "kind", "recall": "share"})
        st.plotly_chart(charts.caught_bars(kinds, SCENARIO_NAMES, ["Rules", "Isolation Forest"]), config=QUIET, key="caught_bars")

        st.subheader("Try it: how many alerts can your team review?")
        records = load_result("scored_test_records")
        days = settings.PERIODS["test"][1]
        budget = st.slider("Model alerts per day", 1, 100, 26, key="alert_budget")
        cutoff = records["anomaly_score"].nlargest(budget * days).iloc[-1]
        chosen = evaluate.score(records["is_attack"], (records["anomaly_score"] >= cutoff).astype(int), days)
        left, right = st.columns([3, 2], gap="large")
        left.plotly_chart(charts.precision_recall(load_result("precision_recall"), chosen), config=QUIET, key="precision_recall")
        right.metric("Attack records caught", f"{chosen['recall']:.0%}", border=True)
        right.metric("Alerts that were real", f"{chosen['precision']:.0%}", border=True)
        right.caption("More alerts catch more attacks and waste more time. There is no setting that avoids the tradeoff.")

        st.subheader("Try it: what if attacks are rare?")
        odds = st.select_slider("One attack in every", [30, 100, 1000, 10000, 100000], value=1000, format_func=lambda n: f"{n:,} changes", key="attack_odds")
        left, right = st.columns(2)
        for column, name in ((left, "Rules"), (right, "Isolation Forest")):
            x = repeats.loc[name]
            real = evaluate.precision_at_base_rate(x["recall_mean"], x["false_positive_rate_mean"], 1 / odds)
            column.metric(f"{name}: alerts to check per real attack", f"{1 / real:,.0f}", border=True)
        st.caption("Same detectors, same skill. Only the number of attacks changed.")

        st.subheader("A better habit beat a better detector")
        st.plotly_chart(charts.ticket_lines(load_result("ticket_experiment").query("detector == 'Rules'")), config=QUIET, key="ticket_lines")
        st.caption("When nearly every change has a ticket, \"no ticket\" can raise an alert by itself without flooding the team.")

    with second:
        table = load_result("page_summary")
        clean = table[table["training"] == "Approved edits only"].set_index("detector")
        dirty = table[table["training"] != "Approved edits only"].set_index("detector")
        st.markdown("**The page reader won, with one total blind spot.** It caught tricks nobody had written a rule for, "
                    "and missed every bad script saved on the site under a normal name.")
        for column, name in zip(st.columns(3), ["Ticket check", "Page rules", "Page reader"]):
            column.metric(f"{name}: tampered pages caught", f"{evaluate.percent(clean.loc[name, 'recall_mean'])}", border=True)
            column.caption(f"{evaluate.percent(clean.loc[name, 'precision_mean'])} of its alerts were real. F1 {clean.loc[name, 'f1_mean']:.2f}. "
                           f"{clean.loc[name, 'false_positives_mean']:.0f} false alarms a month.")
        kinds = load_result("page_by_kind").query("is_tampered == 1").rename(columns={"share_flagged": "share"})
        st.plotly_chart(charts.caught_bars(kinds, TAMPERING_NAMES, ["Ticket check", "Page rules", "Page reader"]), config=QUIET, key="page_bars")
        st.warning(f"Training data matters. When 10 tampered pages slipped into what the reader learned from, it caught "
                   f"{evaluate.percent(dirty.loc['Page reader', 'recall_mean'])} instead of {evaluate.percent(clean.loc['Page reader', 'recall_mean'])}.", icon=":material/warning:")


def oversight():
    st.title("AI oversight")
    st.markdown("A review of both models against the four functions of the NIST AI Risk Management Framework 1.0.")
    left, right = st.columns(2, gap="large")
    with left:
        st.subheader("What the models may do")
        bullet_list(["Raise an alert", "Sort alerts so the strangest come first", "Show why a change looks unusual"])
        st.subheader("What they may never do")
        bullet_list(["Block, delete, or change anything", "Lock an account", "Be the only reason someone is accused"])
    with right:
        st.subheader("Switch them off when")
        bullet_list([
            "Alerts per day double for a week and nobody can say why",
            "An attack is found that the model should have caught",
            "The training data may include an attack",
            "Reviewers cannot keep up",
        ])
        st.caption("The rules and the ticket check keep running, so switching a model off leaves the basic protection in place.")

    table = load_review()
    counts = table["status"].value_counts()
    st.subheader("The review")
    for column, name in zip(st.columns(3), ["Done", "Partly", "Gap"]):
        column.metric(name, int(counts.get(name, 0)), border=True)
    functions = ["Govern", "Map", "Measure", "Manage"]
    picked = st.pills("Function", functions, selection_mode="multi", default=functions, key="rmf_function")
    st.dataframe(table[table["function"].isin(picked)], hide_index=True, height=600, row_height=TALL + 20, column_config={
        "function": "Function", "subcategory_id": "ID", "question": st.column_config.TextColumn("Question", width="medium"),
        "answer": st.column_config.TextColumn("Answer", width="large"), "status": "Status", "next_step": st.column_config.TextColumn("Next step", width="medium")})

    st.subheader("Would we notice if the site changed?")
    simulated("Simulated: the same detectors on an ordinary month and on a busy holiday month with a hosting move.")
    spread = load_result("repeated_summary").query("detector != 'Either one'")
    a, b = st.columns(2)
    for column, name in ((a, "Rules"), (b, "Isolation Forest")):
        rows = spread[spread["detector"] == name].set_index("month")["alerts_per_day_mean"]
        column.metric(f"{name}: alerts per day in the holiday month", f"{rows['Holiday month']:.0f}",
                      delta=f"{rows['Holiday month'] - rows['Ordinary month']:+.0f} from an ordinary month", delta_color="inverse", border=True)
    worst = load_result("drift_by_signal").iloc[0]
    st.markdown(f"The standard drift score stayed quiet. The biggest shift was \"{worst['signal']}\" at **{worst['holiday_month']:.2f}**, "
                "and the usual warning line is 0.10. Watch the number of alerts, not just the drift score.")


# ---------------------------------------------------------------------------
# Export page
# ---------------------------------------------------------------------------
@st.cache_data
def _build_exports(status_items):
    blocks = report.build_report(dict(status_items))
    bundle = io.BytesIO()
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as archive:
        for folder in ("grc", "incident"):
            for path in sorted((settings.DATA / folder).glob("*.csv")):
                archive.write(path, f"{folder}/{path.name}")
    return report.to_word(blocks), report.to_html(blocks), report.to_markdown(blocks), bundle.getvalue(), report.to_word(build_ai_review())


def reports():
    st.title("Reports")
    st.markdown("The full risk assessment, built from the same data as this dashboard. It uses the statuses in the fix tracker.")
    word, web, text, bundle, ai_word = _build_exports(tuple(sorted(current_status().items())))
    word_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    for column, (label, note, data, name, kind) in zip(st.columns(5), [
        ("Risk assessment, Word", "Best for sending or editing", word, "risk-assessment.docx", word_type),
        ("AI review, Word", "The oversight review of both models", ai_word, "ai-review.docx", word_type),
        ("Risk assessment, web page", "Opens anywhere. Print it to make a PDF", web, "risk-assessment.html", "text/html"),
        ("Risk assessment, text", "Markdown for GitHub", text, "risk-assessment.md", "text/markdown"),
        ("All registers (CSV)", "Opens in Excel", bundle, "registers.zip", "application/zip"),
    ]):
        with column.container(border=True):
            st.markdown(f"**{label}**")
            st.caption(note)
            st.download_button("Download", data, name, kind, key=f"download_{name}", icon=":material/download:", on_click="ignore")
    st.subheader("Preview")
    st.caption("The first two sections.")
    with st.container(border=True, height=520):
        st.markdown(text.split("## 3.")[0])
