# Backtest report (hypothetical)

2026-01-01 to 2026-10-09, 282 delivery days. Walk-forward: the model is refit at the start of every month on what was known then and trades that month. 10 MW per traded quarter hour, costs 0.25 €/MWh per leg plus 1.0 €/MWh slippage against the ID-AEP. If the ID-AEP is missing, 10 €/MWh are booked as a loss.

![PnL](pnl.png)

| Strategy | Net PnL € | € per MWh | t-stat | Sharpe | Max drawdown € | Net PnL €, spread capped ±200 |
|---|---:|---:|---:|---:|---:|---:|
| **Model** | +133,198 | +3.75 | 1.77 | 2.00 | -58,738 | +139,540 |
| Always long | +190,570 | +2.82 | 1.38 | 1.90 | -129,624 | +2,295 |
| Always short | -393,580 | -5.82 | -2.86 | -3.92 | -398,874 | -205,305 |
| Sign per quarter hour (28 d) | +119,027 | +1.76 | 1.42 | 1.72 | -57,401 | +66,877 |
| Last known sign | +54,162 | +0.80 | 0.63 | 0.71 | -47,757 | -19,664 |

Model minus baseline, daily PnL (Newey-West): always long t -0.39, always short t 3.19, sign per quarter hour (28 d) t 0.17, last known sign t 0.75. Criterion fixed in advance, beat every baseline with t > 2: **not met**.

The best day (2026-09-01) alone brings +24,765 €; without the 10 best days -3,170 € remain.

## Costs

Net PnL in € by slippage against the ID-AEP (€/MWh). Break-even: the slippage at which the profit is gone.

| Strategy | 0.0 | 1.0 | 2.0 | 5.0 | Break-even €/MWh |
|---|---:|---:|---:|---:|---:|
| Model | +168,688 | +133,198 | +97,708 | -8,762 | 4.8 |
| Always long | +258,240 | +190,570 | +122,900 | -80,110 | 3.8 |
| Always short | -325,910 | -393,580 | -461,250 | -664,260 | – |
| Sign per quarter hour (28 d) | +186,697 | +119,027 | +51,357 | -151,653 | 2.8 |
| Last known sign | +121,815 | +54,162 | -13,490 | -216,448 | 1.8 |

## Price spikes

Net PnL in € if the spread were capped at ±X €/MWh (t in brackets). What disappears under the cap came from a few spikes.

| Strategy | uncapped | ±500 | ±200 | ±100 |
|---|---:|---:|---:|---:|
| Model | +133,198 | +151,440 (3.0) | +139,540 (3.2) | +109,474 (3.1) |
| Always long | +190,570 | +88,400 (0.8) | +2,295 (0.0) | -80,911 (-1.1) |
| Always short | -393,580 | -291,410 (-2.8) | -205,305 (-2.3) | -122,099 (-1.6) |
| Sign per quarter hour (28 d) | +119,027 | +73,338 (1.5) | +66,877 (1.6) | +46,459 (1.2) |
| Last known sign | +54,162 | -547 (-0.0) | -19,664 (-0.5) | -29,902 (-0.9) |

## Months

| Month | Net € | MWh | Threshold €/MWh |
|---|---:|---:|---:|
| 2026-01 | -5,826 | 170 | 30 |
| 2026-02 | -502 | 85 | 30 |
| 2026-03 | +13,837 | 1,982 | 15 |
| 2026-04 | -6,847 | 2,855 | 10 |
| 2026-05 | +17,300 | 3,965 | 10 |
| 2026-06 | +31,015 | 6,375 | 2 |
| 2026-07 | +32,735 | 6,640 | 2 |
| 2026-08 | +6,295 | 5,290 | 5 |
| 2026-09 | +65,208 | 6,198 | 2 |
| 2026-10 | -20,018 | 1,930 | 2 |

Long side +133,356 € on 22,568 MWh, short side -158 € on 12,922 MWh.

## Sensitivity

The same walk-forward with one thing changed. Other seeds show how much the result moves from estimation noise alone.

