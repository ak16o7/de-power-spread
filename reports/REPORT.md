# Backtest report

Every number in detail. The short version is in the [README](../README.md).

Test period 2026-01-01 to 2026-10-09 (282 days, walk-forward, every month out of sample), up to the day before the first live signal, weather data fixed at dataset revision `26ab842`. Position 10 MW per traded quarter hour, entry at the day-ahead price, exit valued at the ID-AEP (benchmark, not a tradable price). Costs: 0.25 €/MWh per side, 1.0 €/MWh slippage on exit, 10 €/MWh penalty if the ID-AEP is missing.

**Verdict on the criterion fixed in advance** (the model only counts if it beats every baseline in daily PnL with t > 2): **not met**. Beaten: Always short (t 3.19). Not beaten: Always long (t -0.39), Sign per quarter hour (28 d) (t 0.17), Last known sign (t 0.75).

- **Execution break-even:** The model earns +3.75 €/MWh net at 1.0 €/MWh slippage. If the exit costs more than 4.8 €/MWh against the ID-AEP, the profit is gone. Whether real execution manages that, this backtest can't show: the ID-AEP is an index, not a price you can trade at.
- **Long vs. short:** long +133,356 € on 22,568 MWh, short -158 € on 12,922 MWh.
- **Spikes:** without the 10 best days, -3,170 € remain of +133,198 €.

![PnL](pnl.png)

| Strategy | Net € | €/MWh | MWh | Hit rate | Sharpe (ann.) | t (HAC) | Max drawdown € | Worst day € | ID-AEP missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Model** | +133,198 | +3.75 | 35,490 | 50 % | 2.00 | 1.77 | -58,738 | -31,955 | 0 |
| Always long | +190,570 | +2.82 | 67,670 | 44 % | 1.90 | 1.38 | -129,624 | -48,138 | 0 |
| Always short | -393,580 | -5.82 | 67,670 | 50 % | -3.92 | -2.86 | -398,874 | -30,949 | 0 |
| Sign per quarter hour (28 d) | +119,027 | +1.76 | 67,670 | 49 % | 1.72 | 1.42 | -57,401 | -44,370 | 0 |
| Last known sign | +54,162 | +0.80 | 67,652 | 49 % | 0.71 | 0.63 | -47,757 | -27,745 | 0 |

**Model minus baseline**, daily PnL (t > 2: a lead beyond noise):

| vs. | Avg €/day | t (HAC) | Avg €/day, spread capped ±200 | t |
|---|---:|---:|---:|---:|
| Always long | -203.4 | -0.39 | +486.7 | 1.29 |
| Always short | +1,868.0 | 3.19 | +1,222.9 | 3.70 |
| Sign per quarter hour (28 d) | +50.3 | 0.17 | +257.7 | 1.29 |
| Last known sign | +280.3 | 0.75 | +564.6 | 2.87 |

**Spike dependence**: net PnL in € if the spread were capped at ±X €/MWh (t in brackets). What disappears under the cap came from a few price spikes.

| Strategy | uncapped | of which 10 largest quarter hours | without the 10 best days | ±500 | ±200 | ±100 |
|---|---:|---:|---:|---:|---:|---:|
| Model | +133,198 | -10,282 | -3,170 | +151,440 (3.0) | +139,540 (3.2) | +109,474 (3.1) |
| Always long | +190,570 | +33,512 | -32,502 | +88,400 (0.8) | +2,295 (0.0) | -80,911 (-1.1) |
| Always short | -393,580 | -33,587 | -522,527 | -291,410 (-2.8) | -205,305 (-2.3) | -122,099 (-1.6) |
| Sign per quarter hour (28 d) | +119,027 | +33,512 | -25,550 | +73,338 (1.5) | +66,877 (1.6) | +46,459 (1.2) |
| Last known sign | +54,162 | +44,228 | -126,789 | -547 (-0.0) | -19,664 (-0.5) | -29,902 (-0.9) |

**Cost sensitivity**: net PnL in € at a slippage (€/MWh against the ID-AEP) of

| Strategy | 0.0 | 1.0 | 2.0 | 5.0 | Break-even €/MWh |
|---|---:|---:|---:|---:|---:|
| Model | +168,688 | +133,198 | +97,708 | -8,762 | 4.8 |
| Always long | +258,240 | +190,570 | +122,900 | -80,110 | 3.8 |
| Always short | -325,910 | -393,580 | -461,250 | -664,260 | – (loses even without slippage) |
| Sign per quarter hour (28 d) | +186,697 | +119,027 | +51,357 | -151,653 | 2.8 |
| Last known sign | +121,815 | +54,162 | -13,490 | -216,448 | 1.8 |

**Long and short side** (net €, MWh in brackets)

