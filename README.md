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
Backtest, out of sample 2026-01-01 to 2026-10-09 (282 delivery days), up to the day before the first live signal: walk-forward with monthly refit, 10 MW per traded quarter hour, costs 0.25 €/MWh per leg plus 1.0 €/MWh slippage against the ID-AEP, weather data fixed at dataset revision `26ab842`.

| Metric | Model |
|---|---:|
| Net PnL | +133,198 € |
| Net per traded MWh | +3.75 € |
| Traded volume | 35,490 MWh |
| t-stat of daily PnL (Newey-West) | 1.77 |
| Sharpe p.a. (daily PnL) | 2.00 |
| Max drawdown | -58,738 € |
| Break-even slippage against the ID-AEP | 4.8 €/MWh |
| Net PnL, spread capped at ±200 €/MWh | +139,540 € (t 3.25) |

**Criterion fixed in advance** (daily PnL beats every baseline with HAC t > 2): **not met**. Significantly better than "Always short" (t 3.19); not significant against "Always long" (t -0.39), "Sign per quarter hour (28 d)" (t 0.17), "Last known sign" (t 0.75).

- "Always long" makes +190,570 € uncapped and +2,295 € with the spread capped at ±200 €/MWh: mostly spike premium. With capped spreads the model is ahead, but not significantly (t 1.29).
- The edge comes from the NWP features: without them -62,349 € (t -1.05).
- Asymmetric and concentrated: long +133,356 €, short -158 €; without the 10 best days -3,170 €.

**Assessment:** A measurable but weak edge, statistically not separable from simple baselines and dependent on execution quality against the index.

![Cumulative net PnL, model vs. baselines](reports/pnl.png)

