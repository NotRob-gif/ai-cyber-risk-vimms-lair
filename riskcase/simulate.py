"""Makes the synthetic monitoring records.

One row is one change on a made-up game download site: which item changed, what changed,
and what the account that did it looked like. Nothing here is real data, and the attack
scenarios only describe what a monitoring tool would log. There is no attack code.

How to read this file: ordinary_records() makes normal activity. Every other scenario
starts from ordinary records and changes only the columns that make it different.
"""

import numpy as np
import pandas as pd

from riskcase import settings

SITE_HOST = "files.game-archive.example"
NEW_MIRROR = "mirror3.game-archive.example"      # legitimate, but not on the approved list yet
OUTSIDE_HOST = "cdn.fileshare.example"

ANSWER_COLUMNS = ["is_attack", "scenario", "campaign_id"]   # for grading only, never shown to a detector


# ---------------------------------------------------------------------------
# Building blocks
# ---------------------------------------------------------------------------
def _files(rng, item_type):
    """Pick an extension, a true content type, and a normal size for each item type."""
    n = len(item_type)
    extension = np.empty(n, dtype=object)
    detected = np.empty(n, dtype=object)
    size = np.zeros(n)

    archive = item_type == "game_archive"
    is_7z = rng.random(n) < 0.30
    extension[archive] = np.where(is_7z, ".7z", ".zip")[archive]
    detected[archive] = np.where(is_7z, "7z", "zip")[archive]
    size[archive] = rng.lognormal(np.log(40), 1.8, n)[archive]        # small cartridges to big discs

    page = item_type == "page"
    extension[page], detected[page] = ".html", "html"
    size[page] = rng.uniform(0.02, 0.2, n)[page]

    manual = item_type == "manual"
    extension[manual], detected[manual] = ".pdf", "pdf"
    size[manual] = rng.uniform(1, 80, n)[manual]

    emulator = item_type == "emulator"
    is_zip = rng.random(n) < 0.40
    extension[emulator] = np.where(is_zip, ".zip", ".exe")[emulator]
    detected[emulator] = np.where(is_zip, "zip", "exe")[emulator]
    size[emulator] = rng.uniform(5, 150, n)[emulator]

    server = item_type == "server_file"
    is_script = rng.random(n) < 0.15                                  # some admin scripts are legitimate
    extension[server] = np.where(is_script, ".sh", ".conf")[server]
    detected[server] = np.where(is_script, "script", "text")[server]
    size[server] = rng.uniform(0.001, 0.5, n)[server]

    return extension, detected, np.clip(size, 0.001, 8000)


def _hours(rng, n):
    """Hour of day. About 7 percent of normal work happens between midnight and 6 AM."""
    weights = np.array([1.2] * 6 + [4.0] * 6 + [5.2] * 6 + [6.2667] * 6)
    return rng.choice(24, size=n, p=weights / weights.sum())


def _chance(rng, n, probability):
    """A yes/no column where each row is yes with the given probability."""
    return (rng.random(n) < probability).astype(int)


