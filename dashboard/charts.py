"""The dashboard's charts. Each function takes a table and returns a Plotly figure."""

import plotly.graph_objects as go

from riskcase import risk

BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#9c9c9c"
DETECTOR_COLOR = {"Rules": BLUE, "Isolation Forest": ORANGE, "Either one": AQUA,
                  "Page rules": BLUE, "Page reader": ORANGE, "Ticket check": AQUA}
TINT = {"Very High": "#f3b4b4", "High": "#f9cdb8", "Moderate": "#fce3a1", "Low": "#b9e6c0", "Very Low": "#e3f3e5"}
DARK = "#191919"


def _finish(figure, height, **layout):
    figure.update_layout(height=height, margin=dict(l=8, r=8, t=8, b=8), hoverlabel=dict(font_size=13),
                         legend=dict(orientation="h", y=-0.18, x=0, title=None), **layout)
    return figure


def level_bars(rows):
    """How many risks sit at each level. rows is a list of (name, counts by level)."""
    figure = go.Figure()
    for level in reversed(risk.LEVELS):
        counts = [counts.get(level, 0) for _, counts in rows]
        if any(counts):
            figure.add_bar(
                y=[name for name, _ in rows], x=counts, name=level, orientation="h", width=0.52,
                marker=dict(color=TINT[level], cornerradius=4), text=[c or "" for c in counts],
                textposition="inside", insidetextanchor="middle", textangle=0, textfont=dict(color=DARK, size=15),
                hovertemplate="%{x} risks at " + level + "<extra>%{y}</extra>",
            )
    _finish(figure, 230, barmode="stack", bargap=0.35, legend_traceorder="normal")
    figure.update_xaxes(visible=False)
    figure.update_yaxes(autorange="reversed", title=None, tickfont_size=14)
    return figure


def risk_matrix(table, likelihood, impact):
    """The 5 by 5 grid. Cell colors come from NIST Table I-2, and each cell lists its risks."""
    levels = risk.LEVELS
    grid = [[risk.NUMBER[risk.risk_level(row, column)] for column in levels] for row in levels]
    scale = [[(i + edge) / 5, TINT[level]] for i, level in enumerate(levels) for edge in (0, 1)]
    figure = go.Figure(go.Heatmap(z=grid, x=levels, y=levels, zmin=0.5, zmax=5.5, colorscale=scale,
                                  showscale=False, xgap=3, ygap=3, hoverinfo="skip"))
    cells = [(row, column, table.loc[(table[likelihood] == row) & (table[impact] == column), "risk_id"].tolist())
             for row in levels for column in levels]
    figure.add_scatter(
        x=[c[1] for c in cells], y=[c[0] for c in cells], mode="markers+text",
        text=["<br>".join(c[2]) for c in cells], textfont=dict(color=DARK, size=12),
        marker=dict(size=64, symbol="square", color="rgba(0,0,0,0)"),      # an invisible, easy to hit target
        selected=dict(marker=dict(opacity=1)), unselected=dict(marker=dict(opacity=1), textfont=dict(color=DARK)),
        customdata=[[risk.risk_level(c[0], c[1]), len(c[2])] for c in cells],
        hovertemplate="Likelihood: %{y}<br>Impact: %{x}<br>Level: %{customdata[0]}<br>Risks: %{customdata[1]}<extra></extra>",
    )
    _finish(figure, 570, showlegend=False)
    figure.update_xaxes(title="Impact", side="bottom", showgrid=False, fixedrange=True)
    figure.update_yaxes(title="Likelihood", showgrid=False, fixedrange=True)
    return figure


def csf_gap(profile):
    """Average rating today and the target, for each CSF function."""
    table = profile.groupby("function", sort=False)[["current", "target"]].mean()
    figure = go.Figure()
    for name, row in table.iterrows():
        figure.add_scatter(x=[row["current"], row["target"]], y=[name, name], mode="lines",
                           line=dict(color="#c2c2c2", width=3), showlegend=False, hoverinfo="skip")
    for column, label, color in (("current", "Today", "#84b9f3"), ("target", "Target", "#1b64be")):
        figure.add_scatter(x=table[column], y=table.index, mode="markers", name=label, marker=dict(size=15, color=color),
                           hovertemplate=label + " average: %{x:.1f}<extra>%{y}</extra>")
    _finish(figure, 320)
    figure.update_xaxes(range=[-0.1, 3.15], tickvals=[0, 1, 2, 3], ticktext=[risk.CSF_SCALE[i] for i in range(4)], title=None)
    figure.update_yaxes(autorange="reversed", showgrid=False, title=None, tickfont_size=14)
    return figure


def confusion_matrix(row):
    """Four boxes: caught, missed, false alarms, and correctly ignored."""
    right, wrong = "#cce3fd", "#fbd8c6"
    boxes = [
        (0, 1, "Attacks caught", row.true_positives, right), (1, 1, "Attacks missed", row.false_negatives, wrong),
        (0, 0, "False alarms", row.false_positives, wrong), (1, 0, "Correctly ignored", row.true_negatives, right),
    ]
    figure = go.Figure()
    for x, y, label, count, color in boxes:
        figure.add_shape(type="rect", x0=x + 0.01, x1=x + 0.99, y0=y + 0.015, y1=y + 0.985, fillcolor=color, line_width=0)
        figure.add_annotation(x=x + 0.5, y=y + 0.5, text=f"<b style='font-size:22px'>{int(count):,}</b><br>{label}",
                              showarrow=False, font=dict(color=DARK, size=13))
    _finish(figure, 250)
    figure.update_xaxes(range=[0, 2], tickvals=[0.5, 1.5], ticktext=["Alert", "No alert"], showgrid=False, zeroline=False, fixedrange=True)
    figure.update_yaxes(range=[0, 2], tickvals=[0.5, 1.5], ticktext=["Normal", "Attack"], showgrid=False, zeroline=False, fixedrange=True)
    return figure


