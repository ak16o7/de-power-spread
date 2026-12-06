"""Scorecard of every variant in out/, paired with the main model on the same days, plus
the numbers quoted in README.md of this folder. Writes summary.json next to this file.

  PYTHONPATH=. python research/2026-12-review/scorecard.py
"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from dps import backtest, config, metrics, trading  # noqa: E402
from variants import VARIANTS  # noqa: E402

OUT = HERE / "out"
CAP = 200.0


def load(key: str) -> pd.DataFrame | None:
    p = OUT / f"{key}.parquet"
    return pd.read_parquet(p) if p.exists() else None


def repriced(r: pd.DataFrame) -> pd.DataFrame:
    pn = trading.pnl(r["side"], r["da"], r["id_aep"])
    return r.assign(**{c: pn[c].to_numpy() for c in pn.columns})


def row(key: str, label: str, r: pd.DataFrame, main: pd.DataFrame, days: list) -> dict:
    s = metrics.summary(r, days)
    c = backtest.capped(r, CAP)
    d = metrics.daily(r, days)
    lo, sh = r[r["side"] > 0], r[r["side"] < 0]
    return {
        "key": key, "label": label, "net_eur": s["net_eur"], "eur_per_mwh": s["eur_per_mwh"], "mwh": s["mwh"],
        "t_daily_hac": s["t_daily_hac"], "max_drawdown_eur": s["max_drawdown_eur"],
        "without_best_10_days_eur": round(float(d.sort_values(ascending=False).iloc[10:].sum()), 0),
        "capped_net_eur": round(float(c["net"].sum()), 0),
        "capped_t": metrics._num(metrics.hac_t(metrics.daily(c, days).to_numpy()), 2),
        "long_net_eur": round(float(lo["net"].sum()), 0), "short_net_eur": round(float(sh["net"].sum()), 0),
        "short_mwh": round(float(sh["mwh"].sum()), 0),
        "diff_vs_main_eur": round(float(d.sum() - metrics.daily(main, days).sum()), 0),
        "t_vs_main": metrics.compare(r, main, days)["t_hac"],
        "t_vs_main_capped": metrics.compare(c, backtest.capped(main, CAP), days)["t_hac"],
    }


def tails(main: pd.DataFrame) -> dict:
    """Long and short PnL of the main model, quarter hours with |spread| <= CAP and above."""
    m = main.assign(spread=main["id_aep"] - main["da"])
    out = {}
    for name, g in (("long", m[m["side"] > 0]), ("short", m[m["side"] < 0])):
        big = g["spread"].abs() > CAP
        hit = (g["spread"] > 0) if name == "long" else (g["spread"] < 0)
        out[name] = {"net_eur": round(float(g["net"].sum()), 0), "quarter_hours": int(len(g)),
                     "hit_rate": round(float(hit.mean()), 3),
                     "normal_net_eur": round(float(g.loc[~big, "net"].sum()), 0), "normal_qh": int((~big).sum()),
                     "spike_net_eur": round(float(g.loc[big, "net"].sum()), 0), "spike_qh": int(big.sum())}
    return out


def seed_check(days: list) -> list[dict]:
    out = []
    for a, b in (("hl_180", "main"), ("hl_180_s5_9", "seeds_5_9"), ("hl_180_s10_14", "seeds_10_14")):
        A, B = load(a), load(b)
        if A is None or B is None:
            continue
        out.append({"variant": a, "against": b, "diff_eur": round(float(A["net"].sum() - B["net"].sum()), 0),
                    "t": metrics.compare(A, B, days)["t_hac"]})
    A, B = load("hl_180"), load("main")
    if A is not None:
        diff = A.groupby("day")["net"].sum() - B.groupby("day")["net"].sum()
        out.append({"hl_180_best_days": {str(k): round(float(v), 0) for k, v in diff.nlargest(2).items()},
                    "hl_180_without_its_5_best_days_eur": round(float(diff.sort_values(ascending=False).iloc[5:].sum()), 0)})
    return out


def live_by_side(first: str = "2026-12-01") -> dict:
    """Live signals since `first`, priced with the stored ID-AEP and DA (costs as in the backtest,
    no penalty for a missing ID-AEP). A rough cross-check until live/ledger.csv has the days."""
    root = HERE.parents[1]
    data = Path(config.DATA_DIR)
    ida = pd.read_parquet(data / "id_aep.parquet").set_index("ts").iloc[:, 0]
    da = pd.read_parquet(data / "da.parquet").set_index("ts").iloc[:, 0]
    rows = []
    for f in sorted(glob.glob(str(root / config.SIGNALS_DIR / "*.csv"))):
        day = Path(f).stem
        if day < first:
            continue
        s = pd.read_csv(f)
        ts = pd.to_datetime(s["ts_utc"], utc=True)
        s["spread"] = ts.map(ida).to_numpy() - ts.map(da).to_numpy()
        s = s[(s["side"] != 0) & s["spread"].notna()]
        mwh = s["size_mw"] * 0.25
        s = s.assign(net=s["side"] * s["spread"] * mwh - mwh * config.ROUND_TRIP_COST_EUR_MWH)
        for side, g in s.groupby("side"):
            rows.append({"day": day, "side": "long" if side > 0 else "short", "qh": int(len(g)),
                         "net_eur": round(float(g["net"].sum()), 0)})
    return {"rows": rows, "short_total_eur": round(sum(r["net_eur"] for r in rows if r["side"] == "short"), 0),
            "long_total_eur": round(sum(r["net_eur"] for r in rows if r["side"] == "long"), 0)}


def main() -> None:
    base = load("main")
    days = sorted(base["day"].unique())
    rows = [row(fv.key, fv.label, r, base, days) for fv in VARIANTS if (r := load(fv.key)) is not None]
    drop = repriced(base.assign(side=np.where(base["side"] > 0, base["side"], 0.0)))
    rows.append(row("main_drop_shorts", "Hauptmodell, Shorts weggelassen (Schwellen unverändert)", drop, base, days))
    out = {"test_period": {"from": str(days[0]), "to": str(days[-1]), "days": len(days)},
           "variants": rows, "main_long_short_tails": tails(base), "recency_seed_check": seed_check(days)}
    try:
        out["live_by_side"] = live_by_side()
    except FileNotFoundError:
        out["live_by_side"] = None
    (HERE / "summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(pd.DataFrame(rows).drop(columns=["label"]).to_string(index=False))
    print(json.dumps({k: out[k] for k in ("main_long_short_tails", "recency_seed_check")}, indent=1))
    if out["live_by_side"]:
        print(pd.DataFrame(out["live_by_side"]["rows"]).to_string(index=False), out["live_by_side"]["short_total_eur"],
              out["live_by_side"]["long_total_eur"])


if __name__ == "__main__":
    main()
