"""Everything that defines the experiment lives here. Change it here, nowhere else.

Nothing here is secret: API credentials come from the environment only.
"""
from __future__ import annotations

import os
from datetime import date

# --------------------------------------------------------------------------- period
# Day-ahead runs in quarter hours since delivery day 2025-10-01. One regime, so the
# backtest starts there. Earlier data (hourly day-ahead) is a different market.
START = date.fromisoformat(os.environ.get("DPS_START", "2025-10-01"))
# The backtest ends the day before the first live signal. From that day on the result is the
# live record (live/ledger.csv); a day that was traded live is never simulated again. The
# backtest reads one fixed revision of the weather dataset, so every weekly rerun gives the
# same numbers (later revisions also change past values, e.g. revised installed capacity).
LIVE_START = date(2026, 10, 10)    # first delivery day with a live signal
BACKTEST_HF_REVISION = (os.environ.get("DPS_BACKTEST_HF_REVISION", "").strip()
                        or "26ab8421347f4c0e312d195ebfb7e52f2a2c1384")
# Live must equal the backtest procedure position by position. `dps parity` recomputes the
# signals of the last week with the backtest code on the data each signal saw. Checked from
# the first signal after the last implementation fix (README, changes 5 and 6).
PARITY_START = date(2026, 12, 9)

# --------------------------------------------------------------------------- decision
ISSUE_HOUR = 11            # local time on D-1; the day-ahead auction closes at 12:00
GATE_CLOSURE_HOUR = 12     # live: a signal finished after 11:50 (10 min before) is late, never counted
# No trade on a day whose newest usable weather forecast is older than this (hours at the
# decision time). In the backtest the oldest was ~3 h; this only catches a broken feed.
MAX_WEATHER_AGE_H = 30.0

# What is known when, as local times relative to the delivery day d of the value.
# Day-ahead prices of day d: results ~12:45 on d-1. 13:30 leaves margin.
DA_KNOWN_HOURS_AFTER_PREV_MIDNIGHT = 13.5
# ID-AEP of day d: published once a day. We count it as known from 00:00 on d+2,
# i.e. at the 11:00 decision on D-1 the newest known spread is day D-3. Conservative.
SPREAD_KNOWN_DAYS_AFTER = 2
# Day-ahead load forecast (ENTSO-E A65/A01): by regulation due two hours before gate
# closure (10:00 on D-1), but neither source says when a stored value was published or
# whether it was revised later. A feature without a provable time stamp stays out of the
# model. DPS_USE_LOAD_FORECAST=1 puts it back (the robustness table shows that variant).
# It is still fetched: the ex-post explanation (part 1) uses the load forecast error.
USE_LOAD_FORECAST = os.environ.get("DPS_USE_LOAD_FORECAST", "0") == "1"

# --------------------------------------------------------------------------- trading
SIZE_MW = 10.0                      # fixed position per traded quarter hour
FEE_EUR_MWH_PER_LEG = 0.25          # assumption, not an exchange fee schedule
SLIPPAGE_EUR_MWH = 1.0              # charged against you on the ID-AEP exit
MISSING_EXIT_PENALTY_EUR_MWH = 10.0 # ID-AEP undefined (< 500 MW traded): assumed loss
SLIPPAGE_GRID = (0.0, 1.0, 2.0, 5.0)
# Robustness: PnL if the spread were capped at +-cap EUR/MWh. A strategy whose profit
# disappears under the cap lives off a few price spikes, not off a repeatable edge.
SPIKE_CAPS = (500.0, 200.0, 100.0)

# --------------------------------------------------------------------------- model
# |predicted spread| in EUR/MWh above which a quarter hour is traded; picked monthly from
# this grid. Never below the round-trip cost (2 x fee + slippage = 1.5 EUR/MWh): a trade
# whose own expected edge is smaller than its cost has negative expectation by construction.
# Until 2026-10-09 the grid also held 0 (robustness table: variant "zero_threshold").
THRESHOLD_GRID = (2.0, 5.0, 10.0, 15.0, 20.0, 30.0)
MIN_TRAIN_DAYS = 60       # first test month needs this many labelled days before it
VALIDATION_DAYS = 28      # newest labelled days of each training window pick the threshold
TARGET_CLIP_QUANTILES = (0.01, 0.99)  # winsorise spikes in the training target only
MODEL_PARAMS = dict(loss="squared_error", learning_rate=0.05, max_iter=300, max_leaf_nodes=31,
                    min_samples_leaf=200, l2_regularization=1.0)