def ordinary_records(rng, n, start, days, ticket_rate):
    """Normal day-to-day changes by active staff. Every scenario starts from this."""
    item_type = rng.choice(["game_archive", "page", "manual"], size=n, p=[0.70, 0.21, 0.09])
    extension, detected, old_size = _files(rng, item_type)

    # Most edits barely change a file's size. A few are full re-releases.
    ratio = np.where(rng.random(n) < 0.04, rng.lognormal(0, 0.6, n), rng.lognormal(0, 0.06, n))
    is_new_item = rng.random(n) < 0.15

    role = rng.choice(["uploader", "moderator", "admin", "service"], size=n, p=[0.68, 0.22, 0.05, 0.05])
    headcount = {"uploader": 25, "moderator": 8, "admin": 2, "service": 1}
    actor = np.array([f"{r}_{rng.integers(1, headcount[r] + 1):02d}" for r in role], dtype=object)
    is_service = role == "service"

    typical = np.round(rng.lognormal(np.log(3), 1.3, n), 1)
    timestamp = (
        pd.Timestamp(start)
        + pd.to_timedelta(rng.integers(0, days, n), unit="D")
        + pd.to_timedelta(_hours(rng, n), unit="h")
        + pd.to_timedelta(rng.integers(0, 3600, n), unit="s")
    )
    hash_changed = _chance(rng, n, 0.88)

    return pd.DataFrame({
        "timestamp": timestamp,
        "item_id": [f"ITEM-{i:05d}" for i in rng.integers(1, 6001, n)],
        "item_type": item_type,
        "file_ext": extension,
        "detected_type": detected,
        "size_mb": old_size * np.where(is_new_item, 1, ratio),
        "previous_size_mb": np.where(is_new_item, 0, old_size),       # 0 means a brand new item
        "hash_changed": np.where(is_new_item, 1, hash_changed),
        "has_ticket": _chance(rng, n, ticket_rate),
        "url_changed": _chance(rng, n, 0.08),
        "url_host": rng.choice([SITE_HOST, "mirror1.game-archive.example"], size=n, p=[0.78, 0.22]),
        "downloads_last_hour": rng.poisson(typical * rng.lognormal(0, 0.35, n)),
        "downloads_typical_hour": typical,
        "actor": actor,
        "actor_role": role,
        "days_since_last_login": np.where(is_service, 0, np.floor(rng.exponential(2.5, n))).astype(int),
        "failed_logins_24h": np.where(is_service, 0, rng.poisson(0.15, n)),
        "new_location": np.where(is_service, 0, _chance(rng, n, 0.04)),
        "changes_last_hour": 1 + rng.poisson(np.where(is_service, 10, 3), n),
    })


def _one_job(rng, df, minutes, volume):
    """Turn rows into one burst: same account, close together, with a rising hourly count.

    volume is how many changes the account really made. Only len(df) of them are logged,
    the way a monitoring tool samples a flood of identical events.
    """
    n = len(df)
    for column in ["actor", "actor_role", "days_since_last_login", "failed_logins_24h", "new_location"]:
        df[column] = df[column].iloc[0]                               # one login behind the whole job
    start = df["timestamp"].iloc[0]
    df["timestamp"] = start + pd.to_timedelta(np.sort(rng.uniform(0, minutes, n)) * 60, unit="s").round("s")
    df["changes_last_hour"] = np.ceil(np.arange(1, n + 1) / n * max(volume, n)).astype(int)
    return df


def _set_item_type(rng, df, item_type):
    """Make every row one item type, with a matching extension, content type, and size."""
    df["item_type"] = item_type
    extension, detected, size = _files(rng, df["item_type"].to_numpy(dtype=object))
    df["file_ext"], df["detected_type"] = extension, detected
    df["previous_size_mb"] = size
    df["size_mb"] = size * rng.lognormal(0, 0.06, len(df))
    df["hash_changed"] = 1
    return df


def _set_actor(rng, df, role, count):
    df["actor_role"] = role
    df["actor"] = [f"{role}_{i:02d}" for i in rng.integers(1, count + 1, len(df))]
    return df


# ---------------------------------------------------------------------------
# Legitimate activity that can look suspicious
# ---------------------------------------------------------------------------
def bulk_maintenance(rng, df):
    """Staff recompress or re-upload a large batch."""
    df = _set_item_type(rng, df, "game_archive")
    df["size_mb"] = df["previous_size_mb"] * rng.uniform(0.7, 1.05, len(df))
    df["url_changed"] = 0
    return _one_job(rng, df, minutes=rng.uniform(20, 90), volume=int(rng.lognormal(np.log(250), 0.9)))


def mirror_move(rng, df):
    """Links move to another mirror. One time in five, the approved list has not caught up."""
    df["url_changed"] = 1
    df["hash_changed"] = 0
    df["url_host"] = NEW_MIRROR if rng.random() < 0.20 else "mirror2.game-archive.example"
    df = _set_actor(rng, df, "admin", 2)
    return _one_job(rng, df, minutes=rng.uniform(20, 90), volume=int(rng.lognormal(np.log(200), 0.9)))


