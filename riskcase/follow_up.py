"""Runs the second test and saves its results.

    python -m riskcase.follow_up

Part 1 adds one rule to the first test: the same file showing up on several items.
Part 2 is the model that reads website changes. The first test is not changed.
"""

import argparse
import json

import numpy as np
import pandas as pd

from riskcase import evaluate, pages, rules, settings, signals, simulate
from riskcase.experiment import save, spread

SAME_FILE_LIMIT = 3               # items sharing identical new contents within 24 hours
STAFF_EDITS_TO_LEARN_FROM = 3000
STAFF_EDITS_PER_MONTH = 2400
TAMPERED_PER_KIND = 12
SMALLEST_BUDGET = 0.01            # the reader may always flag at least 1 percent of changes
POISONED_EDITS = 10               # tampered pages that slip into the reader's training data
METRICS = ["precision", "recall", "f1", "false_positives", "false_negatives"]


# ---------------------------------------------------------------------------
# Part 1: the same file on several items
# ---------------------------------------------------------------------------
def add_contents(records, rng, unique_copies=False):
    """Give every changed file a contents ID, like a hash. Equal IDs mean identical files.

    One attack campaign uses one file, as reported. low_and_slow makes every file different.
    A few legitimate files really are shared: one emulator listed under several consoles, and
    a placeholder used on several pages.
    """
    contents = np.array([f"file-{i}" for i in rng.permutation(len(records))], dtype=object)

    if not unique_copies:
        same = records["scenario"].isin(["archive_swap", "installer_swap", "server_file_drop"])
        same |= (records["scenario"] == "account_takeover") & (records["detected_type"] == "exe")
        contents[same] = "bad-" + records.loc[same, "campaign_id"]

    def share(rows, group_size):
        """Give neighbors in time the same contents, in groups of up to group_size."""
        position = 0
        while position < len(rows):
            size = int(rng.integers(2, group_size + 1))
            contents[rows[position:position + size]] = f"shared-{rows[position]}"
            position += size

    emulators = np.flatnonzero(records["scenario"] == "emulator_release")
    share(emulators[rng.random(len(emulators)) < 0.30], 5)
    edited_pages = np.flatnonzero((records["scenario"] == "routine_update") & (records["item_type"] == "page"))
    share(edited_pages[rng.random(len(edited_pages)) < 0.05], 6)

    return np.where(records["hash_changed"] == 1, contents, "")


def same_file_rule(records, contents):
    """Alert when the same new contents reach a third different item within 24 hours."""
    alerts = np.zeros(len(records), dtype=int)
    seen = {}
    times, items = records["timestamp"].to_numpy(), records["item_id"].to_numpy()
    for i, file in enumerate(contents):
        if not file:
            continue
        recent = [(t, item) for t, item in seen.get(file, []) if times[i] - t <= np.timedelta64(24, "h")]
        recent.append((times[i], items[i]))
        seen[file] = recent
        alerts[i] = int(len({item for _, item in recent}) >= SAME_FILE_LIMIT)
    return alerts


def same_file_test(seeds):
    totals, hidden = [], []
    for seed in seeds:
        test = simulate.make_all(seed)["test"]
        locked = rules.apply_rules(signals.make_signals(test))["alert"].to_numpy()
        for version, unique in (("Same file every time", False), ("Each copy slightly different", True)):
            contents = add_contents(test, np.random.default_rng([seed, 77]), unique)
            both = np.maximum(locked, same_file_rule(test, contents))
            for name, alerts in (("Nine rules", locked), ("Nine rules plus same file", both)):
                totals.append({"seed": seed, "attacker": version, "detector": name,
                               **evaluate.score(test["is_attack"], alerts, settings.PERIODS["test"][1])})
                swaps = test["scenario"].isin(["archive_swap", "installer_swap"])
                in_zip = (test["scenario"] == "archive_swap") & (test["detected_type"] == "zip")
                for group, rows in (("All swapped files", swaps), ("Swapped files hidden in a real zip", in_zip)):
                    hidden.append({"attacker": version, "detector": name, "group": group,
                                   "caught": int(alerts[rows].sum()), "records": int(rows.sum())})
    totals = pd.DataFrame(totals)
    summary = spread(totals, ["attacker", "detector"], [*METRICS, "alerts_per_day"])
    groups = pd.DataFrame(hidden).groupby(["attacker", "group", "detector"], sort=False).sum().reset_index()
    groups["recall"] = groups["caught"] / groups["records"]
    return summary, groups


