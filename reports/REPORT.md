# Backtest report

Every number in detail. The short version is in the [README](../README.md).

Test period 2026-01-01 to 2026-12-04 (338 days, walk-forward, every month out of sample). Position 10 MW per traded quarter hour, entry at the day-ahead price, exit valued at the ID-AEP (benchmark, not a tradable price). Costs: 0.25 €/MWh per side, 1.0 €/MWh slippage on exit, 10 €/MWh penalty if the ID-AEP is missing.

**Verdict on the criterion fixed in advance** (the model only counts if it beats every baseline in daily PnL with t > 2): **not met**. Beaten: Always short (t 3.33). Not beaten: Always long (t -0.25), Sign per quarter hour (28 d) (t 0.64), Last known sign (t 0.99).

- **Execution break-even:** The model earns +4.04 €/MWh net at 1.0 €/MWh slippage. If the exit costs more than 5.0 €/MWh against the ID-AEP, the profit is gone. Whether real execution manages that, this backtest can't show: the ID-AEP is an index, not a price you can trade at.
- **Long vs. short:** long +152,066 € on 25,560 MWh, short +3,950 € on 13,095 MWh.
- **Spikes:** without the 10 best days +5,512 € remain of +156,016 €.

![PnL](pnl.png)

| Strategy | Net € | €/MWh | MWh | Hit rate | Sharpe (ann.) | t (HAC) | Max drawdown € | Worst day € | ID-AEP missing |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Model** | +156,016 | +4.04 | 38,655 | 51 % | 2.05 | 1.99 | -69,591 | -30,488 | 0 |
| Always long | +196,159 | +2.42 | 81,120 | 45 % | 1.61 | 1.30 | -129,624 | -48,138 | 0 |
| Always short | -439,519 | -5.42 | 81,120 | 50 % | -3.60 | -2.92 | -490,198 | -30,949 | 0 |
| Sign per quarter hour (28 d) | +101,044 | +1.25 | 81,120 | 48 % | 1.26 | 1.12 | -57,401 | -44,370 | 0 |
| Last known sign | +39,512 | +0.49 | 81,102 | 49 % | 0.44 | 0.43 | -66,427 | -27,745 | 0 |

**Model minus baseline**, daily PnL (t > 2: a lead beyond noise):

| vs. | Avg €/day | t (HAC) | Avg €/day, spread capped ±200 | t |
|---|---:|---:|---:|---:|
| Always long | -118.8 | -0.25 | +427.4 | 1.23 |
| Always short | +1,761.9 | 3.33 | +1,208.5 | 3.65 |
| Sign per quarter hour (28 d) | +162.6 | 0.64 | +343.9 | 1.88 |
| Last known sign | +344.7 | 0.99 | +551.6 | 2.68 |

**Spike dependence**: net PnL in € if the spread were capped at ±X €/MWh (t in brackets). What disappears under the cap came from a few price spikes.

| Strategy | uncapped | of which 10 largest quarter hours | without the 10 best days | ±500 | ±200 | ±100 |
|---|---:|---:|---:|---:|---:|---:|
| Model | +156,016 | -10,282 | +5,512 | +172,732 (3.2) | +154,778 (3.3) | +116,902 (3.0) |
| Always long | +196,159 | +33,512 | -26,913 | +93,989 (0.8) | +10,323 (0.1) | -76,180 (-0.8) |
| Always short | -439,519 | -33,587 | -600,146 | -337,349 (-2.8) | -253,683 (-2.4) | -167,180 (-1.9) |
| Sign per quarter hour (28 d) | +101,044 | +33,512 | -48,809 | +55,354 (0.9) | +38,529 (0.8) | +9,653 (0.2) |
| Last known sign | +39,512 | +44,228 | -147,313 | -15,197 (-0.3) | -31,676 (-0.7) | -35,796 (-0.9) |

**Cost sensitivity**: net PnL in € at a slippage (€/MWh against the ID-AEP) of

| Strategy | 0.0 | 1.0 | 2.0 | 5.0 | Break-even €/MWh |
|---|---:|---:|---:|---:|---:|
| Model | +194,670 | +156,016 | +117,361 | +1,395 | 5.0 |
| Always long | +277,279 | +196,159 | +115,039 | -128,321 | 3.4 |
| Always short | -358,399 | -439,519 | -520,639 | -763,999 | – (loses even without slippage) |
| Sign per quarter hour (28 d) | +182,164 | +101,044 | +19,924 | -223,436 | 2.2 |
| Last known sign | +120,615 | +39,512 | -41,590 | -284,898 | 1.5 |

**Long and short side** (net €, MWh in brackets)

| Strategy | long | short |
|---|---:|---:|
| Model | +152,066 (25,560) | +3,950 (13,095) |
| Always long | +196,159 (81,120) | +0 (0) |
| Always short | +0 (0) | -439,519 (81,120) |
| Sign per quarter hour (28 d) | +195,157 (50,082) | -94,114 (31,038) |
| Last known sign | +182,051 (38,420) | -142,539 (42,682) |

**Model per month**

