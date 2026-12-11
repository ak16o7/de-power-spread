"""Year-end review 2026: variants aimed at the model's known weak spots, on the engine's own walk-forward.

Same data, features, splits, costs and threshold grid as dps.robustness. The main model
is run here again, so every variant is compared with it on identical inputs (paired
daily PnL). Research only, not part of the strategy; every result is reported.

From the repository root, with the weather data pinned to the published backtest:

  DPS_HF_REVISION=f0120d104201867db5183023dea73470348f32c8 python -m dps fetch --full
  DPS_HF_REVISION=f0120d104201867db5183023dea73470348f32c8 \
      PYTHONPATH=. python research/2026-12-review/variants.py [key ...]   -> out/<key>.parquet
  PYTHONPATH=. python research/2026-12-review/scorecard.py               -> summary.json

A full run takes about 75 minutes; the recency-weighted fits are the slow part.
"""
from __future__ import annotations

import json
import logging
import sys
import time
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from dps import backtest, config, metrics, robustness as rb, trading
from dps.model import SpreadModel, choose_threshold, guard
from dps.util import issue_time

OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
END = date(2026, 11, 30)          # test period of the published backtest: 2026-01-01..2026-11-29
CAP = 200.0                       # spread cap for calibration and bias estimates only
LOG = logging.getLogger("review")


@dataclass(frozen=True)
class FV:
    key: str
    label: str
    base: rb.Variant = rb.Variant("main", "", "")
    long_only: bool = False
    half_life: float | None = None    # recency weighting of training days (days)
    window: int | None = None         # rolling window: newest N labelled days only
    calibrate: bool = False           # per-direction linear calibration of the prediction
    bias_days: int | None = None      # daily bias correction from the newest known residuals
    short_q: float | None = None      # short only if this quantile of the spread is < 0


VARIANTS = [
    FV("main", "Hauptmodell (Startwerte 0–4)"),
    FV("seeds_5_9", "Hauptmodell, Startwerte 5–9 (Rauschmaß)", base=rb.Variant("s", "", "", seeds=(5, 6, 7, 8, 9))),
    FV("seeds_10_14", "Hauptmodell, Startwerte 10–14 (Rauschmaß)", base=rb.Variant("s", "", "", seeds=(10, 11, 12, 13, 14))),
    FV("long_only", "nur Long-Signale (Schwelle auf Long-PnL gewählt)", long_only=True),
    FV("split", "getrennte Schwellen long/short, „nie“ erlaubt (schon im Repo)", base=rb.Variant("split", "", "", rule="split")),
    FV("calibrated", "Kalibrierung je Richtung (Achsenabschnitt + Steigung)", calibrate=True),
    FV("hl_30", "Recency-Gewichtung, Halbwertszeit 30 Tage", half_life=30),
    FV("hl_60", "Recency-Gewichtung, Halbwertszeit 60 Tage", half_life=60),
    FV("hl_90", "Recency-Gewichtung, Halbwertszeit 90 Tage", half_life=90),
    FV("hl_180", "Recency-Gewichtung, Halbwertszeit 180 Tage", half_life=180),
    FV("win_60", "rollierendes Fenster 60 Tage", window=60),
    FV("win_90", "rollierendes Fenster 90 Tage", window=90),
    FV("win_180", "rollierendes Fenster 180 Tage", window=180),
    FV("bias_7", "tägliche Bias-Korrektur, letzte 7 bekannte Tage", bias_days=7),
    FV("bias_14", "tägliche Bias-Korrektur, letzte 14 bekannte Tage", bias_days=14),
    FV("no_winsor", "Trainingsziel nicht winsorisiert", base=rb.Variant("nw", "", "", clip_quantiles=(0.0, 1.0))),
    FV("short_q80", "Short nur, wenn auch das 80-%-Quantil < 0", short_q=0.8),
    FV("signal_size", "Größe nach Signalstärke 10–20 MW (schon im Repo)", base=rb.Variant("sz", "", "", sizing="signal")),
    FV("with_load", "mit DA-Lastprognose (schon im Repo)", base=rb.Variant("wl", "", "", data="with_load")),
    # robustness of the best row: same half-life, other seed sets (compare with seeds_5_9 / seeds_10_14)
    FV("hl_180_s5_9", "Recency 180 Tage, Startwerte 5–9", half_life=180, base=rb.Variant("s", "", "", seeds=(5, 6, 7, 8, 9))),
    FV("hl_180_s10_14", "Recency 180 Tage, Startwerte 10–14", half_life=180, base=rb.Variant("s", "", "", seeds=(10, 11, 12, 13, 14))),
]