# ---------------------------------------------------------------------------
# Part 2: reading website changes
# ---------------------------------------------------------------------------
DETECTORS = {"tickets": "Ticket check", "rules": "Page rules", "reader": "Page reader", "either": "Page rules or reader"}


def page_run(seed, poisoned=False):
    """Learn from past edits, set the budget on a second month, grade on a third."""
    learn_rng, budget_rng, test_rng, poison_rng = (np.random.default_rng(s) for s in np.random.SeedSequence([seed, 88]).spawn(4))
    past = pages.make_changes(learn_rng, STAFF_EDITS_TO_LEARN_FROM, 0, settings.TICKET_RATE)
    learn_from = past.loc[past["has_ticket"] == 1, "added_code"].tolist()
    if poisoned:
        slipped_in = pages.make_changes(poison_rng, 0, 2, settings.TICKET_RATE).head(POISONED_EDITS)
        learn_from += slipped_in["added_code"].tolist()
    reader = pages.PageReader(learn_from)

    budget_month = pages.make_changes(budget_rng, STAFF_EDITS_PER_MONTH, 1, settings.TICKET_RATE)
    rule_share = np.mean([bool(pages.page_rules(code)) for code in budget_month["added_code"]])
    cutoff = np.quantile(reader.strangeness(budget_month["added_code"]), 1 - max(rule_share, SMALLEST_BUDGET))

    test = pages.make_changes(test_rng, STAFF_EDITS_PER_MONTH, TAMPERED_PER_KIND, settings.TICKET_RATE)
    test["strangeness"] = reader.strangeness(test["added_code"])
    test["rules_found"] = ["; ".join(pages.page_rules(code)) for code in test["added_code"]]
    test["tickets_alert"] = pages.ticket_check(test)
    test["rules_alert"] = (test["rules_found"] != "").astype(int)
    test["reader_alert"] = (test["strangeness"] > cutoff).astype(int)
    test["either_alert"] = test[["rules_alert", "reader_alert"]].max(axis=1)
    return test, reader, cutoff


def grade(test, **labels):
    return [{**labels, "detector": name, **evaluate.score(test["is_tampered"], test[f"{key}_alert"], 30)}
            for key, name in DETECTORS.items()]


def by_kind(test):
    rows = [test.groupby(["is_tampered", "kind"])[f"{key}_alert"].agg(flagged="sum", changes="count")
            .reset_index().assign(detector=name) for key, name in DETECTORS.items()]
    return pd.concat(rows)


def main():
    parser = argparse.ArgumentParser(description="Run the second test.")
    parser.add_argument("--repeats", type=int, default=len(settings.REPEAT_SEEDS))
    seeds = list(settings.REPEAT_SEEDS)[: parser.parse_args().repeats]
    out = settings.RESULTS

    print("1 of 2: the same-file rule")
    summary, groups = same_file_test(seeds)
    save(summary, out / "same_file_summary.csv")
    save(groups, out / "same_file_groups.csv")

    print("2 of 2: the page reader")
    test, reader, cutoff = page_run(settings.MAIN_SEED)
    save(pd.DataFrame(grade(test)), out / "page_metrics.csv")
    flagged = test["either_alert"] == 1
    test["closest_past_edit"] = ""
    test.loc[flagged, "closest_past_edit"] = reader.closest_past_edit(test.loc[flagged, "added_code"])
    save(test, out / "scored_page_changes.csv")

    runs, kinds = [], []
    for seed in seeds:
        clean, _, _ = page_run(seed)
        runs += grade(clean, seed=seed, training="Approved edits only")
        kinds.append(by_kind(clean))
        dirty, _, _ = page_run(seed, poisoned=True)
        runs += grade(dirty, seed=seed, training=f"{POISONED_EDITS} tampered pages slipped in")
    runs = pd.DataFrame(runs)
    save(runs, out / "page_repeats.csv")
    save(spread(runs, ["training", "detector"], METRICS), out / "page_summary.csv")
    kinds = pd.concat(kinds).groupby(["detector", "is_tampered", "kind"], sort=False).sum().reset_index()
    kinds["share_flagged"] = kinds["flagged"] / kinds["changes"]
    save(kinds, out / "page_by_kind.csv")

    wide = runs[runs["training"] == "Approved edits only"].pivot(index="seed", columns="detector", values="f1")
    facts = {"main_seed": settings.MAIN_SEED, "runs": len(seeds), "reader_cutoff_main_run": round(float(cutoff), 4),
             "runs_where_reader_had_higher_f1_than_rules": int((wide["Page reader"] > wide["Page rules"]).sum())}
    (out / "follow_up_summary.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Done. Results are in results/")


if __name__ == "__main__":
    main()
