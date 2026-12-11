# DE Power Spread

Systematic day-ahead/intraday spread strategy for DE-LU at quarter-hour resolution. Positions
are taken per quarter hour in the day-ahead auction (decision at 11:00 D-1, before gate closure
at 12:00), closed out in continuous intraday trading and valued at the ID-AEP. The signal comes
only from freely available data, at its core NWP forecasts (ICON-EU, ECMWF IFS). Evaluated
walk-forward against naive baselines with a success criterion fixed in advance, and since
October 2026 also as a live track record with public timestamps.

**Hypothesis.** The DA price reflects the expectation at auction time; the ID − DA spread is
driven mainly by forecast errors for wind and PV (ex-post regression below). The question is
whether the forecasts available at 11:00 (weather situation, revisions, disagreement between
ICON and ECMWF) carry systematic information about the sign of the spread that is usable after
costs.

## Results

<!-- RESULTS:START -->
Out of sample 2026-01-01 to 2026-12-04 (338 delivery days), walk-forward with monthly refit, 10 MW per traded quarter hour, costs 0.25 €/MWh per leg plus 1.0 €/MWh slippage against the ID-AEP. As of 2026-12-06.

| Metric | Model |
|---|---:|
| Net PnL | +156,016 € |
| Net per traded MWh | +4.04 € |
| Traded volume | 38,655 MWh |
| t-stat of daily PnL (Newey-West) | 1.99 |
| Sharpe p.a. (daily PnL) | 2.05 |
| Max drawdown | -69,591 € |
| Break-even slippage against the ID-AEP | 5.0 €/MWh |
| Net PnL, spread capped at ±200 €/MWh | +154,778 € (t 3.32) |

**Criterion fixed in advance** (daily PnL beats every baseline with HAC t > 2): **not met**. Significantly better than "Always short" (t 3.33); not significant against "Always long" (t -0.25), "Sign per quarter hour (28 d)" (t 0.64), "Last known sign" (t 0.99).

- "Always long" makes +196,159 € uncapped and +10,323 € with the spread capped at ±200 €/MWh: mostly spike premium. With capped spreads the model is ahead, but not significantly (t 1.23).
- The edge comes from the NWP features: without them -45,139 € (t -0.70).
- Asymmetric and concentrated: long +152,066 €, short +3,950 €; without the 10 best days +5,512 €.
- The first version, fixed before the first backtest, comes to +193,196 € (t 2.62); the changes after that are documented below.

**Assessment:** A measurable but weak edge, statistically not separable from simple baselines and dependent on execution quality against the index.

![Cumulative net PnL, model vs. baselines](reports/pnl.png)

| Strategy | Net € | €/MWh | t (HAC) | Max DD € | Net €, spread capped ±200 |
|---|---:|---:|---:|---:|---:|
| **Model** | +156,016 | +4.04 | 1.99 | -69,591 | +154,778 |
| Always long | +196,159 | +2.42 | 1.30 | -129,624 | +10,323 |
| Always short | -439,519 | -5.42 | -2.92 | -490,198 | -253,683 |
| Sign per quarter hour (28 d) | +101,044 | +1.25 | 1.12 | -57,401 | +38,529 |
| Last known sign | +39,512 | +0.49 | 0.43 | -66,427 | -31,676 |

**Robustness** (excerpt; same splits, same costs):

| Variant | Net € | t (HAC) |
|---|---:|---:|
| First version (fixed before the first backtest) | +193,196 | 2.62 |
| **Main model** | +156,016 | 1.99 |
| with DA load forecast as a feature | +170,670 | 2.22 |
| without NWP features | -45,139 | -0.70 |
| NWP only at the vintage of the previous-runs archive | +135,880 | 1.73 |
| fixed threshold 2 €/MWh instead of selection | +34,947 | 0.28 |
| test start December 2025 | +134,315 | 1.67 |
| Single fit instead of seed mean (seeds 0–4) | +35,233 to +145,396 | 0.45 to 1.90 |

All 27 variants, cost sensitivity, long/short, monthly figures, ex-post regression and data check: [reports/REPORT.md](reports/REPORT.md).

**Ex post:** 1 GW of positive forecast error (actual minus TSO day-ahead forecast) moves the spread by -8.2 €/MWh for solar (t -14.1), -5.2 €/MWh for wind onshore (t -6.6), -6.0 €/MWh for wind offshore (t -5.6) (spread capped at ±200 €/MWh, Newey-West).

