"""Runs the whole experiment and saves the data and results.

    python -m riskcase.experiment              full run, about 2 minutes
    python -m riskcase.experiment --repeats 3  quicker, for trying things out

Every number in docs/experiment-results.md comes from the files this writes.
"""

import argparse
import json
import platform
import time

import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import average_precision_score, precision_recall_curve

from riskcase import evaluate, model, rules, settings, signals, simulate

DETECTORS = {"rules": "Rules", "model": "Isolation Forest", "either": "Either one"}
METRICS = ["precision", "recall", "f1", "false_positive_rate", "alerts_per_day"]


def save(table, path):
    """Write a CSV that comes out the same on Windows, macOS, and Linux."""
    table.round(4).to_csv(path, index=False, lineterminator="\n")


def run_detectors(records, forest, cutoff, levels=None):
    """Score one dataset with both detectors and with the two combined."""
    s = signals.make_signals(records)
    rule_result = rules.apply_rules(s, levels)
    scores = model.anomaly_score(forest, s)
    model_alert = (scores > cutoff).astype(int)
    return {
        "signals": s,
        "rule_result": rule_result,
        "scores": scores,
        "alerts": {
            "rules": rule_result["alert"].to_numpy(),
            "model": model_alert,
            "either": np.maximum(rule_result["alert"].to_numpy(), model_alert),
        },
    }


def prepare(seed, ticket_rate=settings.TICKET_RATE, levels=None):
    """Make the data, train the model, and set its cutoff. The test set is not touched here."""
    data = simulate.make_all(seed, ticket_rate)
    train_signals = signals.make_signals(data["train"])
    forest = model.train(train_signals, seed)

    # Give the model the same alert budget the rules use on the validation month.
    validation_signals = signals.make_signals(data["validation"])
    rule_alert_rate = rules.apply_rules(validation_signals, levels)["alert"].mean()
    cutoff = model.pick_threshold(model.anomaly_score(forest, validation_signals), rule_alert_rate)
    return data, train_signals, forest, cutoff, rule_alert_rate