# ----------------------------------------------------------------------------- fitting
def _weights(days: pd.Series, half_life: float | None) -> np.ndarray | None:
    if not half_life:
        return None
    d = pd.to_datetime(days.astype(str))
    age = (d.max() - d).dt.days.to_numpy(dtype="float64")
    return 0.5 ** (age / half_life)


class WSpreadModel(SpreadModel):
    """SpreadModel with optional sample weights (recency) and an optional quantile loss."""

    def __init__(self, *a, weights=None, **k):
        super().__init__(*a, **k)
        self.weights = weights

    def fit(self, X, y):
        ok = y.notna().to_numpy()
        lo, hi = np.quantile(y[ok], self.clip_quantiles)
        self.clip = (float(lo), float(hi))
        self.columns = list(X.columns)
        Xa = X.loc[ok].to_numpy(dtype="float64")
        ya = y[ok].clip(lo, hi).to_numpy(dtype="float64")
        w = None if self.weights is None else np.asarray(self.weights)[ok]
        self.ests = [HistGradientBoostingRegressor(**{**self.params, "random_state": s}).fit(Xa, ya, sample_weight=w)
                     for s in self.seeds]
        return self


def fit(lab: pd.DataFrame, cols: list[str], fv: FV, quantile: float | None = None):
    if quantile is None and not fv.half_life:
        return rb._fit(lab, cols, fv.base)
    params = {**config.MODEL_PARAMS, **dict(fv.base.params)}
    if quantile is not None:
        params = {**params, "loss": "quantile", "quantile": quantile}
    m = WSpreadModel(params, fv.base.clip_quantiles, fv.base.seeds, weights=_weights(lab["day"], fv.half_life))
    return [m.fit(lab[cols], lab["spread"])]


# ----------------------------------------------------------------------------- decisions
def sides(pred, state, fv: FV, extra=None):
    if fv.calibrate:
        a, th = state
        e = calibrated(pred, a)
        return np.where(np.abs(e) > th, np.sign(e), 0.0)
    s = rb._sides(pred, state, fv.base)
    if fv.long_only:
        s = np.where(s > 0, s, 0.0)
    if fv.short_q is not None and extra is not None:
        s = np.where((s < 0) & ~(extra < 0), 0.0, s)
    return s


def choose(pred, da, ida, fv: FV, extra=None, calib=None):
    if fv.calibrate:
        e = calibrated(pred, calib)
        th, _ = choose_threshold(e, da, ida)
        return (calib, th)
    if fv.long_only or fv.short_q is not None:
        grid = fv.base.grid or config.THRESHOLD_GRID
        table = [(round(float(trading.pnl(sides(pred, th, fv, extra), da, ida)["net"].sum()), 6), th) for th in grid]
        return max(table)[1]
    return rb._choose(pred, da, ida, fv.base)


def fit_calibration(pred, spread) -> dict:
    """Per sign of the prediction: spread (capped) = a + b * pred, b >= 0."""
    out = {}
    pred, y = np.asarray(pred, float), np.clip(np.asarray(spread, float), -CAP, CAP)
    for s in (1, -1):
        m = (np.sign(pred) == s) & ~np.isnan(y)
        if m.sum() < 200:
            out[s] = (0.0, 1.0)
            continue
        A = np.column_stack([np.ones(m.sum()), pred[m]])
        a, b = np.linalg.lstsq(A, y[m], rcond=None)[0]
        if b < 0:                                   # anti-calibrated: keep only the mean
            a, b = float(y[m].mean()), 0.0
        out[s] = (float(a), float(b))
    return out


def calibrated(pred, calib) -> np.ndarray:
    pred = np.asarray(pred, float)
    a = np.where(pred >= 0, calib[1][0], calib[-1][0])
    b = np.where(pred >= 0, calib[1][1], calib[-1][1])
    return a + b * pred