| Strategy | long | short |
|---|---:|---:|
| Model | +133,356 (22,568) | -158 (12,922) |
| Always long | +190,570 (67,670) | +0 (0) |
| Always short | +0 (0) | -393,580 (67,670) |
| Sign per quarter hour (28 d) | +194,755 (41,032) | -75,727 (26,638) |
| Last known sign | +176,547 (31,660) | -122,384 (35,992) |

**Model per month**

| Month | Net € | MWh | Threshold €/MWh | Training days |
|---|---:|---:|---:|---:|
| 2026-01 | -5,826 | 170 | 30 | 90 |
| 2026-02 | -502 | 85 | 30 | 121 |
| 2026-03 | +13,837 | 1,982 | 15 | 149 |
| 2026-04 | -6,847 | 2,855 | 10 | 180 |
| 2026-05 | +17,300 | 3,965 | 10 | 210 |
| 2026-06 | +31,015 | 6,375 | 2 | 241 |
| 2026-07 | +32,735 | 6,640 | 2 | 271 |
| 2026-08 | +6,295 | 5,290 | 5 | 302 |
| 2026-09 | +65,208 | 6,198 | 2 | 333 |
| 2026-10 | -20,018 | 1,930 | 2 | 363 |

### Robustness: every variant tested

Same walk-forward, same costs. Every variant is here, including the bad ones. Calling the best row the strategy would be fitting to the test period: the table shows how uncertain the headline number is.

| Variant | Net € | €/MWh | t | Spread capped ±200: net € (t) | t vs. sign per quarter hour | Long € | Short € |
|---|---:|---:|---:|---:|---:|---:|---:|
| _Main model_ | | | | | | | |
| **main model: no load forecast, average of five models (random seeds 0–4, fixed in advance), threshold at least 2 €/MWh** | +133,198 | +3.75 | 1.77 | +139,540 (3.2) | 0.17 | +133,356 | -158 |
| _Data_ | | | | | | | |
| with load forecast | +112,544 | +3.40 | 1.54 | +121,519 (3.1) | -0.08 | +124,726 | -12,182 |
| weather only as fresh as in the archive (complete runs cut back to its leads of 24–29 h and 48–53 h) | +101,530 | +2.54 | 1.53 | +99,154 (2.8) | -0.20 | +144,821 | -43,291 |
| without MW features (no installed capacity) | +178,232 | +5.21 | 2.42 | +125,268 (3.0) | 0.82 | +159,329 | +18,902 |
| _Decision rule_ | | | | | | | |
| threshold 0 allowed (rule until 9 Oct 2026) | +131,339 | +3.68 | 1.74 | +137,681 (3.2) | 0.15 | +130,426 | +913 |
| fixed threshold 2 €/MWh, nothing selected | +21,416 | +0.36 | 0.19 | +74,323 (1.1) | -0.87 | +130,026 | -108,609 |
| threshold chosen on 56 instead of 28 days | +96,927 | +2.90 | 1.17 | +113,970 (2.6) | -0.26 | +112,821 | -15,895 |
| threshold chosen on all out-of-sample days so far | +92,404 | +7.84 | 1.71 | +80,098 (3.0) | -0.32 | +88,388 | +4,015 |
| separate thresholds for long and short, "never" allowed | +115,772 | +3.10 | 1.46 | +117,113 (2.9) | -0.05 | +132,060 | -16,289 |
| size by signal strength (10–20 MW) | +246,403 | +3.59 | 1.58 | +273,808 (3.3) | 0.94 | +234,694 | +11,709 |
| _Model_ | | | | | | | |
| median instead of squared loss | -12,382 | -0.44 | -0.25 | +69,915 (2.0) | -1.29 | +43,643 | -56,025 |
| more regularized (150 trees, ≥ 500 quarter hours per leaf) | +115,331 | +3.36 | 1.80 | +127,080 (3.5) | -0.04 | +156,592 | -41,261 |
| training target hard-capped at ±100 €/MWh | +83,052 | +2.34 | 0.96 | +117,524 (2.9) | -0.45 | +90,630 | -7,578 |
| mean of 5 models on daily bootstraps | +105,069 | +3.28 | 1.28 | +122,739 (3.7) | -0.19 | +100,710 | +4,359 |
| two-stage: predict the TSO forecast errors, then convert to € | +9,692 | +0.55 | 0.15 | +12,316 (0.4) | -1.51 | +16,177 | -6,485 |
| _Feature group dropped_ | | | | | | | |
| without weather | -62,349 | -3.18 | -1.05 | +31,805 (1.3) | -2.04 | -7,367 | -54,982 |
| without spread history | +129,843 | +3.39 | 1.65 | +126,926 (3.3) | 0.14 | +156,854 | -27,012 |
| without the previous day's day-ahead prices | +174,118 | +4.68 | 2.42 | +110,029 (2.8) | 0.66 | +187,943 | -13,825 |
| _Start month_ | | | | | | | |
| test from December 2025 (59 instead of 60 training days required) (2025-12-01 to 2026-10-09) | +111,498 | +2.84 | 1.44 | +122,098 (2.7) | 0.16 | +124,522 | -13,024 |
| _Random seed_ | | | | | | | |
| one model instead of the average of five, random seed 0 | +150,733 | +4.43 | 1.93 | +118,730 (2.8) | 0.39 | +166,416 | -15,683 |
| one model instead of the average of five, random seed 1 | +92,218 | +2.64 | 1.24 | +111,590 (2.8) | -0.34 | +113,931 | -21,713 |
| one model instead of the average of five, random seed 2 | +126,909 | +3.16 | 1.75 | +133,519 (3.2) | 0.10 | +139,144 | -12,234 |
| one model instead of the average of five, random seed 3 | +144,127 | +3.84 | 1.92 | +141,049 (3.2) | 0.29 | +155,811 | -11,683 |
| one model instead of the average of five, random seed 4 | -7,548 | -0.30 | -0.11 | +73,407 (2.3) | -1.41 | +24,324 | -31,872 |
| same model, retrained with random seeds 5–9 | +101,451 | +2.43 | 1.16 | +123,623 (2.9) | -0.22 | +116,882 | -15,430 |
| same model, retrained with random seeds 10–14 | +112,055 | +3.14 | 1.29 | +118,402 (2.9) | -0.09 | +129,604 | -17,548 |

