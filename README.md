# DE Power Spread

A day-ahead/intraday spread strategy for the German power market, per quarter hour. At 11:00 on
the day before delivery, before the day-ahead auction closes, a model forecasts for every quarter
hour whether intraday will clear above or below the day-ahead price, and takes a 10 MW position
in the auction: long, short or none. The position is closed in intraday and valued at the
ID-AEP.

The forecast uses only freely available data, mainly weather forecasts (ICON-EU, ECMWF).
Backtested on January to early October 2026, live since 10 October 2026 with a public,
timestamped signal every day.

**Idea.** The day-ahead price is set at noon on the day before, on the wind and solar forecasts
known then. By delivery the forecasts have moved, and intraday prices follow. Where the newest
weather forecasts at 11:00 already point to a forecast error, the spread is predictable.

## How it trades

| | |
|---|---|
| Decision | 11:00 on D-1, before day-ahead gate closure at 12:00 |
| Position | 10 MW per quarter hour of D: long, short or none |
| Entry | day-ahead auction price (SDAC) |
| Exit | ID-AEP, the volume-weighted price of the last 500 MW traded intraday before delivery |
| Costs | 0.25 €/MWh per leg plus 1.0 €/MWh slippage on exit, 1.5 €/MWh round trip |
| Trade if | the forecast spread exceeds a threshold, chosen monthly from 2–30 €/MWh |

PnL per quarter hour = position × (ID-AEP − day-ahead) × 2.5 MWh − costs. If the ID-AEP is
missing (less than 500 MW traded), a loss of 10 €/MWh is booked.

## Model

- **Target:** the spread ID-AEP − day-ahead per quarter hour.
- **Features,** all as known at 11:00 on D-1: weather forecasts for 16 points in Germany (wind at
  hub height, solar radiation, temperature, cloud cover) from ICON-EU and ECMWF, turned into
  wind and solar MW with the installed capacity; the day-ahead prices of D-1; the spread history
  up to D-3, the newest day already published; calendar.
- **Model:** gradient boosting (scikit-learn), mean of five fits with different seeds. Spikes
  are clipped at the 1st/99th percentile for training only.
- **Walk-forward:** at the start of every month the model is refit on everything known then, the
  threshold is chosen on the most recent 28 days, and both stay fixed for the month. Backtest
  and live use the same code.
- **No lookahead:** every input carries the time it became available, and only what was
  available at 11:00 is used. A test corrupts everything published later and checks that the
  features don't change.

| Data | Source |
|---|---|
| Day-ahead prices | ENTSO-E, or Energy-Charts without a key |
| ID-AEP | netztransparenz.de |
| Weather forecasts | [de-power-forecast-data](https://huggingface.co/datasets/akderekaan/de-power-forecast-data) (Open-Meteo: DWD, ECMWF) |
| Installed capacity | Energy-Charts |

## Backtest

Hypothetical: what the model would have earned on the months before the first live signal.
The model was designed on this period, so it shows that the idea works, not that it will.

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

Actual signals: every day at 11:15 a GitHub Action computes the positions for the next day and
commits them to [`signals/`](signals); the commit time proves they existed before the auction.
Once the ID-AEP is published they are settled with the same PnL function and costs as the
backtest ([`live/ledger.csv`](live/ledger.csv)). A signal finished after 11:50 is not counted.
Until 30 November 2026 every live signal refit the model, and until 7 December it ran at 10:47;
since then live uses one model per month and an information cut-off at 11:00, as the backtest
does.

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
  delivery depends on timing and order book depth. The report shows how much slippage the
  strategy can take before the profit is gone.
- **A few price spikes decide the result.** Most quarter hours earn little; the PnL comes from
  a handful of days.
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
python -m dps run --robustness    # backtest, sensitivity, report, README
python -m dps verify              # rerun the backtest and compare every number
```

The backtest reads a fixed revision of the weather dataset and pinned package versions, so it
gives the same numbers every time; a GitHub Action checks that weekly. All assumptions are in
[`dps/config.py`](dps/config.py).

Code: MIT. Data: ENTSO-E, netztransparenz.de, Open-Meteo/DWD/ECMWF, Energy-Charts; their terms
of use apply. Not investment advice.