# The model is the average of one gradient-boosting fit per seed. The seed only drives
# the random early-stopping holdout inside each fit, yet in the October 2026 backtest a
# single fit moved the result between +45k and +176k EUR depending on it (robustness
# table: current numbers). Averaging five fits is plain variance reduction, decided
# before its own result was known.
MODEL_SEEDS = (0, 1, 2, 3, 4)

# --------------------------------------------------------------------------- weather
HF_DATASET = os.environ.get("DPS_HF_DATASET", "akderekaan/de-power-forecast-data")
# Dataset revision (commit hash) for live. Empty: the newest one. The backtest reads
# BACKTEST_HF_REVISION. Every signal and report records the revision it read.
HF_REVISION = os.environ.get("DPS_HF_REVISION", "").strip() or None
WEATHER_MODELS = ("icon_eu", "ecmwf_ifs")
# Only forecasts made at least this long before their valid time. Two kinds of data:
# - previous runs (Open-Meteo archive, whole history): the forecast made ~24 h and ~48 h
#   before each valid time, available_at = valid - lead + 4.5 h (ICON) / 8.5 h (ECMWF)
# - complete runs (recorded from 2026-06-10, live since 2026-09-29): every lead >= 24 h,
#   available_at = measured publication or the same conservative bound
# From mid-June 2026 the features therefore use fresher forecasts than before. That is
# information that really existed at the decision time; the robustness table shows the
# variant that cuts the complete runs down to what the archive has.
MIN_LEAD_H = 24
# What the previous-runs archive offers, used by that robustness variant: lead windows
# (hours) and the publication bound per model.
ARCHIVE_LEAD_WINDOWS = ((24, 30), (48, 54))
ARCHIVE_DELAY_H = {"icon_eu": 4.5, "ecmwf_ifs": 8.5}
# Hours between two runs. With the publication bound above this gives the run that must be
# out at the decision time (11:00: ICON-EU 03 UTC, ECMWF 00 UTC). Live notes it when the
# dataset has no such run; that is a note on the signal, not a reason to skip the day.
WEATHER_CYCLE_H = {"icon_eu": 3, "ecmwf_ifs": 6}
DE_CENTER = (51.2, 10.4)
POINTS = {  # name: (lat, lon, kind) -- same 16 points as de-power-forecast
    "SH": (54.3, 9.7, "onshore"), "NI_W": (52.9, 7.8, "onshore"), "NI_O": (52.6, 10.2, "onshore"),
    "MV": (53.8, 12.3, "onshore"), "BB": (52.4, 13.7, "onshore"), "ST": (52.0, 11.7, "onshore"),
    "NRW": (51.5, 7.5, "onshore"), "HE": (50.6, 9.0, "onshore"), "TH_SN": (51.0, 12.5, "onshore"),
    "RP_SL": (49.8, 7.3, "onshore"), "BW": (48.6, 9.0, "onshore"), "BY_N": (49.6, 11.2, "onshore"),
    "BY_S": (48.2, 12.0, "onshore"), "NS_BORKUM": (54.0, 6.5, "offshore"),
    "NS_HELGO": (54.5, 7.6, "offshore"), "OS_ARKONA": (54.8, 14.0, "offshore"),
}
CAPACITY_TYPE = {"solar": "Solar AC", "wind_on": "Wind onshore", "wind_off": "Wind offshore"}
CAPACITY_LAG_MONTHS = 2   # recent months are revised later, so use the value two months back

# --------------------------------------------------------------------------- sources
ENTSOE_ENDPOINT = "https://web-api.tp.entsoe.eu/api"
EIC_DE_LU = "10Y1001A1001A82H"   # bidding zone (prices)
EIC_DE = "10Y1001A1001A83F"      # Germany (load)
NTP_TOKEN_URL = "https://identity.netztransparenz.de/users/connect/token"
NTP_BASE_URL = os.environ.get("NTP_BASE_URL", "https://ds.netztransparenz.de/api/v1/data")
USER_AGENT = "de-power-spread/0.1 (+https://github.com/ak16o7/de-power-spread)"

# --------------------------------------------------------------------------- paths
DATA_DIR = os.environ.get("DPS_DATA_DIR", "data")
REPORTS_DIR = os.environ.get("DPS_REPORTS_DIR", "reports")
SIGNALS_DIR = os.environ.get("DPS_SIGNALS_DIR", "signals")
LIVE_DIR = os.environ.get("DPS_LIVE_DIR", "live")
README = os.environ.get("DPS_README", "README.md")

# --------------------------------------------------------------------------- sanity
ROUND_TRIP_COST_EUR_MWH = 2 * FEE_EUR_MWH_PER_LEG + SLIPPAGE_EUR_MWH
assert min(THRESHOLD_GRID) >= ROUND_TRIP_COST_EUR_MWH, "a threshold below the round-trip cost trades negative edge"