| | Net € | €/MWh | t | Net €, spread capped ±200 | Long € | Short € |
|---|---:|---:|---:|---:|---:|---:|
| **The model as backtested** | +133,198 | +3.75 | 1.77 | +139,540 | +133,356 | -158 |
| Other random seeds (5–9) | +101,451 | +2.43 | 1.16 | +123,623 | +116,882 | -15,430 |
| Other random seeds (10–14) | +112,055 | +3.14 | 1.29 | +118,402 | +129,604 | -17,548 |
| Fixed threshold 2 €/MWh instead of the monthly choice | +21,416 | +0.36 | 0.19 | +74,323 | +130,026 | -108,609 |
| Without weather features | -62,349 | -3.18 | -1.05 | +31,805 | -7,367 | -54,982 |
| Without spread history | +129,843 | +3.39 | 1.65 | +126,926 | +156,854 | -27,012 |

## What moves the spread (ex post)

Regression of the spread on the TSO day-ahead forecast errors (actual minus forecast). Not used by the model; it shows what the model is trying to anticipate.

| Error (actual − TSO DA), per GW | €/MWh spread | t | capped ±200 | t | 00-06 | 06-10 | 10-16 | 16-20 | 20-24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Constant | +4.77 | 3.3 | +1.95 | 2.3 | +4.70 | +4.78 | +10.17 | +2.14 | +9.35 |
| Solar | -7.91 | -6.1 | -7.64 | -12.9 | – | -11.43 | -7.74 | -7.61 | – |
| Wind onshore | -3.75 | -1.7 | -4.88 | -6.0 | -6.29 | -6.84 | +4.76 | -7.00 | -11.14 |
| Wind offshore | -5.84 | -2.1 | -4.61 | -3.8 | -9.29 | -8.53 | -3.33 | -10.60 | -8.29 |
| Load | +0.85 | 1.4 | -0.03 | -0.1 | -0.50 | -0.94 | +1.68 | +2.48 | -0.17 |

n = 35,904 quarter hours, R² = 0.02, capped 0.12. t with Newey-West standard errors (lags: one day). "Capped": spread limited to ±200 €/MWh so that a few price spikes don't dominate the estimate. Columns on the right: separate regressions per time of day (uncapped); "–": the error varies too little there (standard deviation below 250 MW) for a meaningful slope.

## Weather data timestamps

The lookahead test checks that the code respects every `available_at`. This checks the stamps themselves: archive values against complete model runs.

| Weather model | Valid times | Archive value | Values checked | matched to exactly one run | Lead of that run (min / median / max) | fresher than stated |
|---|---|---|---:|---:|---:|---:|
| icon_eu | 2026-04-05 to 2026-11-30 | day 1 (stated ≥ 24 h) | 92,160 | 79,453 | 24 / 27 / 33 h | 0 |
| icon_eu | 2026-04-05 to 2026-11-30 | day 2 (stated ≥ 48 h) | 92,160 | 66,716 | 45 / 50 / 53 h | 145 |
| ecmwf_ifs | 2025-10-01 to 2026-11-30 | day 1 (stated ≥ 24 h) | 163,584 | 131,474 | 18 / 27 / 71 h | 6 |
| ecmwf_ifs | 2025-10-01 to 2026-11-30 | day 2 (stated ≥ 48 h) | 163,584 | 128,005 | 29 / 51 / 71 h | 7 |

An archive value counts as matched if, in every variable both kinds of data have, it equals exactly one complete run. "Fresher than stated" counts values from a run with a shorter lead than stated. Most complete runs in the overlap are backfilled ones; the runs recorded live also provide the measured publication time.
Measured: icon_eu 2.8 to 5.8 h after run start (551 runs; the archive assumes 4.5 h); ecmwf_ifs 6.0 to 8.2 h after run start (290 runs; the archive assumes 8.5 h).


<sub>Code 441c840+dirty, weather data akderekaan/de-power-forecast-data @ 26ab8421347f.</sub>