<!-- RESULTS:END -->

## Setup

### Trade and PnL

- **Entry:** price-independent bid in the SDAC auction, 10 MW per quarter hour, long (buy) or
  short (sell). 15-minute MTU since 1 October 2025; that is where the history starts.
- **Exit:** close-out in continuous intraday before delivery, valued at the ID-AEP. The ID-AEP
  is the volume-weighted price of the last trades in the quarter-hour product up to 500 MW,
  topped up with the hourly product when volume is too thin, i.e. the index used for the reBAP
  coupling (in substance ID500).
- **PnL per quarter hour:** position × (ID-AEP − DA) × 2.5 MWh, minus 0.25 €/MWh per leg and
  1 €/MWh slippage against the index. If the ID-AEP is missing (below 500 MW volume), a loss of
  10 €/MWh is booked instead of dropping the position.
- **No imbalance exposure:** the balancing group is always balanced before delivery; there is
  no speculation on the reBAP.
- **Critical assumption:** execution at the index plus slippage. The ID-AEP is not tradable;
  real fills depend on timing, order book depth and the bid-ask spread. The break-even slippage
  in the results shows how much execution loss against the index the edge can take. Intraday
  tick data (EPEX) would replace the assumption; only the index is freely available.

### Information at 11:00 D-1

| Data | Source | Used from |
|---|---|---|
| DA prices DE-LU per quarter hour | ENTSO-E A44, without a key SMARD via Energy-Charts | 13:30 on the day before delivery; as a feature, the D-1 curve |
| ID-AEP per quarter hour | netztransparenz.de (WebAPI or CSV download) | 00:00 on D+2 (conservative, observed: D+1); the latest label at decision time is D-3 |
| NWP ICON-EU and ECMWF IFS at 16 points (hub-height wind, GHI, temperature, cloud cover) | [de-power-forecast-data](https://huggingface.co/datasets/akderekaan/de-power-forecast-data) (Open-Meteo) | per `available_at`, lead ≥ 24 h only; previous-runs archive (a month's file arrives after the month ends); complete runs where the dataset has them (backfilled step by step, as of Dec 2026 ECMWF back to autumn 2025 and ICON-EU to April 2026), recorded live from 30 Sep 2026 |
| Installed wind and PV capacity | Energy-Charts | month M−2 |
| Actual generation (A75), TSO DA forecast wind/PV (A69, 18:00 D-1) | ENTSO-E via the dataset | ex post only, never as a feature |
| Load and DA load forecast (A65) | ENTSO-E, without a key Energy-Charts | ex post only; not a feature, because publication and revision times can't be verified |

### Features

- **NWP per model:** capacity factor proxy onshore and offshore (generic power curve), GHI,
  clear-sky index, temperature, cloud cover; revision against the state 24 h earlier;
  disagreement ECMWF − ICON.
- **Power proxy:** wind and PV MW from capacity factor or GHI and installed capacity.
- **DA curve D-1:** price of the quarter hour, daily mean, standard deviation, shape.
- **Spread history** (published days only): slot mean over 14 and 28 days, last known slot,
  7-day mean and mean absolute value.
- **Calendar:** quarter hour, weekday, weekend or nationwide holiday, sun position.

### Model and decision rule

- **Model:** HistGradientBoostingRegressor on the spread, training target winsorized at the
  1st/99th percentile, fixed hyperparameters. The forecast is the mean of five seeds. The seed
  only drives the early-stopping holdout, but single fits still scatter a lot (robustness).
- **Signal:** position = sign of the forecast if |forecast| exceeds the threshold. The threshold
  comes from {2, 5, 10, 15, 20, 30} €/MWh, so it is never below the round-trip cost of
  1.5 €/MWh, and is chosen monthly on the last 28 labelled days with a model that has not seen
  those days.
- **Walk-forward:** monthly refit; labels only as far as they were published at the decision for
  the month's first delivery day. The first test month with at least 60 labelled days is
  January 2026. Live works the same way: the first signal of a delivery month fits model and
  threshold and stores both in `live/models/YYYY-MM.pkl.gz` (with data state, code commit and
  threshold in the `.json` next to it); every later signal of the month loads exactly that
  object.
- **Data guard:** no trading without D-1 DA prices, spread history and both NWP models, or if
  the latest forecast is older than 30 h. Identical in backtest and live.

## Validation

- **Baselines:**

  | Baseline | Rule |
  |---|---|
  | Always long / always short | the same direction every quarter hour |
  | Sign per quarter hour (28 d) | sign of the mean spread in the same slot over the last 28 known days |
  | Last known sign | sign of the spread in the same slot on the latest known day (D-3) |

- **Success criterion,** fixed since the first commit: the model beats every baseline in daily
  PnL with HAC t > 2 (Newey-West, 5 lags).
- **Lookahead test:** all data published after the decision is corrupted: DA from the delivery
  day on, ID-AEP from D-2 on, load forecasts for later days, capacity months not yet usable,
  NWP of all vintages and variables. The features must stay identical. The day of the clock
  change (100 quarter hours) and an early live decision are checked too. A mutation test shows
  that the test catches planted bugs.
- **NWP timestamps checked against the data:** most archive values can be matched exactly to a
  single model run. A very small share comes from a run with a shorter lead than stated. For
  ECMWF the measured publication times of the runs recorded live stay below the bound the archive
  rows assume; for ICON-EU some runs came out later than that bound. Figures in the data check in
  [reports/REPORT.md](reports/REPORT.md).
- **Robustness:** every variant tested on the same splits: threshold rules, sizing, loss,
  regularization, bagging, a two-stage model on the TSO forecast errors, feature ablations, NWP
  vintage, test start, seeds. All of it in [reports/REPORT.md](reports/REPORT.md).
- **Reproducibility:** `reports/backtest.json` records the code commit, the dataset revision and
  the state of the data cache.

### Changes after the first backtest

1. **DA load forecast removed as a feature.** Its timestamp can't be verified, and its
   contribution can't be measured.
2. **Seed mean instead of a single fit.** In the October 2026 backtest a single fit scattered
   between about +45k € and +176k € across seeds.
3. **Threshold never below costs** (since 9 October 2026). Before, the grid contained 0 €/MWh; in
   three test months that meant trading every quarter hour, even on forecasts of a few cents and
   so an expected margin below costs. Effect at the time: about 8 % less volume, higher margin
   per MWh, PnL practically unchanged.
4. **Bug fix:** installed capacity was looked up by UTC month instead of local delivery month.
5. **One model per month live** (from delivery month December 2026). Until 30 Nov 2026 every live
   signal refitted model and threshold: with the month's training window, but on the latest data
   state each time. Data revisions alone could shift them mid-month; on 3 Nov 2026 the threshold
   jumped from 20 to 30 €/MWh with the same 394 training days. That contradicted the documented
   rule. Backtest and rule stay as they are; only the implementation now follows the rule. A
   one-off comparison on a pinned data state (`c91a7e43`, 1 Jan – 22 Nov 2026) shows that the
   refit cadence does not drive the PnL: monthly refit +134.6k €, weekly +99.8k €, daily with
   all labels known at the time +134.2k € (daily minus monthly −1 € per day, t = −0.01). The
   threshold is sensitive, though: with a daily refit it changes on 144 of 326 days.
6. **Live signal only after 11:00** (from December 2026). Until then the signal ran at 10:47 on
   the data as of 10:47, while the backtest uses everything published by 11:00. In winter the
   06 UTC ICON-EU run falls in between: published around 10:30, but in the dataset only with the
   recorder's next upload, usually between 10:35 and 10:55. Live therefore had it on 12 of 35
   days from 26 Oct to 29 Nov 2026, the backtest on practically all of them. The signal window
   now opens at 11:10 (on the days checked, the upload with the 11:00 state arrived between 11:04
   and 11:10) and the information cut-off stays at 11:00, so live sees the same as the backtest.
   Model and backtest do not change. According to the backtest the run isn't worth much (without
   it −5.2k € on those 35 days, t = −0.6); the point is that live and backtest match. A later
   start doesn't help if a run is missing entirely: for delivery days 2 and 3 Dec 2026 the 00,
   03 and 06 UTC ICON runs were missing, and the signal used the 21 UTC run from the evening
   before. Since then every signal notes when a run is missing that is certainly out by 11:00
   (ICON-EU 03 UTC, ECMWF 00 UTC); the live block lists those days. Trading goes ahead anyway,
   as in the backtest.