def headline(records, alerts, days, **labels):
    """One row of results per detector."""
    rows = []
    for key, name in DETECTORS.items():
        result = evaluate.score(records["is_attack"], alerts[key], days)
        campaigns = evaluate.campaign_results(records, alerts[key])
        rows.append({
            **labels, "detector": name, **result,
            "campaigns_noticed": int(campaigns["noticed"].sum()), "campaigns": len(campaigns),
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# The main run: one seed, saved in full so every record can be inspected
# ---------------------------------------------------------------------------
def main_run(out):
    data, train_signals, forest, cutoff, budget = prepare(settings.MAIN_SEED)
    folder = settings.DATA / "synthetic"
    folder.mkdir(parents=True, exist_ok=True)
    for name, records in data.items():
        save(records, folder / f"{name}.csv")

    test, days = data["test"], settings.PERIODS["test"][1]
    result = run_detectors(test, forest, cutoff)
    alerts, truth = result["alerts"], test["is_attack"]

    # Headline numbers with 95 percent ranges
    table = headline(test, alerts, days)
    for metric, top, bottom in [("precision", "true_positives", "false_positives"),
                                ("recall", "true_positives", "false_negatives")]:
        ranges = [evaluate.wilson_interval(r[top], r[top] + r[bottom]) for _, r in table.iterrows()]
        table[f"{metric}_low"], table[f"{metric}_high"] = zip(*ranges)
    save(table, out / "main_metrics.csv")

    # The same results broken down three ways
    for filename, breakdown in [("recall_by_scenario.csv", evaluate.recall_by_scenario),
                                ("false_alarms_by_activity.csv", evaluate.false_alarms_by_activity),
                                ("campaigns.csv", evaluate.campaign_results)]:
        save(pd.concat([breakdown(test, alerts[k]).assign(detector=n) for k, n in DETECTORS.items()]), out / filename)

    # Does the model catch anything the rules miss?
    r, m = alerts["rules"] == 1, alerts["model"] == 1
    overlap = pd.DataFrame({
        "group": ["Both", "Only the rules", "Only the model", "Neither"],
        "attack_records": [int((g & (truth == 1)).sum()) for g in (r & m, r & ~m, ~r & m, ~r & ~m)],
        "legitimate_records": [int((g & (truth == 0)).sum()) for g in (r & m, r & ~m, ~r & m, ~r & ~m)],
    })
    save(overlap, out / "overlap.csv")

    # Precision and recall at every possible cutoff, not just the one that was chosen
    precision, recall, _ = precision_recall_curve(truth, result["scores"])
    curve = pd.DataFrame({"detector": "Isolation Forest", "recall": recall, "precision": precision})
    keep = np.unique(np.linspace(0, len(curve) - 1, 400).astype(int))
    points = result["rule_result"]["points"]
    rule_points = [{"detector": f"Rules, {p}+ points", **{k: evaluate.score(truth, points >= p, days)[k]
                    for k in ("recall", "precision")}} for p in range(1, 6)]
    save(pd.concat([curve.iloc[keep], pd.DataFrame(rule_points)]), out / "precision_recall.csv")

    # Every test record with what each detector said about it, for the dashboard
    scored = test.copy()
    scored["rule_points"] = points
    scored["rules_fired"] = ["; ".join(rules.reasons(row)) for _, row in result["rule_result"].iterrows()]
    scored["anomaly_score"] = result["scores"].round(4)
    scored["rules_alert"], scored["model_alert"] = alerts["rules"], alerts["model"]
    explained = {
        i: "; ".join(f"{signals.SIGNAL_NAMES[n]} ({share:.1%} of past records)"
                     for n, share in model.unusual_signals(train_signals, result["signals"].loc[i]))
        for i in scored.index[scored["model_alert"] == 1]
    }
    scored["model_reasons"] = pd.Series(explained)
    scored["model_reasons"] = scored["model_reasons"].fillna("")
    save(scored, out / "scored_test_records.csv")

    # Drift: the same model and rules on the holiday month
    drift = data["drift"]
    drift_result = run_detectors(drift, forest, cutoff)
    drift_table = headline(drift, drift_result["alerts"], settings.PERIODS["drift"][1])
    keep_columns = ["month", "detector", *METRICS]
    save(pd.concat([table.assign(month="Ordinary month")[keep_columns],
                    drift_table.assign(month="Holiday month")[keep_columns]]), out / "drift.csv")
    stability = pd.DataFrame([{
        "signal": signals.SIGNAL_NAMES[name],
        "ordinary_month": evaluate.stability_index(train_signals[name], result["signals"][name]),
        "holiday_month": evaluate.stability_index(train_signals[name], drift_result["signals"][name]),
    } for name in train_signals.columns])
    save(stability.sort_values("holiday_month", ascending=False), out / "drift_by_signal.csv")

    return {
        "alert_budget_from_validation": round(float(budget), 4),
        "model_cutoff": round(cutoff, 4),
        "average_precision_model": round(float(average_precision_score(truth, result["scores"])), 4),
        "average_precision_rules": round(float(average_precision_score(truth, points)), 4),
        "attack_share_in_test": round(float(truth.mean()), 4),
        "records": {name: len(records) for name, records in data.items()},
        "attack_records": {name: int(records["is_attack"].sum()) for name, records in data.items()},
    }


# ---------------------------------------------------------------------------
# The repeats: how much of a result is luck?
# ---------------------------------------------------------------------------
def spread(table, by, metrics):
    """Average and the middle 95 percent of the runs."""
    grouped = table.groupby(by, sort=False)[metrics]
    parts = [grouped.mean().add_suffix("_mean"), grouped.quantile(0.025).add_suffix("_low"),
             grouped.quantile(0.975).add_suffix("_high")]
    return pd.concat(parts, axis=1).reset_index()


def repeated_runs(out, seeds):
    ordinary, holiday, scenarios, times = [], [], [], []
    for seed in seeds:
        data, _, forest, cutoff, _ = prepare(seed)
        for name, bucket in (("test", ordinary), ("drift", holiday)):
            result = run_detectors(data[name], forest, cutoff)
            bucket.append(headline(data[name], result["alerts"], settings.PERIODS[name][1], seed=seed))
            if name == "test":
                for key, label in DETECTORS.items():
                    scenarios.append(evaluate.recall_by_scenario(data[name], result["alerts"][key])
                                     .assign(detector=label, seed=seed))
                    times.append(evaluate.campaign_results(data[name], result["alerts"][key])
                                 .assign(detector=label, seed=seed))

    ordinary, holiday = pd.concat(ordinary), pd.concat(holiday)
    save(ordinary, out / "repeated_runs.csv")
    save(pd.concat([spread(ordinary, "detector", METRICS).assign(month="Ordinary month"),
                    spread(holiday, "detector", METRICS).assign(month="Holiday month")]),
         out / "repeated_summary.csv")

    scenarios = pd.concat(scenarios)
    totals = scenarios.groupby(["scenario", "detector"], sort=False)[["caught", "records"]].sum().reset_index()
    totals["recall"] = totals["caught"] / totals["records"]
    campaigns = pd.concat(times).groupby(["scenario", "detector"], sort=False).agg(
        campaigns=("noticed", "size"), noticed=("noticed", "sum"),
        median_minutes_to_first_alert=("minutes_to_first_alert", "median")).reset_index()
    save(totals.merge(campaigns, on=["scenario", "detector"]), out / "repeated_by_scenario.csv")

    # Precision when attacks are as rare as in real life, using the average rates from the repeats
    means = ordinary.groupby("detector", sort=False)[["recall", "false_positive_rate"]].mean()
    save(pd.DataFrame([{
        "detector": detector, "attack_share": share,
        "precision": evaluate.precision_at_base_rate(row["recall"], row["false_positive_rate"], share),
    } for detector, row in means.iterrows() for share in (0.03, 0.01, 0.001, 0.0001)]), out / "rare_attacks.csv")

    # Compare the detectors run by run, since both saw the same data each time
    wide = ordinary.pivot(index="seed", columns="detector")
    gap = wide["f1"]["Isolation Forest"] - wide["f1"]["Rules"]
    extra_caught = wide["true_positives"]["Either one"] - wide["true_positives"]["Rules"]
    extra_alarms = wide["false_positives"]["Either one"] - wide["false_positives"]["Rules"]
    return {
        "runs": len(gap),
        "runs_where_model_had_higher_f1": int((gap > 0).sum()),
        "f1_gap_model_minus_rules": {
            "average": round(float(gap.mean()), 4),
            "middle_95_percent_of_runs": [round(float(gap.quantile(q)), 4) for q in (0.025, 0.975)],
        },
        "adding_the_model_to_the_rules": {
            "extra_attack_records_caught_per_run": round(float(extra_caught.mean()), 1),
            "extra_false_alarms_per_run": round(float(extra_alarms.mean()), 1),
            "runs_where_it_caught_nothing_new": int((extra_caught == 0).sum()),
        },
    }


# ---------------------------------------------------------------------------
# Reliable tickets: is a better process worth more than a better detector?
# ---------------------------------------------------------------------------
def ticket_experiment(out, seeds):
    rows = []
    for ticket_rate in settings.TICKET_SWEEP:
        for seed in seeds:
            for policy, levels in (("R3 is a medium rule", None), ("R3 is a high rule", {"R3": "high"})):
                data, _, forest, cutoff, _ = prepare(seed, ticket_rate, levels)
                result = run_detectors(data["test"], forest, cutoff, levels)
                rows.append(headline(data["test"], result["alerts"], settings.PERIODS["test"][1],
                                     seed=seed, ticket_rate=ticket_rate, policy=policy))
    table = pd.concat(rows)
    save(spread(table, ["ticket_rate", "policy", "detector"], METRICS), out / "ticket_experiment.csv")


def main():
    parser = argparse.ArgumentParser(description="Run the detection experiment.")
    parser.add_argument("--repeats", type=int, default=len(settings.REPEAT_SEEDS), help="how many extra seeds to run")
    args = parser.parse_args()

    started = time.time()
    out = settings.RESULTS
    out.mkdir(exist_ok=True)
    seeds = list(settings.REPEAT_SEEDS)[: args.repeats]

    print("1 of 3: main run")
    summary = {"main_seed": settings.MAIN_SEED, **main_run(out)}
    print(f"2 of 3: {len(seeds)} repeats")
    summary["repeats"] = repeated_runs(out, seeds)
    print("3 of 3: reliable ticket experiment")
    ticket_experiment(out, seeds[:10])

    summary["versions"] = {"python": platform.python_version(), "numpy": np.__version__,
                           "pandas": pd.__version__, "scikit-learn": sklearn.__version__}
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Done in {time.time() - started:.0f} seconds. Results are in {out.name}/")
    columns = ["detector", "precision", "recall", "f1", "false_positives", "false_negatives", "alerts_per_day"]
    print(pd.read_csv(out / "main_metrics.csv")[columns].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