def caught_bars(table, names, detectors):
    """Share caught for each kind of attack, one bar per detector."""
    figure = go.Figure()
    for detector in detectors:
        rows = table[table["detector"] == detector].set_index("kind").reindex(names)
        figure.add_bar(y=list(names.values()), x=rows["share"], name=detector, orientation="h",
                       marker=dict(color=DETECTOR_COLOR[detector], cornerradius=4),
                       text=[f"{v:.0%}" for v in rows["share"]], textposition="outside", cliponaxis=False,
                       hovertemplate="%{x:.1%} caught<extra>" + detector + ": %{y}</extra>")
    _finish(figure, 90 + 27 * len(detectors) * len(names), bargap=0.3, bargroupgap=0.08)
    figure.update_xaxes(range=[0, 1.1], tickformat=".0%", tickvals=[0, 0.25, 0.5, 0.75, 1], title=None)
    figure.update_yaxes(autorange="reversed", title=None)
    return figure


def run_dots(runs, detectors):
    """One dot per run, so the spread is visible and not hidden behind an average."""
    figure = go.Figure()
    for detector in detectors:
        rows = runs[runs["detector"] == detector]
        figure.add_scatter(x=rows["f1"], y=[detector] * len(rows), mode="markers", showlegend=False, customdata=rows["seed"],
                           marker=dict(size=11, color=DETECTOR_COLOR[detector], opacity=0.55, line=dict(color="white", width=1)),
                           hovertemplate="F1 %{x:.2f}<extra>Run %{customdata}</extra>")
        figure.add_scatter(x=[rows["f1"].mean()], y=[detector], mode="markers+text", showlegend=False,
                           marker=dict(symbol="line-ns", size=30, line=dict(width=3, color=GRAY)),
                           text=[f"average {rows['f1'].mean():.2f}"], textposition="top center",
                           hovertemplate="Average %{x:.3f}<extra></extra>")
    _finish(figure, 90 + 85 * len(detectors))
    figure.update_xaxes(title="F1 score, higher is better")
    figure.update_yaxes(title=None, showgrid=False, range=[-0.5, len(detectors) - 0.35])   # room for the labels
    return figure


def precision_recall(curve, chosen):
    """Every tradeoff the model could make, the rules' options, and the spot picked on the slider."""
    model = curve[curve["detector"] == "Isolation Forest"]
    rule_points = curve[curve["detector"] != "Isolation Forest"]
    figure = go.Figure()
    figure.add_scatter(x=model["recall"], y=model["precision"], mode="lines", name="Isolation Forest", line=dict(color=ORANGE, width=2),
                       hovertemplate="Caught %{x:.0%}<br>Real alerts %{y:.0%}<extra>Isolation Forest</extra>")
    figure.add_scatter(x=rule_points["recall"], y=rule_points["precision"], mode="markers", name="Rules, by points needed",
                       marker=dict(size=11, color=BLUE, line=dict(color="white", width=2)), customdata=rule_points["detector"],
                       hovertemplate="Caught %{x:.0%}<br>Real alerts %{y:.0%}<extra>%{customdata}</extra>")
    figure.add_scatter(x=[chosen["recall"]], y=[chosen["precision"]], mode="markers", name="Your setting",
                       marker=dict(size=17, color=ORANGE, symbol="diamond", line=dict(color="white", width=2)),
                       hovertemplate="Caught %{x:.0%}<br>Real alerts %{y:.0%}<extra>Your setting</extra>")
    _finish(figure, 360)
    figure.update_xaxes(title="Attack records caught", tickformat=".0%", range=[0, 1.02])
    figure.update_yaxes(title="Alerts that were real", tickformat=".0%", range=[0, 1.02])
    return figure


def ticket_lines(table):
    """Alerts per day as more changes get a ticket, for the usual and the strict rule."""
    figure = go.Figure()
    for policy, name, color in (("R3 is a high rule", "Strict", AQUA), ("R3 is a medium rule", "Usual", BLUE)):
        rows = table[table["policy"] == policy].sort_values("ticket_rate")
        figure.add_scatter(x=[f"{r:.1%}".replace(".0%", "%") for r in rows["ticket_rate"]], y=rows["alerts_per_day_mean"],
                           name=f"{name} rule, catches {rows['recall_mean'].mean():.0%}", mode="lines+markers",
                           line=dict(color=color, width=2), marker=dict(size=9, line=dict(color="white", width=1.5)),
                           customdata=rows["recall_mean"],
                           hovertemplate="%{y:.0f} alerts a day<br>%{customdata:.0%} caught<extra>" + name + "</extra>")
    _finish(figure, 320)
    figure.update_xaxes(title="Legitimate changes that have a ticket", type="category")
    figure.update_yaxes(title="Alerts per day", rangemode="tozero")
    return figure