def emulator_release(rng, df):
    """A new version of a tool that is supposed to be a program."""
    df = _set_item_type(rng, df, "emulator")
    df["size_mb"] = df["previous_size_mb"] * rng.lognormal(0.05, 0.25, len(df))
    return df


def popular_item(rng, df):
    """A streamer mentions a game and its downloads jump."""
    boost = rng.uniform(8, 60, len(df))
    df["downloads_last_hour"] = np.ceil(df["downloads_typical_hour"] * boost).astype(int)
    return df


def returning_volunteer(rng, df):
    """A real volunteer comes back after months, often from a new place."""
    n = len(df)
    df = _set_actor(rng, df, "uploader", 25)
    df["days_since_last_login"] = rng.integers(60, 500, n)
    df["new_location"] = _chance(rng, n, 0.45)
    df["failed_logins_24h"] = np.where(rng.random(n) < 0.30, rng.integers(1, 7, n), 0)
    return df


def server_upkeep(rng, df):
    """Admins and the server's own jobs update settings files and the occasional script."""
    df = _set_item_type(rng, df, "server_file")
    is_admin = rng.random(len(df)) < 0.6
    df["actor_role"] = np.where(is_admin, "admin", "service")
    df["actor"] = np.where(is_admin, "admin_01", "service_01")
    df["url_changed"] = 0
    df["new_location"] = np.where(is_admin, df["new_location"], 0)
    df["days_since_last_login"] = np.where(is_admin, df["days_since_last_login"], 0)
    df["failed_logins_24h"] = np.where(is_admin, df["failed_logins_24h"], 0)
    return df


def urgent_fix(rng, df):
    """Staff fix something broken right away and skip the ticket."""
    n = len(df)
    df = _set_actor(rng, df, "admin", 2)
    df["has_ticket"] = _chance(rng, n, 0.25)
    late = rng.random(n) < 0.45
    midnight = df["timestamp"].dt.normalize()
    df["timestamp"] = df["timestamp"].where(
        ~late, midnight + pd.to_timedelta(rng.integers(0, settings.OFF_HOURS_END * 3600, n), unit="s")
    )
    return df


# scenario name: (function, smallest job, largest job). A job of 1 means rows are unrelated.
LEGITIMATE = {
    "routine_update": (None, 1, 1),
    "bulk_maintenance": (bulk_maintenance, 30, 120),
    "emulator_release": (emulator_release, 1, 1),
    "mirror_move": (mirror_move, 20, 80),
    "popular_item": (popular_item, 1, 1),
    "returning_volunteer": (returning_volunteer, 1, 1),
    "urgent_fix": (urgent_fix, 1, 1),
    "server_upkeep": (server_upkeep, 1, 1),
}


# ---------------------------------------------------------------------------
# Attacks. Each says whether it copies something reported or is made up.
# ---------------------------------------------------------------------------
def _attacker_login(rng, df, new_location_chance):
    """The attacker works through the server itself or through a taken-over staff account."""
    if rng.random() < 0.5:
        df = _set_actor(rng, df, "service", 1)
    else:
        df = _set_actor(rng, df, "moderator", 8)
    df["days_since_last_login"] = 0
    df["failed_logins_24h"] = 0
    df["new_location"] = int(rng.random() < new_location_chance)
    return df


def archive_swap(rng, df):
    """Game files replaced with a Windows program. Reported: 59 archives at Vimm's Lair."""
    n = len(df)
    df = _set_item_type(rng, df, "game_archive")
    df = _attacker_login(rng, df, 0.35)
    df["file_ext"] = rng.choice([".exe", ".zip"], size=n, p=[0.4, 0.6])
    df["detected_type"] = np.where(rng.random(n) < 0.85, "exe", "zip")    # the rest hide inside a real zip
    df["size_mb"] = rng.normal(15.1, 0.2, n)                              # close to the reported payload size
    df["has_ticket"] = _chance(rng, n, 0.03)
    df["url_changed"] = _chance(rng, n, 0.30)
    return _one_job(rng, df, minutes=rng.uniform(10, 60), volume=n)