Points 1–4 came up while checking the test results, points 5 and 6 in live operation; all of
them are justified independently of the PnL. Whether the three model changes raised or lowered
the test PnL can't be said: single models scatter by seed by a multiple of the differences
(robustness table). The first version is reported in the results and in the robustness table,
the old threshold rule as a separate variant. No further model changes are planned; from
here on the live track record decides.

At year end the obvious weak spots were run as variants: separate rules for long and short,
calibration, more weight on recent days, shorter training windows, a daily bias correction, a
target without winsorizing. On the same splits no variant beats the main model beyond noise, and
several are clearly worse. Details in
[research/2026-12-review](research/2026-12-review/README.md).

## Limitations

- **Execution:** index instead of fills. The break-even slippage is the number that matters.
  Whether it is achievable can only be answered with order book data.
- **Sample:** a good nine months out of sample, one seasonal cycle, fat tails. A t around 2 is
  not very solid.
- **Profile:** the edge leans long and depends on a few spike days. A single day can move the
  headline by a six-figure amount; the results block shows the result without the ten best
  days, the live block the result without the best day.
- **Numerical sensitivity:** the result hinges on tiny numerical details. With pandas 3.0.2
  instead of 3.1.2 the same backtest on the same data came out at +207.9k instead of +158.8k
  (test to 4 Dec 2026). The features differ only in the fifth decimal, but 9 % of the quarter
  hours end up on the other side of the threshold; random noise of 1e-7 on the features flips
  about as many. Single fits with different seeds scatter even more (robustness table). The
  headline number therefore carries an uncertainty of several tens of thousands of euros from computation alone.
  Every package in `requirements.txt` is pinned so that the weekly run is reproducible; an update
  is a change of its own, with the new backtest next to the old one.
