# Year-End Review 2026

At year end the model is tested against its own weak spots. The starting points are things that
stood out in the backtest and in live operation, and the points listed under "Limitations" in the
README. Each point leads to a hypothesis and from there to a concrete test. Every test was run
once, and all results are here, including the bad ones. Nothing about the model changes because
of this.

## Starting points

1. **The shorts lose.** In the backtest to 29 Nov the long side earns about +170k, the short side
   loses about 20k. Live, the shorts were in the red on the first two days of December. The
   threshold is chosen for both sides together on the overall result, so a weak short side can
   hide behind good longs.
   Tests: long only, drop the shorts, separate thresholds, short only if a quantile forecast
   (80 %) is below 0 as well.
2. **The forecast is not calibrated.** On average only about a quarter of the forecast deviation
   materializes. Trading still happens on the raw forecast, always with 10 MW.
   Tests: calibration per direction (intercept and slope, only on forecasts and outcomes known
   at the monthly fit), size by signal strength.
3. **All training days count the same.** Training goes back to October 2025, so a day from last
   winter weighs as much as one from last week. If the market shifts, the model only learns it
   slowly.
   Tests: weight recent days more (half-life 30, 60, 90, 180 days), train only on the last 60, 90
   or 180 days, a daily correction by the mean error of the last 7 or 14 known days.
4. **The training target is clipped.** The spread is capped at the 1st and 99th percentile for
   training. But a large part of the PnL sits exactly in those tails.
   Test: target without winsorizing.
5. **Few fundamentals.** Apart from weather, prices and calendar the model knows nothing about
   scarcity in the system: no load, no outages, no import capacity. The obvious candidate is
   load.
   Test: with the DA load forecast, with the known caveat about its timestamp. Outages and
   cross-border capacity: see "Not tested".

## Method

Same walk-forward, same features, costs and threshold rule as in the backtest. Test period
1 Jan – 29 Nov 2026 (333 days), weather data at the revision of the published backtest
(`f0120d10`), prices and ID-AEP reloaded on 6 Dec 2026. With that the main model comes to
+149,279 € instead of +144,647 € in the backtest of 1 Dec. The difference is not the data but
the pandas version: this review ran with pandas 3.0.2, the backtest on GitHub with 3.1. With the
same package versions as there, the same run gives +144,470 €; the features differ between the
versions only in the fifth decimal. All variants run in the same environment on the same data
and are compared day by day against the main model, t per Newey-West as in the report. The
comparisons therefore hold; the absolute level differs from the published backtest.

For scale: the same main model with other seeds lands 14k and 23k lower. Extended to 4 Dec,
switching from pandas 3.1.2 to 3.0.2 alone moves the result from +158.8k to +207.9k; 9 % of the
quarter hours end up on the other side. Differences of that size are estimation noise. On top of that, these are 17 variants on the same period. That the
best of them reaches a t of around 1.3 against the main model by chance is to be expected.

## Results

| Variant | Net € | €/MWh | t | Max DD € | Spread capped ±200: net € | Short € | vs. main model € (t) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Main model (seeds 0–4)** | +149,279 | 3.88 | 1.93 | −66,416 | +140,719 | −20,342 | |
| Main model, seeds 5–9 | +135,268 | 3.16 | 1.68 | −57,679 | +148,271 | −21,398 | −14,011 (−0.57) |
| Main model, seeds 10–14 | +126,226 | 3.37 | 1.65 | −65,495 | +140,062 | −24,570 | −23,053 (−0.86) |
| _Decision rule_ | | | | | | | |
| Long only, threshold chosen on the long result | +132,964 | 4.54 | 2.15 | −40,478 | +71,971 | 0 | −16,315 (−0.30) |
| Shorts dropped, thresholds unchanged | +169,620 | 6.72 | 2.60 | −23,798 | +92,323 | 0 | +20,342 (0.39) |
| Separate thresholds for long and short (already in the report) | +107,396 | 2.89 | 1.64 | −32,501 | +98,587 | −26,328 | −41,883 (−1.09) |
| Calibration per direction (intercept and slope) | +75,192 | 1.60 | 0.79 | −98,146 | +37,688 | −25,259 | −74,087 (−1.06) |
| Short only if the 80 % quantile is below 0 as well | +134,432 | 4.32 | 2.33 | −31,331 | +83,805 | −17,083 | −14,847 (−0.31) |
| Size by signal strength, 10–20 MW (already in the report) | +264,590 | 3.38 | 1.65 | −132,749 | +265,097 | −35,440 | +115,311 (1.34), twice the volume |
| _Adapting to new market phases_ | | | | | | | |
| Recent days weighted more, half-life 30 days | +50,982 | 1.25 | 0.62 | −79,820 | +64,053 | −73,398 | −98,297 (−2.06) |
| Half-life 60 days | +115,258 | 2.60 | 1.36 | −74,949 | +123,075 | −37,244 | −34,021 (−0.91) |
| Half-life 90 days | +161,669 | 3.67 | 2.06 | −70,246 | +159,942 | −8,369 | +12,390 (0.38) |
| Half-life 180 days | +188,188 | 4.66 | 2.57 | −51,698 | +146,488 | −16,753 | +38,909 (1.25) |
| Only the last 60 days | +23,932 | 0.58 | 0.41 | −60,344 | +54,978 | −32,058 | −125,347 (−1.69) |
| Only the last 90 days | +82,511 | 3.10 | 1.43 | −49,917 | +79,705 | −10,846 | −66,768 (−1.24) |
| Only the last 180 days | +113,035 | 2.75 | 1.56 | −61,360 | +144,420 | −54,682 | −36,244 (−0.91) |
| Daily bias correction over the last 7 known days | +26,080 | 0.63 | 0.33 | −96,226 | +59,486 | −102,640 | −123,199 (−3.04) |
| Daily bias correction over the last 14 known days | +67,676 | 1.70 | 0.83 | −67,080 | +87,410 | −68,296 | −81,603 (−2.11) |
| _Model and data_ | | | | | | | |
| Training target not winsorized | +96,472 | 2.06 | 1.13 | −65,217 | +84,819 | −58,408 | −52,806 (−1.08) |
| With DA load forecast (already in the report) | +120,055 | 2.97 | 1.55 | −56,820 | +134,446 | −17,713 | −29,224 (−0.78) |