def link_redirect(rng, df):
    """Download links pointed at a bad file. Reported: 72 of 83 emulator icons at Vimm's Lair."""
    n = len(df)
    df = _set_item_type(rng, df, "page" if rng.random() < 0.5 else "emulator")
    df = _attacker_login(rng, df, 0.50)
    df["size_mb"] = df["previous_size_mb"]
    df["hash_changed"] = 0
    df["url_changed"] = 1
    df["url_host"] = OUTSIDE_HOST if rng.random() < 0.5 else SITE_HOST    # the bad file can sit on the site itself
    df["has_ticket"] = _chance(rng, n, 0.03)
    return _one_job(rng, df, minutes=rng.uniform(10, 60), volume=int(rng.uniform(n, 200)))


def mass_injection(rng, df):
    """The same script added to a huge number of pages. Reported: 129,444 pages at Vimm's Lair."""
    n = len(df)
    df = _set_item_type(rng, df, "page")
    df = _attacker_login(rng, df, 0.50)
    df["size_mb"] = df["previous_size_mb"] * rng.uniform(1.01, 1.10, n)
    df["url_changed"] = 0
    df["has_ticket"] = _chance(rng, n, 0.02)
    return _one_job(rng, df, minutes=rng.uniform(5, 60), volume=int(rng.lognormal(np.log(8000), 1.3)))


def account_takeover(rng, df):
    """A long-unused account wakes up. Reported: two dormant accounts at Vimm's Lair."""
    n = len(df)
    df = _set_item_type(rng, df, "game_archive")
    df = _set_actor(rng, df, "moderator" if rng.random() < 0.5 else "uploader", 8)
    df["days_since_last_login"] = int(rng.integers(120, 900))
    df["new_location"] = int(rng.random() < 0.95)
    df["failed_logins_24h"] = int(rng.integers(1, 16)) if rng.random() < 0.4 else 0
    df["detected_type"] = np.where(rng.random(n) < 0.40, "exe", df["detected_type"])
    df["url_changed"] = _chance(rng, n, 0.40)
    df["has_ticket"] = _chance(rng, n, 0.05)
    return _one_job(rng, df, minutes=rng.uniform(10, 120), volume=n)


def server_file_drop(rng, df):
    """An unexpected program appears on a download server. Reported on two Vimm's Lair servers."""
    n = len(df)
    df = _set_item_type(rng, df, "server_file")
    df = _attacker_login(rng, df, 0.10)
    df["file_ext"] = rng.choice([".php", ".exe"], size=n)
    df["detected_type"] = np.where(df["file_ext"] == ".php", "script", "exe")
    df["previous_size_mb"] = 0.0
    df["has_ticket"] = _chance(rng, n, 0.02)
    df["url_changed"] = 0
    return _one_job(rng, df, minutes=rng.uniform(5, 30), volume=n)


def installer_swap(rng, df):
    """A real installer replaced with a bad one. Reported: 508 programs at MyRealGames."""
    n = len(df)
    df = _set_item_type(rng, df, "emulator")
    df = _attacker_login(rng, df, 0.35)
    df["file_ext"], df["detected_type"] = ".exe", "exe"                   # a program where a program belongs
    df["size_mb"] = rng.normal(15.1, 0.2, n)
    df["has_ticket"] = _chance(rng, n, 0.03)
    df["url_changed"] = 0
    return _one_job(rng, df, minutes=rng.uniform(10, 60), volume=n)


def low_and_slow(rng, df):
    """Hypothetical, not reported: a patient attacker copies normal behavior for weeks."""
    n = len(df)
    df = _set_item_type(rng, df, "game_archive")
    df = _set_actor(rng, df, "moderator", 8)
    df["actor"] = df["actor"].iloc[0]
    df["size_mb"] = df["previous_size_mb"] * rng.lognormal(0, 0.05, n)
    df["url_changed"] = 0
    df["has_ticket"] = _chance(rng, n, 0.60)
    df["days_since_last_login"] = rng.integers(0, 6, n)
    df["failed_logins_24h"] = 0
    df["new_location"] = _chance(rng, n, 0.30)
    df["changes_last_hour"] = rng.integers(1, 4, n)
    return df                                                             # keeps its spread-out timestamps