- **NWP vintage not homogeneous:** complete runs with fresher forecasts exist only for part of
  the history and are backfilled step by step. Each backfill changes the features of those months
  and with them the backtest numbers; every result carries the dataset revision (footer of
  REPORT.md). The variant that cuts everything back to the archive vintage is in the robustness
  table.
- **Backtest and live see different weather data from October 2026 on.** Since 30 Sep 2026
  every model run is recorded live. The previous-runs archive for a month still lands in the
  dataset after the month has ended, and the backtest uses it for those days as well; for some
  hours it pushes the recorded runs aside. Live only has the archive for months that had ended
  before its monthly fit, and never for the day it trades. The archive values are forecasts that
  were out before the decision according to their timestamps, so this is not lookahead, but it
  is not exactly what live saw: in November cloud cover differed by up to 13 percentage points
  and temperature by up to 1.2 °C. Because the model is so sensitive, that is enough to flip
  the monthly threshold: for December 2026 live chose 5 €/MWh, the backtest 20 (run of 6 Dec)
  and 15 (data as of 10 Dec). Dropping the archive from October on would make the data match
  but moves the result just as much the other way: the December threshold becomes 30 and the
  backtest no longer trades 7 Dec (+142k in the version with the archive). For October onwards
  the live track record is the reference, not the backtest.
- **A signal, not a trading system:** the setup tests whether an edge exists. For trading it
  lacks a calibration of the forecast to the expected spread (on average only about a quarter of
  the forecast deviation materializes), position sizing by expected value and risk, limits, and
  explicit handling of tail risk, e.g. via quantile forecasts. Deliberately not added: tuning
  any of these knobs on the same nine months would be fitting to the test period.
- **Smaller points:** installed capacity is today's data state (late registrations are small).
  Only nationwide holidays are used. Market impact is not modelled (10 MW against a 500 MW
  index). There is no portfolio context and no intraday auctions (IDA).

## Live track record