Range across the variants (without dropped feature groups and without the larger position): -12,382 to +178,232 €.
One model alone lands between -7,548 and +150,733 € depending on its random seed (t -0.11 to 1.93). That is the estimation noise before any design decision comes in; that is why the main model averages five.
Average of five models by random seeds: 0–4 (main model, fixed in advance): +133,198 € (t 1.77), 5–9: +101,451 € (t 1.16), 10–14: +112,055 € (t 1.29).

### What a forecast error costs (ex post)

| Error (actual − TSO DA), per GW | €/MWh spread | t | capped ±200 | t | 00-06 | 06-10 | 10-16 | 16-20 | 20-24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Constant | +6.46 | 3.2 | +2.87 | 3.3 | +4.78 | +4.80 | +12.06 | +6.66 | +10.03 |
| Solar | -9.00 | -6.7 | -8.29 | -14.1 | – | -11.76 | -8.89 | -7.88 | – |
| Wind onshore | -4.94 | -2.4 | -5.36 | -6.8 | -6.10 | -7.13 | +2.14 | -9.68 | -11.16 |
| Wind offshore | -4.27 | -1.2 | -5.88 | -5.4 | -9.44 | -9.67 | +0.86 | -2.13 | -9.51 |
| Load | +1.27 | 2.0 | +0.35 | 1.2 | -0.40 | -0.81 | +1.80 | +4.14 | +0.20 |

n = 41,764 quarter hours, R² = 0.01, capped 0.12. t with Newey-West standard errors (lags: one day). "Capped": spread limited to ±200 €/MWh so that a few price spikes don't dominate the estimate. Columns on the right: separate regressions per time of day (uncapped); "–": the error varies too little there (standard deviation below 250 MW) for a meaningful slope.

### Are the weather data timestamps right?

The lookahead test checks that the code respects every `available_at`. Whether the stamps themselves are right can be checked where the dataset has both kinds of forecast: archive values ("day 1" = at least 24 h old, "day 2" = 48 h) and complete runs (backfilled or recorded live).

| Weather model | Valid times | Archive value | Values checked | matched to exactly one run | Lead of that run (min / median / max) | fresher than stated |
|---|---|---|---:|---:|---:|---:|
| icon_eu | 2026-04-05 to 2026-11-30 | day 1 (stated ≥ 24 h) | 92,160 | 79,453 | 24 / 27 / 33 h | 0 |
| icon_eu | 2026-04-05 to 2026-11-30 | day 2 (stated ≥ 48 h) | 92,160 | 66,716 | 45 / 50 / 53 h | 145 |
| ecmwf_ifs | 2025-10-01 to 2026-11-30 | day 1 (stated ≥ 24 h) | 163,584 | 131,474 | 18 / 27 / 71 h | 6 |
| ecmwf_ifs | 2025-10-01 to 2026-11-30 | day 2 (stated ≥ 48 h) | 163,584 | 128,005 | 29 / 51 / 71 h | 7 |

An archive value counts as matched if, in every variable both kinds of data have, it equals exactly one complete run. "Fresher than stated" counts values from a run with a shorter lead than stated. The comparison is almost only against backfilled runs, because the archive ends shortly after the live recording begins. The runs recorded live provide the measured publication time instead.
Measured: icon_eu 2.8 to 5.8 h after run start (555 runs; the archive assumes 4.5 h); ecmwf_ifs 6.0 to 8.2 h after run start (292 runs; the archive assumes 8.5 h).


<sub>Computed 2026-12-11 17:40 UTC, code 3db203f+dirty, weather data akderekaan/de-power-forecast-data @ 26ab8421347f.</sub>