# ----------------------------------------------------------------------------- walk
def walk(df: pd.DataFrame, cols: list[str], fv: FV) -> tuple[pd.DataFrame, list[dict]]:
    v = fv.base
    cols = rb._cols(cols, v)
    parts, oos, months = [], [], []
    for sp in backtest.splits(df, config.START, END, min_train_days=v.min_train_days):
        lab = sp.train[sp.train["spread"].notna()]
        days = sorted(lab["day"].unique())
        if fv.window:
            days = days[-fv.window:]
            lab = lab[lab["day"].isin(days)]
        vd = set(days[-v.validation_days:])
        val = sp.train[sp.train["day"].isin(vd)]          # as in dps.robustness: unlabelled rows count too
        fit_part = lab[~lab["day"].isin(vd)]
        vpred = rb._predict(fit(fit_part, cols, fv), val[cols])
        vq = rb._predict(fit(fit_part, cols, fv, quantile=fv.short_q), val[cols]) if fv.short_q else None
        calib = None
        if fv.calibrate:   # validation predictions plus every earlier out-of-sample prediction known now
            P, Y = vpred, val["spread"].to_numpy()
            if oos:
                k = pd.concat(oos)
                k = k[(k["spread_known_at"] <= sp.cutoff) & ~k["day"].isin(vd)]
                P, Y = np.concatenate([k["pred"].to_numpy(), P]), np.concatenate([(k["id_aep"] - k["da"]).to_numpy(), Y])
            calib = fit_calibration(P, Y)
        state = choose(vpred, val["da"].to_numpy(), val["id_aep"].to_numpy(), fv, vq, calib)
        pred = rb._predict(fit(lab, cols, fv), sp.test[cols])
        q = rb._predict(fit(lab, cols, fv, quantile=fv.short_q), sp.test[cols]) if fv.short_q else None
        used = pred
        if fv.bias_days:
            used = pred + daily_bias(sp, pred, oos, val, vpred, fv.bias_days)
        side, _ = guard(sides(used, state, fv, q), sp.test)
        r = backtest.results_frame(side, sp.test, "model", pred)
        r["pred_used"] = used
        r["spread_known_at"] = sp.test["spread_known_at"].to_numpy()
        parts.append(r)
        oos.append(r[["day", "pred", "da", "id_aep", "spread_known_at"]])
        months.append({"month": f"{sp.month:%Y-%m}", "state": str(state), "train_days": len(days)})
    return pd.concat(parts), months


def daily_bias(sp, pred, oos, val, vpred, k: int) -> np.ndarray:
    """For each test day: mean of (capped spread - prediction) over the newest k days whose
    label was known at that day's decision time. Pool: earlier out-of-sample predictions,
    this month's own predictions once their labels are known, the validation predictions."""
    test = sp.test
    frame = lambda day, ida, da, p, known: pd.DataFrame({"day": np.asarray(day), "known": np.asarray(known),
                                                         "res": np.clip(np.asarray(ida, float) - np.asarray(da, float), -CAP, CAP) - np.asarray(p, float)})
    # residuals of what was really predicted out of sample; validation only for days without one
    pool = [frame(o["day"], o["id_aep"], o["da"], o["pred"], o["spread_known_at"]) for o in oos]
    pool.append(frame(test["day"], test["id_aep"], test["da"], pred, test["spread_known_at"]))
    have = set(pd.concat(pool)["day"]) if pool else set()
    vmask = ~val["day"].isin(have).to_numpy()
    pool.append(frame(val["day"][vmask], val["id_aep"][vmask], val["da"][vmask], np.asarray(vpred)[vmask], val["spread_known_at"][vmask]))
    P = pd.concat(pool).dropna()
    per_day = P.groupby("day").agg(res=("res", "mean"), known=("known", "max"))
    out = np.zeros(len(test))
    days = test["day"].to_numpy()
    for d in np.unique(days):
        t = issue_time(d)
        kn = per_day[per_day["known"] <= t].sort_index()
        b = float(kn["res"].iloc[-k:].mean()) if len(kn) else 0.0
        out[days == d] = b
    return out


# ----------------------------------------------------------------------------- run
def main(keys: list[str]) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    for n in ("httpx", "huggingface_hub", "filelock"):
        logging.getLogger(n).setLevel(logging.WARNING)
    todo = [v for v in VARIANTS if not keys or v.key in keys]
    data = {}
    for fv in todo:
        if (OUT / f"{fv.key}.parquet").exists():
            LOG.info("%s: done before, skipped", fv.key)
            continue
        kind = fv.base.data
        if kind not in data:
            kw = {"with_load": {"use_load_forecast": True}}.get(kind, {"use_load_forecast": False})
            data[kind] = backtest.dataset(config.START, END, **kw)
        df, cols = data[kind]
        t0 = time.time()
        res, months = walk(df, cols, fv)
        res.assign(day=res["day"].astype(str)).to_parquet(OUT / f"{fv.key}.parquet")
        (OUT / f"{fv.key}_months.json").write_text(json.dumps(months, indent=1))
        days = sorted(res["day"].unique())
        s = metrics.summary(res, days)
        LOG.info("%-12s net %9.0f  %5.2f EUR/MWh  %6.0f MWh  t %5s  long %8.0f short %8.0f  %3.0fs", fv.key, s["net_eur"],
                 s["eur_per_mwh"] or 0, s["mwh"], s["t_daily_hac"], res.loc[res.side > 0, "net"].sum(),
                 res.loc[res.side < 0, "net"].sum(), time.time() - t0)


if __name__ == "__main__":
    main(sys.argv[1:])