- **Process:** every day at 11:15 an external scheduler (https://cron-job.org/) starts the GitHub
  Action via the API (11:30 as a backup, 18:30 for settlement). The information cut-off is
  11:00; the signal only runs afterwards so that everything published by 11:00 is in the dataset
  (change 6). The action creates the positions for D+1 and commits them to `signals/`. Push time
  and run log show that the signal existed before gate closure. GitHub's own cron is only a
  fallback: it starts scheduled runs on a best-effort basis and did not start a single one inside
  the window from 9 to 11 Oct 2026.
- **Same procedure as the backtest:** same monthly model, same threshold rule, same availability
  filter, same data guard; a test checks they match. Since December 2026 the monthly model is a
  single stored object live as well (change 5); before, it was refitted for every signal. A
  signal finished after 11:50 is flagged and not counted.
- **Settlement:** after the ID-AEP is published, with the same PnL function
  (`live/ledger.csv`). This is the only test on data nobody knew when the model was fixed.
- **Gaps:** a delivery day without a signal is listed below and doesn't silently go missing.
  There is none for 11 and 12 Oct 2026, because the workflow still depended on GitHub's cron
  alone at the time (which caused failures).
- **Rule state:** the first signal (delivery day 10 Oct 2026) was still made with threshold 0 and
  trades all 96 quarter hours; it counts under the rule that applied when it was created. From
  the next signal on, the cost floor applies.

<!-- LIVE:START -->
59 Tage abgerechnet (2026-10-10 bis 2026-12-09): netto +207 332 € auf 6 360 MWh (+32,60 €/MWh). Tage im Plus: 20 von 59. t (HAC): 1,07. Max. Drawdown: -15 778 €.

| Liefertag | Signal fertig (UTC) | Viertelstunden | MWh | Netto € | kumuliert € |
|---|---|---:|---:|---:|---:|
| 2026-11-26 | 2026-11-25 09:50 | 0 | 0,0 | +0 | +2 519 |
| 2026-11-27 | 2026-11-26 09:49 | 0 | 0,0 | +0 | +2 519 |
| 2026-11-28 | 2026-11-27 09:49 | 7 | 17,5 | -1 004 | +1 515 |
| 2026-11-29 | 2026-11-28 09:49 | 0 | 0,0 | +0 | +1 515 |
| 2026-11-30 | 2026-11-29 09:49 | 0 | 0,0 | +0 | +1 515 |
| 2026-12-01 | 2026-11-30 09:50 | 57 | 142,5 | -4 804 | -3 289 |
| 2026-12-02 | 2026-12-01 09:49 | 52 | 130,0 | -249 | -3 539 |
| 2026-12-03 | 2026-12-02 09:49 | 64 | 160,0 | +17 095 | +13 557 |
| 2026-12-04 | 2026-12-03 09:49 | 70 | 175,0 | +14 036 | +27 592 |
| 2026-12-05 | 2026-12-04 09:49 | 76 | 190,0 | -11 859 | +15 733 |
| 2026-12-06 | 2026-12-05 09:49 | 55 | 137,5 | +225 | +15 958 |
| 2026-12-07 | 2026-12-06 09:49 | 95 | 237,5 | +207 152 | +223 109 |
| 2026-12-08 | 2026-12-07 09:49 | 86 | 215,0 | -7 517 | +215 592 |
| 2026-12-09 | 2026-12-08 10:17 | 46 | 115,0 | -8 261 | +207 332 |

Kein Signal (kein Lauf rechtzeitig gestartet oder Data Guard, Grund im Actions-Log): 2026-10-11, 2026-10-12

Warten auf ID-AEP: 2026-12-10, 2026-12-11

<!-- LIVE:END -->

## Reproduction

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python -m pytest                  # tests incl. the lookahead test
python -m dps demo                # full pipeline on synthetic data

python -m dps fetch --full        # data since 2025-10-01 (without API keys via free sources)
python -m dps run                 # ex-post regression, backtest, report, README
python -m dps run --robustness    # plus all variants and the data check (about 1 h)
```

- **Operations:** workflows in `.github/workflows`, started from outside via the
  `workflow_dispatch` API: `Live` (signal 11:15, backup 11:30, settlement 18:30; live block in the
  README refreshed daily), `Backtest` (Sundays 07:00 everything from scratch, results block in
  the README); plus `CI`. Optional secrets `ENTSOE_API_KEY`, `NTP_CLIENT_ID` and
  `NTP_CLIENT_SECRET` for the official APIs.
- **Code:** all assumptions in `dps/config.py`; the live monthly models in `live/models/`;
  features strictly by availability in `features.py`; the PnL function for backtest and live in
  `trading.py`; plus `model.py`, `backtest.py`, `robustness.py`, `checks.py`, `live.py` and
  `report.py`.

Code: MIT. Data: ENTSO-E Transparency Platform, netztransparenz.de, Open-Meteo/DWD/ECMWF,
Energy-Charts; their terms of use apply. Not investment advice.