Dashed line: first live signal (2026-10-10). Up to it the model line is the backtest, from it the live record (actual signals, `live/ledger.csv`). The baselines are simulated throughout. All numbers in this section are the backtest; the live numbers are under [Live track record](#live-track-record).

| Strategy | Net € | €/MWh | t (HAC) | Max DD € | Net €, spread capped ±200 |
|---|---:|---:|---:|---:|---:|
| **Model** | +133,198 | +3.75 | 1.77 | -58,738 | +139,540 |
| Always long | +190,570 | +2.82 | 1.38 | -129,624 | +2,295 |
| Always short | -393,580 | -5.82 | -2.86 | -398,874 | -205,305 |
| Sign per quarter hour (28 d) | +119,027 | +1.76 | 1.42 | -57,401 | +66,877 |
| Last known sign | +54,162 | +0.80 | 0.63 | -47,757 | -19,664 |

**Robustness** (excerpt; same splits, same costs):

| Variant | Net € | t (HAC) |
|---|---:|---:|
| **Main model** | +133,198 | 1.77 |
| with DA load forecast as a feature | +112,544 | 1.54 |
| without NWP features | -62,349 | -1.05 |
| NWP only at the vintage of the previous-runs archive | +101,530 | 1.53 |
| fixed threshold 2 €/MWh instead of selection | +21,416 | 0.19 |
| test start December 2025 | +111,498 | 1.44 |
| Same model, retrained with different random seeds (2 reruns) | +101,451 / +112,055 | 1.16 / 1.29 |
| One model instead of the average of five | -7,548 to +150,733 | -0.11 to 1.93 |

All 26 variants, cost sensitivity, long/short, monthly figures, ex-post regression and data check: [reports/REPORT.md](reports/REPORT.md).

**Ex post:** 1 GW of positive forecast error (actual minus TSO day-ahead forecast) moves the spread by -8.3 €/MWh for solar (t -14.3), -5.4 €/MWh for wind onshore (t -7.1), -6.0 €/MWh for wind offshore (t -5.6) (spread capped at ±200 €/MWh, Newey-West).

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
| NWP ICON-EU and ECMWF IFS at 16 points (hub-height wind, GHI, temperature, cloud cover) | [de-power-forecast-data](https://huggingface.co/datasets/akderekaan/de-power-forecast-data) (Open-Meteo) | per `available_at`, lead ≥ 24 h only; previous-runs archive up to 30 Sep 2026, complete runs from 10 Jun 2026 |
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
  1st/99th percentile, fixed hyperparameters. The forecast is the average of five models that
  differ only in their random seed (0–4, fixed in advance), which picks the 10 % of training
  rows held back for early stopping. One model alone still scatters a lot (robustness).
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
- **NWP timestamps verified against the data:** archive values can be matched exactly to
  individual model runs; none comes from a run with a shorter lead than stated. The measured
  publication times of the runs recorded live are below the bounds used.
- **Robustness:** every variant tested on the same splits: threshold rules, sizing, loss,
  regularization, bagging, a two-stage model on the TSO forecast errors, feature ablations, NWP
  vintage, test start, random seeds. All of it in [reports/REPORT.md](reports/REPORT.md).
- **Backtest period and data:** the backtest ends the day before the first live signal; from
  then on the live record is the result, and no day traded live is simulated again. It reads one
  fixed revision of the weather dataset, so the weekly rerun gives the same numbers.
  `reports/backtest.json` records the code commit, the dataset revision and the state of the
  data cache.

### Changes after the first backtest

1. **DA load forecast removed as a feature.** Its timestamp can't be verified, and its
   contribution can't be measured.
2. **Average of five models instead of one.** In the October 2026 backtest a single model
   scattered between about +45k € and +176k € depending on its random seed.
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
them are justified independently of the PnL. No further model changes are planned; from here on
the live track record decides.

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
- **Profile:** the edge leans long and depends on a few spike days.
- **NWP vintage not homogeneous:** from mid-June 2026 there are complete runs with fresher
  forecasts, since October only those. The variant that cuts this back to the archive vintage
  keeps most of the result (robustness table).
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
- **Parity with the backtest:** every Sunday the signals of the past week are recomputed with
  the backtest code on the data each signal saw (month model and features rebuilt on the dataset
  revisions recorded in the signal's `.json`). The run fails if a single position differs
  (`reports/parity.json`). Checked from delivery day 9 Dec 2026, the first signal after changes
  5 and 6.
- **Gaps:** a delivery day without a signal is listed below and doesn't silently go missing.
  There is none for 11 and 12 Oct 2026, because the workflow still depended on GitHub's cron
  alone at the time (which caused failures).
- **Rule state:** the first signal (delivery day 10 Oct 2026) was still made with threshold 0 and
  trades all 96 quarter hours; it counts under the rule that applied when it was created. From
  the next signal on, the cost floor applies.

<!-- LIVE:START -->
76 days settled (2026-10-10 to 2026-12-29): net +206,915 € on 8,752 MWh (+23.64 €/MWh). Days in profit: 27 of 76. t (HAC): 1.06. Max drawdown: -16,194 €. Without the best day (2026-12-07, +207,152 €): -236 €.

| Delivery day | Signal ready (UTC) | Quarter hours | MWh | Net € | Cumulative € |
|---|---|---:|---:|---:|---:|
| 2026-12-13 | 2026-12-12 10:17 | 64 | 160.0 | +2,017 | +215,587 |
| 2026-12-14 | 2026-12-13 10:17 | 39 | 97.5 | -1,323 | +214,263 |
| 2026-12-15 | 2026-12-14 10:17 | 64 | 160.0 | -1,021 | +213,242 |
| 2026-12-16 | 2026-12-15 10:17 | 37 | 92.5 | +1,402 | +214,644 |
| 2026-12-18 | 2026-12-17 10:17 | 60 | 150.0 | -1,299 | +213,345 |
| 2026-12-19 | 2026-12-18 10:17 | 39 | 97.5 | -197 | +213,148 |
| 2026-12-20 | 2026-12-19 10:17 | 20 | 50.0 | -130 | +213,018 |
| 2026-12-21 | 2026-12-20 10:17 | 54 | 135.0 | +725 | +213,743 |
| 2026-12-22 | 2026-12-21 10:17 | 54 | 135.0 | +1,346 | +215,088 |
| 2026-12-23 | 2026-12-22 10:17 | 65 | 162.5 | -2,266 | +212,822 |
| 2026-12-24 | 2026-12-23 10:30 | 64 | 160.0 | -358 | +212,464 |
| 2026-12-25 | 2026-12-24 10:17 | 62 | 155.0 | -1,395 | +211,069 |
| 2026-12-28 | 2026-12-27 10:23 | 93 | 232.5 | -1,065 | +210,003 |
| 2026-12-29 | 2026-12-28 10:17 | 78 | 195.0 | -3,088 | +206,915 |

No signal on 2026-10-11, 2026-10-12, 2026-12-30: no run completed in the signal window. No signal on 2026-12-17: blocked by the data check at the decision time, no known spread history (ID-AEP of 2026-12-14 missing). No signal on 2026-12-26: blocked by the data check at the decision time, no day-ahead prices of 2026-12-25. No signal on 2026-12-27: blocked by the data check at the decision time, no day-ahead prices of 2026-12-26. No signal on 2026-12-31: blocked by the data check at the decision time, no day-ahead prices of 2026-12-30. No signal on 2027-01-02: blocked by the data check at the decision time, no day-ahead prices of 2027-01-01. No signal on 2027-01-03: blocked by the data check at the decision time, no day-ahead prices of 2027-01-02.

Waiting for ID-AEP: 2027-01-01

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
python -m dps parity              # last week's live signals against the backtest code
```

- **Operations:** workflows in `.github/workflows`, started from outside via the
  `workflow_dispatch` API: `Live` (signal 11:15, backup 11:30, settlement 18:30; live block in the
  README refreshed daily), `Backtest` (Sundays 07:00: everything from scratch, the backtest on its
  fixed data, baselines and live record on the chart up to the newest day, parity check; results
  block in the README); plus `CI`. Optional secrets `ENTSOE_API_KEY`, `NTP_CLIENT_ID` and
  `NTP_CLIENT_SECRET` for the official APIs.
- **Code:** all assumptions in `dps/config.py`; the live monthly models in `live/models/`;
  features strictly by availability in `features.py`; the PnL function for backtest and live in
  `trading.py`; plus `model.py`, `backtest.py`, `robustness.py`, `checks.py`, `live.py`,
  `parity.py` and `report.py`.

Code: MIT. Data: ENTSO-E Transparency Platform, netztransparenz.de, Open-Meteo/DWD/ECMWF,
Energy-Charts; their terms of use apply. Not investment advice.
