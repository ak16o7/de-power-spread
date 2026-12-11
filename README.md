# DE Power Spread

A day-ahead/intraday spread strategy for the German power market (DE-LU), per quarter hour. At
11:00 on D-1, one hour before the SDAC day-ahead auction closes, a model forecasts the spread
ID-AEP − day-ahead for each of the 96 quarter hours of D. Where the forecast is large enough,
the strategy buys (spread expected positive) or sells (expected negative) 10 MW in the auction
and closes the position intraday, valued at the ID-AEP.

The inputs are free: ICON-EU and ECMWF IFS forecasts, day-ahead prices and the published
ID-AEP. Walk-forward backtest from January 2026; live since 10 October 2026, with every signal
committed to this repository before the auction.

**Hypothesis.** The day-ahead price reflects the expectation at auction time; the ID − DA spread
is driven mainly by forecast errors for wind and PV (ex-post regression in the report). The
question is whether the forecasts available at 11:00 (weather situation, revisions, disagreement
between ICON and ECMWF) carry systematic information about the sign of the spread that is usable
after costs.

![Model: backtest, then live](reports/track.png)

The shaded part is the backtest (hypothetical), the rest is the live record from
[`live/ledger.csv`](live/ledger.csv). Both keep their own numbers; the line only continues so
the timeline reads in one piece. Redrawn every Sunday.

## Strategy

| | |
|---|---|
| Decision time | 11:00 local on D-1; only data published by then is used |
| Product | DE-LU day-ahead quarter hours of D, 10 MW per traded quarter hour |
| Entry | price-independent bid in the SDAC auction, filled at the day-ahead price |
| Exit | close-out in continuous intraday, valued at the ID-AEP: the volume-weighted price of the last trades in the quarter-hour product up to 500 MW, topped up with the hourly product when volume is thin (the index of the reBAP coupling, in substance ID500). A benchmark, not an executable price |
| Position | sign(ŝ) × 10 MW where \|ŝ\| > θ, else flat; ŝ is the forecast spread, θ the monthly threshold |
| PnL | side × (ID-AEP − DA) × 2.5 MWh − costs, per quarter hour |
| Costs | 0.25 €/MWh per leg + 1.0 €/MWh slippage against the ID-AEP = 1.5 €/MWh round trip |
| Missing ID-AEP | (less than 500 MW traded) booked as a loss of 10 €/MWh |
| Imbalance | none: the position is always closed before delivery, no exposure to the reBAP |
| Data guard | no trade on a day without D-1 prices, without spread history, or with weather older than 30 h |

## Model

- **Target:** s = ID-AEP − DA in €/MWh per quarter hour, winsorized at the 1st and 99th
  percentile of the training window. The winsorizing applies to training only; PnL uses the
  raw spread.
- **Estimator:** scikit-learn `HistGradientBoostingRegressor` with squared error, learning rate
  0.05, at most 300 iterations, 31 leaf nodes, at least 200 samples per leaf, L2 regularization
  1.0 and scikit-learn's default early stopping (random 10 % holdout). The forecast is the mean
  of five fits with seeds 0–4; the seed only sets the early-stopping holdout.
- **Threshold:** θ ∈ {2, 5, 10, 15, 20, 30} €/MWh, every value above the round-trip cost. Each
  month the model is fitted on the training window without its newest 28 days, θ is the grid
  value with the highest net PnL on those 28 days (ties go to the larger θ), and then the model
  is refitted on the whole window.
- **Walk-forward:** one model and one θ per delivery month. The training window is every
  quarter hour since 1 Oct 2025 whose ID-AEP was known at the month's first decision time
  (expanding window, at least 60 days). Backtest and live run the same code; live stores the month's model
  in [`live/models/`](live/models).

### Features

All features describe the delivery quarter hour, as known at 11:00 on D-1.

