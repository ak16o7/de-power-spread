"""Live against backtest, position by position.

A live signal is the delivery month's model applied to the day's features at the decision
time. For every signal of the last week this recomputes both with the backtest's own
functions, on the data the signal saw: the month model refit with fit_for_day on the dataset
revision recorded when it was trained, the features rebuilt on the revision the signal
recorded. Same code and same data must give the same positions; any difference fails the run.
Signals before config.PARITY_START were made before the last implementation fix and are not
checked (README, changes 5 and 6).
"""
from __future__ import annotations

import json
import logging
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from . import config, hf
from .backtest import dataset, fit_for_day
from .model import decide
from .util import BERLIN, now

LOG = logging.getLogger(__name__)
DAYS = 8          # delivery days checked per run: a week, plus one day of overlap


def _rev(revs: list[str] | None) -> str | None:
    return revs[0] if revs and len(revs) == 1 else None


def recompute(meta: dict, models: dict | None = None) -> tuple[np.ndarray, np.ndarray, float]:
    """(side, forecast, threshold) for the signal described by `meta` (a signal .json, or the
    engine part of one), computed with the backtest's functions on the revisions it recorded."""
    day = date.fromisoformat(meta["delivery_day"])
    m = meta["model"]
    key = (m["trained_for_day"], tuple(m["hf_revisions"]))
    models = {} if models is None else models
    if key not in models:
        trained_for = date.fromisoformat(m["trained_for_day"])
        with hf.pinned(_rev(m["hf_revisions"])):
            hist, cols = dataset(config.START, trained_for)
            model, threshold, _ = fit_for_day(hist, cols, trained_for)
        models[key] = (model, threshold, cols)
    model, threshold, cols = models[key]
    with hf.pinned(_rev(meta["hf_revisions"])):
        target, _ = dataset(day, day + timedelta(days=1), as_of=pd.Timestamp(meta["as_of"]))
    pred = model.predict(target[cols])
    return decide(pred, threshold), pred, threshold


def run(days: int = DAYS) -> dict:
    """Check the signals of the last `days` delivery days; writes reports/parity.json."""
    today = now().tz_convert(BERLIN).date()
    lo = max(config.PARITY_START, today - timedelta(days=days - 1))
    models: dict = {}
    rows = []
    for js in sorted(Path(config.SIGNALS_DIR).glob("*.json")):
        meta = json.loads(js.read_text())
        day = date.fromisoformat(meta["delivery_day"])
        if day < lo:
            continue
        live = pd.read_csv(js.with_suffix(".csv"))
        side, pred, threshold = recompute(meta, models)
        diff = int((side != live["side"].to_numpy()).sum())
        rows.append({"delivery_day": str(day), "quarter_hours": int(len(live)),
                     "positions_differing": diff,
                     "max_forecast_diff_eur_mwh": round(float(np.max(np.abs(np.round(pred, 2)
                                                                            - live["pred_spread_eur_mwh"].to_numpy()))), 2),
                     "threshold_live": meta["threshold_eur_mwh"], "threshold_backtest": threshold,
                     "data_revision": _rev(meta["hf_revisions"]),
                     "model_data_revision": _rev(meta["model"]["hf_revisions"])})
        LOG.info("parity %s: %d of %d positions differ, threshold live %s / backtest %s", day, diff, len(live),
                 meta["threshold_eur_mwh"], threshold)
    ok = all(r["positions_differing"] == 0 and r["threshold_live"] == r["threshold_backtest"] for r in rows)
    out = {"generated_at": now().isoformat(), "checked_from": str(lo), "signals": len(rows), "identical": ok,
           "rows": rows}
    rep = Path(config.REPORTS_DIR)
    rep.mkdir(parents=True, exist_ok=True)
    (rep / "parity.json").write_text(json.dumps(out, indent=1))
    return out