| Month | Net € | MWh | Threshold €/MWh | Training days |
|---|---:|---:|---:|---:|
| 2026-01 | -4,475 | 132 | 30 | 90 |
| 2026-02 | -991 | 95 | 30 | 121 |
| 2026-03 | +10,196 | 1,082 | 20 | 149 |
| 2026-04 | -8,548 | 2,938 | 10 | 180 |
| 2026-05 | +15,240 | 3,980 | 10 | 210 |
| 2026-06 | +35,817 | 5,252 | 5 | 241 |
| 2026-07 | +30,832 | 6,665 | 2 | 271 |
| 2026-08 | +7,707 | 5,152 | 5 | 302 |
| 2026-09 | +66,965 | 6,202 | 2 | 333 |
| 2026-10 | -12,607 | 6,730 | 2 | 363 |
| 2026-11 | -2,108 | 350 | 30 | 394 |
| 2026-12 | +17,987 | 75 | 20 | 424 |

### Robustness: every variant tested

Same walk-forward, same costs. Before the first backtest on real data only the first version was fixed (first row). After that the main model was changed three times: load forecast removed (its timestamp can't be verified), mean of five seeds (a single fit depended heavily on the seed), trading threshold never below the round-trip cost. In the test the first version comes to +193,196 €, the main model to +156,016 €. Single models of the main model land between +35,233 and +145,396 € depending on the seed; with that much scatter it can't be measured whether the changes raised or lowered the PnL. All other variants came later, and all of them are here, including the bad ones. Calling the best row the strategy would be fitting to the test period: the table shows how uncertain the headline number is.

| Variant | Net € | €/MWh | t | Spread capped ±200: net € (t) | t vs. sign per quarter hour | Long € | Short € |
|---|---:|---:|---:|---:|---:|---:|---:|
| _Main model_ | | | | | | | |
| **first version, fixed before the first backtest (with load forecast, a single model, seed 0, threshold 0 allowed)** | +193,196 | +6.02 | 2.62 | +166,998 (3.4) | 0.96 | +170,311 | +22,885 |
| **main model: no load forecast, mean of five seeds, threshold at least 2 €/MWh** | +156,016 | +4.04 | 1.99 | +154,778 (3.3) | 0.64 | +152,066 | +3,950 |
| _Data_ | | | | | | | |
| with load forecast | +170,670 | +4.42 | 2.22 | +175,100 (3.9) | 0.83 | +138,365 | +32,305 |
| weather only as fresh as in the archive (complete runs cut back to its leads of 24–29 h and 48–53 h) | +135,880 | +2.90 | 1.73 | +118,983 (2.4) | 0.37 | +167,166 | -31,286 |
| without MW features (no installed capacity) | +209,419 | +5.23 | 2.62 | +148,893 (3.0) | 1.37 | +179,017 | +30,402 |
| _Decision rule_ | | | | | | | |
| threshold 0 allowed (rule until 9 Oct 2026) | +154,633 | +3.93 | 1.96 | +153,512 (3.3) | 0.62 | +153,084 | +1,549 |
| fixed threshold 2 €/MWh, nothing selected | +34,947 | +0.49 | 0.28 | +86,881 (1.1) | -0.54 | +142,359 | -107,412 |
| threshold chosen on 56 instead of 28 days | +85,496 | +1.98 | 0.92 | +109,369 (2.0) | -0.16 | +121,943 | -36,447 |
| threshold chosen on all out-of-sample days so far | +103,606 | +8.05 | 1.68 | +79,797 (2.4) | 0.03 | +83,872 | +19,734 |
| separate thresholds for long and short, "never" allowed | +147,501 | +3.67 | 1.69 | +118,115 (2.5) | 0.62 | +142,449 | +5,052 |
| size by signal strength (10–20 MW) | +273,336 | +3.61 | 1.65 | +292,615 (3.3) | 1.23 | +265,324 | +8,013 |
| _Model_ | | | | | | | |
| median instead of squared loss | +28,269 | +0.66 | 0.40 | +112,610 (2.2) | -0.64 | +91,362 | -63,093 |
| more regularized (150 trees, ≥ 500 quarter hours per leaf) | +148,662 | +4.00 | 2.04 | +150,523 (3.3) | 0.50 | +182,390 | -33,728 |
| training target hard-capped at ±100 €/MWh | +112,640 | +2.59 | 1.28 | +141,932 (2.9) | 0.13 | +116,530 | -3,890 |
| mean of 5 models on daily bootstraps | +96,842 | +2.26 | 1.08 | +121,135 (2.6) | -0.05 | +134,306 | -37,464 |
| two-stage: predict the TSO forecast errors, then convert to € | +28,924 | +1.36 | 0.40 | +32,795 (0.7) | -0.89 | +43,402 | -14,478 |
| _Feature group dropped_ | | | | | | | |
| without weather | -45,139 | -1.94 | -0.70 | +40,076 (1.3) | -1.53 | -14,045 | -31,094 |
| without spread history | +152,747 | +3.38 | 1.81 | +144,085 (3.0) | 0.60 | +182,344 | -29,598 |
| without the previous day's day-ahead prices | +117,432 | +2.62 | 1.56 | +86,561 (1.9) | 0.20 | +160,222 | -42,790 |
| _Start month_ | | | | | | | |
| test from December 2025 (59 instead of 60 training days required) (2025-12-01 to 2026-12-04) | +134,315 | +3.17 | 1.67 | +137,336 (2.8) | 0.63 | +143,232 | -8,917 |
| _Seed_ | | | | | | | |
| a single model instead of the mean, seed 0 | +138,051 | +3.52 | 1.62 | +130,700 (2.7) | 0.40 | +164,303 | -26,252 |
| a single model instead of the mean, seed 1 | +95,537 | +2.36 | 1.14 | +119,996 (2.5) | -0.06 | +118,391 | -22,854 |
| a single model instead of the mean, seed 2 | +145,396 | +3.24 | 1.90 | +135,307 (2.9) | 0.52 | +167,592 | -22,196 |
| a single model instead of the mean, seed 3 | +137,918 | +3.53 | 1.78 | +146,475 (3.0) | 0.40 | +128,513 | +9,404 |
| a single model instead of the mean, seed 4 | +35,233 | +0.99 | 0.45 | +114,362 (2.8) | -0.68 | +69,000 | -33,767 |
| mean over seeds 5–9 | +152,649 | +3.39 | 1.70 | +163,909 (3.3) | 0.60 | +141,087 | +11,562 |
| mean over seeds 10–14 | +158,041 | +3.64 | 1.74 | +147,184 (3.2) | 0.69 | +164,582 | -6,541 |

Range across the variants (without dropped feature groups and without the larger position): +28,269 to +209,419 €.
A single model lands between +35,233 and +145,396 € depending on the seed (t 0.45 to 1.90). That is the estimation noise before any design decision comes in; that is why the main model averages five seeds.
Mean over five seeds: 0–4 (main model): +156,016 € (t 1.99), 5–9: +152,649 € (t 1.70), 10–14: +158,041 € (t 1.74).

### What a forecast error costs (ex post)

| Error (actual − TSO DA), per GW | €/MWh spread | t | capped ±200 | t | 00-06 | 06-10 | 10-16 | 16-20 | 20-24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Constant | +4.67 | 3.3 | +2.55 | 2.9 | +4.72 | +4.97 | +8.32 | +1.21 | +10.01 |
| Solar | -8.44 | -6.7 | -8.19 | -14.1 | – | -11.72 | -8.15 | -7.53 | – |
| Wind onshore | -4.22 | -2.1 | -5.21 | -6.6 | -6.07 | -6.96 | +3.40 | -7.39 | -11.07 |
| Wind offshore | -6.99 | -3.1 | -6.00 | -5.6 | -9.43 | -9.53 | -4.29 | -10.17 | -9.04 |
| Load | +0.85 | 1.5 | +0.24 | 0.8 | -0.40 | -0.69 | +1.43 | +2.60 | -0.42 |

n = 41,380 quarter hours, R² = 0.03, capped 0.12. t with Newey-West standard errors (lags: one day). "Capped": spread limited to ±200 €/MWh so that a few price spikes don't dominate the estimate. Columns on the right: separate regressions per time of day (uncapped); "–": the error varies too little there (standard deviation below 250 MW) for a meaningful slope.

### Are the weather data timestamps right?

The lookahead test checks that the code respects every `available_at`. Whether the stamps themselves are right can be checked where the dataset has both kinds of forecast: archive values ("day 1" = at least 24 h old, "day 2" = 48 h) and complete runs (backfilled or recorded live).

| Weather model | Valid times | Archive value | Values checked | matched to exactly one run | Lead of that run (min / median / max) | fresher than stated |
|---|---|---|---:|---:|---:|---:|
| icon_eu | 2026-04-05 to 2026-11-30 | day 1 (stated ≥ 24 h) | 92,160 | 79,453 | 24 / 27 / 33 h | 0 |
| icon_eu | 2026-04-05 to 2026-11-30 | day 2 (stated ≥ 48 h) | 92,160 | 66,716 | 45 / 50 / 53 h | 145 |
| ecmwf_ifs | 2025-10-01 to 2026-11-30 | day 1 (stated ≥ 24 h) | 163,584 | 131,474 | 18 / 27 / 71 h | 6 |
| ecmwf_ifs | 2025-10-01 to 2026-11-30 | day 2 (stated ≥ 48 h) | 163,584 | 128,005 | 29 / 51 / 71 h | 7 |

An archive value counts as matched if, in every variable both kinds of data have, it equals exactly one complete run. "Fresher than stated" counts values from a run with a shorter lead than stated. Most complete runs in the overlap are backfilled ones; the runs recorded live also provide the measured publication time.
Measured: icon_eu 2.8 to 5.8 h after run start (522 runs; the archive assumes 4.5 h); ecmwf_ifs 6.0 to 8.2 h after run start (270 runs; the archive assumes 8.5 h).


<sub>Computed 2026-12-06 06:06 UTC, code ae8da75, weather data akderekaan/de-power-forecast-data @ fde96e730ee0.</sub>