No variant is so much better than the main model that chance can be ruled out. Clearly worse are
the daily bias correction (t −3.04 and −2.11) and strong weighting of recent days with a 30-day
half-life (t −2.06). Shorter training windows, calibration per direction and a target without
winsorizing cost between 36k and 125k. Separate thresholds and the load forecast were already in
the report and come out worse again. Sizing by signal strength earns more because it trades twice
the volume; per MWh it is worse and the drawdown is twice as large. With capped spreads it is
clearly ahead of the main model (t 2.81), but with twice the risk. That is a question of position
size, not a better signal.

The 180-day half-life looks best at +39k. But its lead comes almost entirely from two days:
6 Apr with +19.7k and 9 Oct with +15.6k. Without its five best days the variant is 8k behind the
main model. With seeds 5–9 it is 3.6k below (t −0.20), with 10–14 it is 22k above (t 0.80). That
is not a stable effect.

## Where the shorts lose money

Point 1 assumes that the short side is structurally weak. Split the main model by spread size
and it looks different:

| Side | Net € | Hit rate | Spread up to ±200 €/MWh | Spread beyond ±200 €/MWh |
|---|---:|---:|---:|---:|
| Long | +169,620 | 49.7 % | +40,247 € (9,986 quarter hours) | +129,374 € (113 quarter hours) |
| Short | −20,342 | 59.5 % | +68,809 € (5,176 quarter hours) | −89,150 € (110 quarter hours) |

In the normal market the shorts are right more often and earn more than the longs. They lose on
about 1 % of quarter hours, on intraday price spikes. The long side, the other way round, makes
three quarters of its result on 113 quarter hours. So the shorts get the direction right well
enough. What costs them is the spikes.

That is also why "drop the shorts" is no fix, even though it looks good with +20k and a smaller
drawdown. With spreads capped at ±200 €/MWh the result falls from 140,719 € to 92,323 €. Without
shorts the profit depends even more on a few spikes.

How thin the negative short result is also shows in the automatically extended backtest: with
five more delivery days (to 4 Dec, as of 6 Dec) the short side is at +3,950 €.

Live in December, recomputed from the signal files until settlement, with the same costs: the
shorts are at +14,508 € from 1 to 5 Dec, the longs at −290 €. After −4,923 € and −2,481 € on the
first two days came +16,406 € and +18,216 €, then −12,710 € on 5 Dec. Two losing days at the
start of the month say little about the short side.

## Not tested

Power plant outages, cross-border capacity and an own, timestamped load forecast. For the past it
can't be shown what of this was known at 11:00 the day before. A test with them would have the
same problem as the load forecast, which was taken out of the model for that reason. Quantile
forecasts are only in as a filter for shorts, not as full sizing.

## Conclusion

The main model stays unchanged; the live track record keeps deciding. If a change is pursued,
it is a rule against the shorts' spike risk. It would have to be fixed in advance and run as a
shadow model on live data, instead of being picked on this test period.

## Reproduction

The numbers above were computed with pandas 3.0.2. With the pinned versions from
`requirements.txt` the level is different; the comparisons were not rerun.

```bash
pip install -r requirements.txt
export DPS_HF_REVISION=f0120d104201867db5183023dea73470348f32c8
python -m dps fetch --full
PYTHONPATH=. python research/2026-12-review/variants.py              # all variants, about 75 minutes
PYTHONPATH=. python research/2026-12-review/scorecard.py             # tables and summary.json
```

`summary.json` holds every number on this page. The results per quarter hour go to `out/` and
are not checked in.
