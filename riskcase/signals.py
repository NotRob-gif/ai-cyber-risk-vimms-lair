"""Turns raw monitoring records into the signals both detectors read.

The rules and the model get exactly the same signals. That keeps the comparison fair:
neither one gets a clue the other does not have.
"""

import numpy as np
import pandas as pd

from riskcase import settings

PROGRAM_TYPES = ["exe", "script"]


def make_signals(records):
    """Return one row of numbers per record. The answer columns are never touched."""
    r = records
    signals = pd.DataFrame(index=r.index)

    # A program is only expected when the item is an emulator and the file says it is an .exe.
    is_program = r["detected_type"].isin(PROGRAM_TYPES)
    program_expected = (r["item_type"] == "emulator") & (r["file_ext"] == ".exe")
    signals["unexpected_program"] = (is_program & ~program_expected).astype(int)

    signals["unknown_host"] = (
        (r["url_changed"] == 1) & ~r["url_host"].isin(settings.APPROVED_HOSTS)
    ).astype(int)

    something_changed = (r["hash_changed"] == 1) | (r["url_changed"] == 1)
    signals["no_ticket"] = (something_changed & (r["has_ticket"] == 0)).astype(int)
    signals["hash_changed"] = r["hash_changed"].astype(int)
    signals["url_changed"] = r["url_changed"].astype(int)
    signals["new_location"] = r["new_location"].astype(int)

    hour = pd.to_datetime(r["timestamp"]).dt.hour
    signals["off_hours"] = (hour < settings.OFF_HOURS_END).astype(int)
    signals["privileged_account"] = r["actor_role"].isin(["admin", "service"]).astype(int)

    # Logs squeeze huge ranges (3 changes or 3,000) onto a scale where both can be compared.
    # Brand new items have no old size, so their size change counts as zero.
    old = r["previous_size_mb"].to_numpy(dtype=float)
    new = r["size_mb"].to_numpy(dtype=float)
    known = old > 0
    ratio = np.divide(np.maximum(new, 0.001), np.maximum(old, 0.001))
    signals["size_change"] = np.where(known, np.abs(np.log(ratio)), 0.0)
    signals["download_jump"] = np.log((r["downloads_last_hour"] + 1) / (r["downloads_typical_hour"] + 1))
    signals["days_inactive"] = np.log1p(r["days_since_last_login"])
    signals["failed_logins"] = np.log1p(r["failed_logins_24h"])
    signals["changes_per_hour"] = np.log(r["changes_last_hour"])
    return signals


# Plain-language names for the dashboard and reports.
SIGNAL_NAMES = {
    "unexpected_program": "Program where none belongs",
    "unknown_host": "Link to an unapproved host",
    "no_ticket": "Change without a ticket",
    "hash_changed": "File contents changed",
    "url_changed": "Download link changed",
    "new_location": "Login from a new location",
    "off_hours": "Change between midnight and 6 AM",
    "privileged_account": "Admin or service account",
    "size_change": "File size change",
    "download_jump": "Downloads compared with a typical hour",
    "days_inactive": "Days since the account was last used",
    "failed_logins": "Failed logins in 24 hours",
    "changes_per_hour": "Changes by this account in the last hour",
}
