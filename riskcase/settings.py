"""Every number that shapes the experiment, in one place so it can be reviewed.

These values were fixed before any test data was scored. Changing one changes the
results, so docs/experiment-design.md explains why each was chosen.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"

# ---------------------------------------------------------------------------
# Seeds. A seed makes "random" data come out the same way every time.
# ---------------------------------------------------------------------------
MAIN_SEED = 2026                 # the run saved in results/ and shown in the dashboard
REPEAT_SEEDS = range(100, 130)   # 30 more runs, to see how much of a result is luck

# ---------------------------------------------------------------------------
# The four datasets. Dates are in 2030 so nobody mistakes them for real logs.
# ---------------------------------------------------------------------------
PERIODS = {
    #              start date    days  normal records
    "train":      ("2030-01-01", 60, 20_000),
    "validation": ("2030-03-02", 30, 10_000),
    "test":       ("2030-04-01", 30, 10_000),
    "drift":      ("2030-12-01", 30, 10_000),
}

# Share of each kind of legitimate activity in an ordinary month.
NORMAL_MIX = {
    "routine_update": 0.74,
    "bulk_maintenance": 0.09,
    "emulator_release": 0.04,
    "mirror_move": 0.03,
    "popular_item": 0.03,
    "returning_volunteer": 0.03,
    "urgent_fix": 0.02,
    "server_upkeep": 0.02,
}

# The same staff doing legitimate work in a busy holiday month with a hosting move.
HOLIDAY_MIX = {
    "routine_update": 0.53,
    "bulk_maintenance": 0.09,
    "emulator_release": 0.05,
    "mirror_move": 0.10,
    "popular_item": 0.10,
    "returning_volunteer": 0.07,
    "urgent_fix": 0.04,
    "server_upkeep": 0.02,
}

# Share of legitimate changes that have a matching approved change ticket.
TICKET_RATE = 0.92
TICKET_SWEEP = [0.80, 0.92, 0.97, 0.995]

# Attack campaigns mixed into each dataset. Train and validation get a few unlabeled
# ones on purpose, because real logs are never guaranteed to be clean.
TRAIN_CAMPAIGNS = 3
VALIDATION_CAMPAIGNS = 2
TEST_CAMPAIGNS_PER_SCENARIO = 2

# ---------------------------------------------------------------------------
# Rule thresholds
# ---------------------------------------------------------------------------
APPROVED_HOSTS = [
    "files.game-archive.example",
    "mirror1.game-archive.example",
    "mirror2.game-archive.example",
]
DORMANT_DAYS = 90          # days without a login before an account counts as dormant
FAILED_LOGIN_LIMIT = 5     # failed logins in 24 hours
BURST_LIMIT = 100          # changes by one account in one hour
SIZE_JUMP = 1.5            # new size is 1.5 times bigger or smaller than the old one
DOWNLOAD_SPIKE = 10        # downloads compared with a typical hour
OFF_HOURS_END = 6          # midnight up to 6 AM counts as off hours
ALERT_POINTS = 2           # a high rule is worth 2 points, a medium rule 1

# ---------------------------------------------------------------------------
# Isolation Forest
# ---------------------------------------------------------------------------
FOREST_TREES = 200
FOREST_SAMPLE = 256        # records each tree sees; 256 is the original paper's default