| Group | Features |
|---|---|
| Weather, per model (ICON-EU, ECMWF IFS) | newest forecast with lead ≥ 24 h, hourly values interpolated to quarter hours: wind capacity factor onshore (mean of 13 points) and offshore (3 points) from hub-height wind via a generic power curve (cut-in 3, rated 12, cut-out 25 m/s); GHI, clear-sky index, 2 m temperature and cloud cover (onshore mean) |
| Weather revision | change of onshore wind, offshore wind and GHI against the forecast available 24 h earlier |
| Model disagreement | ECMWF − ICON for onshore wind, offshore wind and GHI |
| Power proxy | wind onshore, wind offshore and solar MW (capacity factor or GHI × installed capacity), their sum |
| Day-ahead D-1 | price of the same quarter hour, daily mean, daily standard deviation, price minus daily mean |
| Spread history | days with a published ID-AEP (D-3 and older): same-quarter-hour mean over 14 and 28 days, last known value, 7-day mean and mean absolute spread |
| Calendar | quarter hour of the day, weekday, weekend or nationwide holiday, solar elevation |

### Point in time

Every input carries the time it became available; the features use only what was available at
11:00. A test corrupts or deletes everything published later and checks that the features don't
change.

| Data | Source | Available |
|---|---|---|
| Day-ahead prices DE-LU | ENTSO-E (A44), or Energy-Charts without a key | day d from 13:30 on d−1 |
| ID-AEP | netztransparenz.de | day d from 00:00 on d+2, so the newest at 11:00 on D-1 is D-3 |
| ICON-EU, ECMWF IFS at 16 points | [de-power-forecast-data](https://huggingface.co/datasets/akderekaan/de-power-forecast-data) (Open-Meteo) | per value (`available_at`): run time plus the measured publication delay, or a fixed delay of 4.5 h (ICON-EU) and 8.5 h (ECMWF) where none was measured |
| Installed wind and PV capacity | Energy-Charts | value of month M−2 |

## Backtest

Hypothetical: the model as above, walk-forward on the test months before the first live signal.
The specification was settled on this period, so the backtest shows how the idea performs, not
proof that it works. It reads a fixed revision of the weather dataset, and all packages are
pinned; `python -m dps verify` reruns it and compares every number.

<!-- RESULTS:START -->
2026-01-01 to 2026-10-09, 282 delivery days. Walk-forward: the model is refit at the start of every month on what was known then and trades that month. 10 MW per traded quarter hour, costs 0.25 €/MWh per leg plus 1.0 €/MWh slippage against the ID-AEP.

![Cumulative net PnL, backtest](reports/pnl.png)

| Strategy | Net PnL € | € per MWh | t-stat | Sharpe | Max drawdown € | Net PnL €, spread capped ±200 |
|---|---:|---:|---:|---:|---:|---:|
| **Model** | +133,198 | +3.75 | 1.77 | 2.00 | -58,738 | +139,540 |
| Always long | +190,570 | +2.82 | 1.38 | 1.90 | -129,624 | +2,295 |
| Always short | -393,580 | -5.82 | -2.86 | -3.92 | -398,874 | -205,305 |
| Sign per quarter hour (28 d) | +119,027 | +1.76 | 1.42 | 1.72 | -57,401 | +66,877 |
| Last known sign | +54,162 | +0.80 | 0.63 | 0.71 | -47,757 | -19,664 |

t-stat and Sharpe from daily PnL. Model minus baseline, daily PnL (Newey-West): always long t -0.39, always short t 3.19, sign per quarter hour (28 d) t 0.17, last known sign t 0.75. Criterion fixed in advance, beat every baseline with t > 2: **not met**.

The best day (2026-09-01) alone brings +24,765 €; without the 10 best days -3,170 € remain. With the spread capped at ±200 €/MWh, so that single spikes can't decide it, the model makes +139,540 € (t 3.25). Without the weather features: -62,349 €.

Costs, price spikes, months, sensitivity and data checks: [reports/REPORT.md](reports/REPORT.md).

<!-- RESULTS:END -->

## Live track record

Every day at 11:15 (backup 11:30) an external scheduler starts the `Live` GitHub Action. It
computes the positions for D+1 with the month's stored model and the newest data published by
11:00, and commits [`signals/YYYY-MM-DD.csv`](signals) (side, size and forecast per quarter
hour) with a JSON file holding the threshold, the data revisions and the model file. The push
time proves the signal existed before gate closure; a signal finished after 11:50 is not
counted. Once the ID-AEP is published (18:30 run), the signal is settled with the backtest's PnL
function into [`live/ledger.csv`](live/ledger.csv). Until 30 November 2026 every live signal
refit the model, and until 7 December it ran at 10:47; since then live uses one model per month
and an information cut-off at 11:00, as the backtest does.

<!-- LIVE:START -->
60 days settled (2026-10-10 to 2026-12-10): net +209,933 € on 6,495 MWh (+32.32 €/MWh). Days in profit: 21 of 60. t (HAC): 1.09. Max drawdown: -15,778 €. Without the best day (2026-12-07, +207,152 €): +2,781 €.

| Delivery day | Signal ready (UTC) | Quarter hours | MWh | Net € | Cumulative € |
|---|---|---:|---:|---:|---:|
| 2026-11-27 | 2026-11-26 09:49 | 0 | 0.0 | +0 | +2,519 |
| 2026-11-28 | 2026-11-27 09:49 | 7 | 17.5 | -1,004 | +1,515 |
| 2026-11-29 | 2026-11-28 09:49 | 0 | 0.0 | +0 | +1,515 |
| 2026-11-30 | 2026-11-29 09:49 | 0 | 0.0 | +0 | +1,515 |
| 2026-12-01 | 2026-11-30 09:50 | 57 | 142.5 | -4,804 | -3,289 |
| 2026-12-02 | 2026-12-01 09:49 | 52 | 130.0 | -249 | -3,539 |
| 2026-12-03 | 2026-12-02 09:49 | 64 | 160.0 | +17,095 | +13,557 |
| 2026-12-04 | 2026-12-03 09:49 | 70 | 175.0 | +14,036 | +27,592 |
| 2026-12-05 | 2026-12-04 09:49 | 76 | 190.0 | -11,859 | +15,733 |
| 2026-12-06 | 2026-12-05 09:49 | 55 | 137.5 | +225 | +15,958 |
| 2026-12-07 | 2026-12-06 09:49 | 95 | 237.5 | +207,152 | +223,109 |
| 2026-12-08 | 2026-12-07 09:49 | 86 | 215.0 | -7,517 | +215,592 |
| 2026-12-09 | 2026-12-08 10:17 | 46 | 115.0 | -8,261 | +207,332 |
| 2026-12-10 | 2026-12-09 10:17 | 54 | 135.0 | +2,601 | +209,933 |

No signal (no run started in time, or the data guard blocked; reason in the Actions log): 2026-10-11, 2026-10-12

Waiting for ID-AEP: 2026-12-11, 2026-12-12

<!-- LIVE:END -->

## Limitations

- **The ID-AEP is not a price you can trade at.** Real execution in the last hours before
  delivery depends on timing and order book depth. The break-even slippage in the report shows
  how much the strategy can give up before the profit is gone.
- **A few price spikes decide the result.** Most quarter hours earn little; the PnL comes from a
  handful of days, in the backtest and live.
- **Small numerical differences matter.** Positions near the threshold flip with tiny changes
  (another package version, another seed) and move the backtest by tens of thousands of euros.
  Packages are pinned; the sensitivity table in the report shows the spread across seeds.
- **10 MW is assumed to move no price.**

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

python -m pytest                  # tests, including the lookahead test
python -m dps fetch --full        # prices since 2025-10-01 (free sources without API keys)
python -m dps run --robustness    # backtest, sensitivity, ex-post regression, data check, report
python -m dps verify              # rerun the backtest and compare every number
python -m dps track               # backtest-then-live chart
```

All assumptions are in [`dps/config.py`](dps/config.py). Workflows: `Live` (signal and
settlement), `Backtest` (Sundays: reproduction check and chart), `CI`. Optional secrets:
`ENTSOE_API_KEY`, `NTP_CLIENT_ID`, `NTP_CLIENT_SECRET`.

Code: MIT. Data: ENTSO-E, netztransparenz.de, Open-Meteo/DWD/ECMWF, Energy-Charts; their terms
of use apply. Not investment advice.