ATTACKS = {
    "archive_swap": (archive_swap, 20, 60),
    "link_redirect": (link_redirect, 15, 70),
    "mass_injection": (mass_injection, 40, 40),
    "account_takeover": (account_takeover, 2, 10),
    "server_file_drop": (server_file_drop, 1, 4),
    "installer_swap": (installer_swap, 5, 40),
    "low_and_slow": (low_and_slow, 6, 20),
}


# ---------------------------------------------------------------------------
# Putting a dataset together
# ---------------------------------------------------------------------------
def _normal_activity(rng, start, days, total, mix, ticket_rate):
    parts = []
    for scenario, share in mix.items():
        shape, smallest, largest = LEGITIMATE[scenario]
        remaining = round(total * share)
        while remaining > 0:
            n = remaining if largest == 1 else min(remaining, int(rng.integers(smallest, largest + 1)))
            df = ordinary_records(rng, n, start, days, ticket_rate)
            if shape is not None:
                df = shape(rng, df)
            df["is_attack"], df["scenario"], df["campaign_id"] = 0, scenario, ""
            parts.append(df)
            remaining -= n
    return parts


def _campaign(rng, scenario, number, start, days, ticket_rate):
    shape, smallest, largest = ATTACKS[scenario]
    n = int(rng.integers(smallest, largest + 1))
    df = shape(rng, ordinary_records(rng, n, start, days, ticket_rate))
    df["is_attack"], df["scenario"], df["campaign_id"] = 1, scenario, f"C{number:02d}-{scenario}"
    return df


def make_dataset(rng, name, mix=None, ticket_rate=settings.TICKET_RATE):
    """Make one dataset: normal activity plus attack campaigns, sorted by time."""
    start, days, total = settings.PERIODS[name]
    parts = _normal_activity(rng, start, days, total, mix or settings.NORMAL_MIX, ticket_rate)

    if name in ("test", "drift"):
        campaigns = [s for s in ATTACKS for _ in range(settings.TEST_CAMPAIGNS_PER_SCENARIO)]
    else:
        count = settings.TRAIN_CAMPAIGNS if name == "train" else settings.VALIDATION_CAMPAIGNS
        campaigns = list(rng.choice(list(ATTACKS), size=count))
    parts += [_campaign(rng, s, i, start, days, ticket_rate) for i, s in enumerate(campaigns, start=1)]

    df = pd.concat(parts, ignore_index=True).sort_values("timestamp", kind="stable").reset_index(drop=True)

    # Keep the data consistent. If the contents did not change, neither did the size,
    # and it cannot be a brand new item. Nobody downloads server files.
    unchanged = df["hash_changed"] == 0
    is_new = df["previous_size_mb"] == 0
    df.loc[unchanged & is_new, "previous_size_mb"] = df["size_mb"]
    df.loc[unchanged & ~is_new, "size_mb"] = df["previous_size_mb"]
    server = df["item_type"] == "server_file"
    df.loc[server, ["downloads_last_hour", "downloads_typical_hour"]] = 0

    df.insert(0, "event_id", [f"{name[:2].upper()}-{i:05d}" for i in range(1, len(df) + 1)])
    return df.round({"size_mb": 3, "previous_size_mb": 3})


def make_all(seed, ticket_rate=settings.TICKET_RATE):
    """Make the four datasets for one run. Each gets its own independent random stream."""
    streams = np.random.SeedSequence(seed).spawn(4)
    train, validation, test, drift = (np.random.default_rng(s) for s in streams)
    return {
        "train": make_dataset(train, "train", ticket_rate=ticket_rate),
        "validation": make_dataset(validation, "validation", ticket_rate=ticket_rate),
        "test": make_dataset(test, "test", ticket_rate=ticket_rate),
        "drift": make_dataset(drift, "drift", mix=settings.HOLIDAY_MIX, ticket_rate=ticket_rate),
    }
