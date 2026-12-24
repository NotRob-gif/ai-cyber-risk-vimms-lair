"""Draws the charts used in the documentation.

    python -m riskcase.figures

Every chart reads the saved results, so it can be redrawn at any time.
"""

import matplotlib

matplotlib.use("Agg")                       # draw to files, no window needed
import matplotlib.pyplot as plt
import pandas as pd

from riskcase import settings

BLUE, ORANGE, AQUA, INK, SOFT, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e7e7e7"
IMAGES = settings.ROOT / "docs" / "images"

SCENARIO_NAMES = {
    "archive_swap": "Game files swapped",
    "link_redirect": "Links pointed elsewhere",
    "mass_injection": "Script added to thousands of pages",
    "account_takeover": "Old account taken over",
    "server_file_drop": "Program planted on a server",
    "installer_swap": "Installer swapped",
    "low_and_slow": "Patient attacker (hypothetical)",
}

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"], "font.size": 11,
    "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c2c2c2",
    "axes.titlesize": 13, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 14,
    "figure.facecolor": "white", "savefig.dpi": 160, "savefig.bbox": "tight", "savefig.pad_inches": 0.2,
})


def _save(figure, name):
    IMAGES.mkdir(parents=True, exist_ok=True)
    figure.savefig(IMAGES / name)
    plt.close(figure)


def confusion_matrices():
    metrics = pd.read_csv(settings.RESULTS / "main_metrics.csv").set_index("detector")
    figure, axes = plt.subplots(1, 2, figsize=(9.5, 3.9))
    for axis, name in zip(axes, ["Rules", "Isolation Forest"]):
        m = metrics.loc[name]
        cells = [
            (0, 1, "Attacks caught", m.true_positives, True), (1, 1, "Attacks missed", m.false_negatives, False),
            (0, 0, "False alarms", m.false_positives, False), (1, 0, "Correctly ignored", m.true_negatives, True),
        ]
        for x, y, label, count, right in cells:
            axis.add_patch(plt.Rectangle((x + 0.02, y + 0.02), 0.96, 0.96, color="#dcebfb" if right else "#fde3d5"))
            axis.text(x + 0.5, y + 0.56, f"{int(count):,}", ha="center", va="center", fontsize=19, fontweight="bold")
            axis.text(x + 0.5, y + 0.28, label, ha="center", va="center", color=INK, fontsize=10.5)
        axis.set(xlim=(0, 2), ylim=(0, 2), title=name, xticks=[0.5, 1.5], yticks=[0.5, 1.5])
        axis.set_xticklabels(["Alert", "No alert"])
        axis.set_yticklabels(["Really normal", "Really an attack"], rotation=90, va="center")
        axis.tick_params(length=0)
        for side in axis.spines.values():
            side.set_visible(False)
    _save(figure, "confusion-matrices.png")


def caught_by_attack():
    table = pd.read_csv(settings.RESULTS / "repeated_by_scenario.csv")
    wide = table.pivot(index="scenario", columns="detector", values="recall").loc[list(SCENARIO_NAMES)[::-1]]
    figure, axis = plt.subplots(figsize=(9.5, 5.2))
    for offset, name, color in ((0.19, "Rules", BLUE), (-0.19, "Isolation Forest", ORANGE)):
        spots = [i + offset for i in range(len(wide))]
        axis.barh(spots, wide[name], height=0.34, color=color, label=name)
        for spot, value in zip(spots, wide[name]):
            axis.text(value + 0.012, spot, f"{value:.0%}", va="center", fontsize=10, color=INK)
    axis.set_yticks(range(len(wide)), [SCENARIO_NAMES[s] for s in wide.index])
    axis.set_xlim(0, 1.09)
    axis.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    axis.grid(axis="x", color=GRID, linewidth=1)
    axis.set_axisbelow(True)
    axis.tick_params(axis="y", length=0)
    axis.set_title("Share of attack records caught, by kind of attack (30 runs)")
    axis.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, -0.2), ncols=2)
    _save(figure, "caught-by-attack.png")


def score_spread():
    runs = pd.read_csv(settings.RESULTS / "repeated_runs.csv")
    figure, axis = plt.subplots(figsize=(9.5, 2.9))
    for y, name, color in ((1, "Rules", BLUE), (0, "Isolation Forest", ORANGE)):
        values = runs.loc[runs["detector"] == name, "f1"]
        axis.scatter(values, [y] * len(values), s=62, color=color, alpha=0.55, edgecolor="white", linewidth=1)
        axis.plot([values.mean()] * 2, [y - 0.27, y + 0.27], color=INK, linewidth=2)
        axis.text(values.mean(), y + 0.33, f"average {values.mean():.2f}", ha="center", fontsize=10)
    axis.set_yticks([1, 0], ["Rules", "Isolation Forest"])
    axis.set_ylim(-0.5, 1.65)
    axis.set_xlabel("F1 score, higher is better")
    axis.grid(axis="x", color=GRID, linewidth=1)
    axis.set_axisbelow(True)
    axis.tick_params(axis="y", length=0)
    axis.set_title("Each dot is one of 30 runs. The two overlap a lot")
    _save(figure, "score-spread.png")


def ticket_effect():
    table = pd.read_csv(settings.RESULTS / "ticket_experiment.csv").query("detector == 'Rules'")
    figure, axis = plt.subplots(figsize=(9.5, 4.2))
    for policy, name, color in (("R3 is a high rule", "Strict: no ticket is enough to alert", AQUA),
                                ("R3 is a medium rule", "Usual: no ticket needs a second clue", BLUE)):
        rows = table[table["policy"] == policy].sort_values("ticket_rate")
        axis.plot(range(len(rows)), rows["alerts_per_day_mean"], color=color, linewidth=2, marker="o", markersize=8,
                  markeredgecolor="white", markeredgewidth=1.5, label=f"{name} (catches {rows['recall_mean'].mean():.0%})")
        for i, value in enumerate(rows["alerts_per_day_mean"]):
            above = policy == "R3 is a high rule"
            axis.text(i, value + (3 if above else -6.5), f"{value:.0f}", ha="center", fontsize=10)
    axis.set_xticks(range(4), ["80%", "92%", "97%", "99.5%"])
    axis.set_ylim(0, 96)
    axis.set_xlabel("Share of legitimate changes that have a ticket")
    axis.set_ylabel("Alerts per day")
    axis.grid(axis="y", color=GRID, linewidth=1)
    axis.set_axisbelow(True)
    axis.set_title("Better paperwork makes the strict rule affordable")
    axis.legend(frameon=False, loc="upper right")
    _save(figure, "ticket-effect.png")


def main():
    for draw in (confusion_matrices, caught_by_attack, score_spread, ticket_effect):
        draw()
    print(f"Saved 4 charts to {IMAGES.relative_to(settings.ROOT)}")


if __name__ == "__main__":
    main()
