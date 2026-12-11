"""Turn reports/backtest.json + explain.json into a chart, REPORT.md and the README section."""
from __future__ import annotations

import json
import logging
import re
from pathlib import Path

import pandas as pd

from . import config, explain

LOG = logging.getLogger(__name__)

LABEL = {"model": "Model", "always_long": "Always long", "always_short": "Always short",
         "slot_sign_28d": "Sign per quarter hour (28 d)", "last_known_sign": "Last known sign"}
ORDER = ["model", "always_long", "always_short", "slot_sign_28d", "last_known_sign"]
# reference categorical palette (light), fixed order: model first
COLOR = dict(zip(ORDER, ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]))
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
POS, NEG = "#2a78d6", "#e34948"   # diverging pair for monthly PnL sign


def _fmt(x, nd=0, signed=False):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return "–"
    return f"{x:+,.{nd}f}" if signed else f"{x:,.{nd}f}"


def live_daily(ledger_path: Path | None = None) -> pd.Series:
    """Net PnL per counted live day (late signals never count), indexed by delivery day."""
    p = ledger_path or Path(config.LIVE_DIR) / "ledger.csv"
    if not p.is_file():
        return pd.Series(dtype="float64")
    lg = pd.read_csv(p, dtype={"day": str})
    lg = lg[~lg["late"].astype(bool)]
    return lg.groupby(pd.to_datetime(lg["day"]))["net_eur"].sum().astype("float64")


def chart(results: pd.DataFrame, out: Path, title_note: str = "", live: pd.Series | None = None) -> None:
    """Backtest: model and baselines. With `live`: a dashed line at the first live day and the live
    record from there, starting at the backtest model's level on the day before."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    res = results.copy()
    res["day"] = pd.to_datetime(res["day"].astype(str))
    days = pd.date_range(res["day"].min(), res["day"].max(), freq="D")
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(9, 6.4), height_ratios=[2.2, 1], facecolor=SURFACE,
                                 constrained_layout=True)
    for a in (ax, bx):
        a.set_facecolor(SURFACE)
        for side in ("top", "right"):
            a.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            a.spines[side].set_color(GRID)
        a.tick_params(colors=INK2, labelsize=8.5)
        a.grid(axis="y", color=GRID, linewidth=0.8)
        a.set_axisbelow(True)
    for s in ORDER:
        g = res[res["strategy"] == s]
        if g.empty:
            continue
        cum = g.groupby("day")["net"].sum().reindex(days, fill_value=0).cumsum() / 1000
        with_live = live is not None and len(live)
        name = "Model, backtest" if s == "model" and with_live else LABEL[s]
        ax.plot(cum.index, cum.to_numpy(), color=COLOR[s], linewidth=2.0, label=name,
                zorder=3 if s == "model" else 2)
        if s == "model":
            ax.annotate(f"{'Backtest' if with_live else LABEL[s]}  {_fmt(cum.iloc[-1], 1, signed=True)} k€",
                        (cum.index[-1], cum.iloc[-1]),
                        xytext=(6, 0), textcoords="offset points", va="center", fontsize=8.5, color=INK)
    if live is not None and len(live):
        start = live.index.min()
        mg = res[res["strategy"] == "model"].groupby("day")["net"].sum()
        base = float(mg[mg.index < start].sum()) / 1000
        lv = live.reindex(pd.date_range(start, live.index.max(), freq="D"), fill_value=0.0)
        lc = base + lv.cumsum() / 1000
        ax.plot([start - pd.Timedelta(days=1), *lc.index], [base, *lc.to_numpy()], color=INK, linewidth=2.2,
                zorder=4, label="Model, live (actual signals)")
        ax.axvline(start, color=INK2, linewidth=0.9, linestyle="--", zorder=1)
        ax.annotate(f"Live start {start:%-d %b %Y}", (start, 1), xycoords=("data", "axes fraction"),
                    xytext=(4, -4), textcoords="offset points", va="top", fontsize=8, color=INK2)
    ax.axhline(0, color=INK2, linewidth=0.8)
    ax.set_ylabel("Cumulative net PnL, k€", color=INK2, fontsize=9)
    ax.set_title(f"Day-ahead → ID-AEP: model vs. baselines{title_note}", loc="left", color=INK, fontsize=11)
    leg = ax.legend(loc="best", frameon=False, fontsize=8.5)
    for t in leg.get_texts():
        t.set_color(INK)
    m = res[res["strategy"] == "model"]
    monthly = m.groupby(m["day"].dt.to_period("M"))["net"].sum() / 1000
    x = range(len(monthly))
    bx.bar(x, monthly.to_numpy(), color=[POS if v >= 0 else NEG for v in monthly], width=0.7,
           edgecolor=SURFACE, linewidth=2)
    bx.set_xticks(list(x), [p.strftime("%b %y") for p in monthly.index])
    bx.axhline(0, color=INK2, linewidth=0.8)
    bx.set_ylabel("Model per month, k€", color=INK2, fontsize=9)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    plt.close(fig)


def verdict(bt: dict) -> list[str]:
    """The pre-stated pass/fail check and the numbers that decide whether it matters."""
    m = bt["strategies"]["model"]
    vs = bt["model_vs"]
    won = [f"{LABEL[b]} (t {_fmt(v['t_hac'], 2)})" for b, v in vs.items() if (v.get("t_hac") or 0) > 2]
    lost = [f"{LABEL[b]} (t {_fmt(v['t_hac'], 2)})" for b, v in vs.items() if not (v.get("t_hac") or 0) > 2]
    passed = bt.get("verdict", {}).get("passed", not lost)
    L = ["**Verdict on the criterion fixed in advance** (the model only counts if it beats every baseline "
         "in daily PnL with t > 2): " + ("**met**." if passed else "**not met**.")]
    if won:
        L[-1] += f" Beaten: {', '.join(won)}."
    if lost:
        L[-1] += f" Not beaten: {', '.join(lost)}."
    be = (bt.get("break_even_slippage_eur_mwh") or {}).get("model")
    ls = (bt.get("long_short") or {}).get("model")
    sp = (bt.get("spike_sensitivity") or {}).get("model", {})
    wb = next((v for k, v in sp.items() if k.startswith("without_best_")), None)
    nbest = next((k.split("_")[2] for k in sp if k.startswith("without_best_")), "10")
    bullets = []
    if be is not None:
        bullets.append(f"- **Execution break-even:** The model earns {_fmt(m['eur_per_mwh'], 2, True)} €/MWh "
                       f"net at {_fmt(bt['assumptions']['slippage_eur_mwh'], 1)} €/MWh slippage. If the exit costs "
                       f"more than {_fmt(be, 1)} €/MWh against the ID-AEP, the profit is gone. Whether real execution "
                       "manages that, this backtest can't show: the ID-AEP is an index, not a price you can "
                       "trade at.")
    if ls:
        bullets.append(f"- **Long vs. short:** long {_fmt(ls['long_net_eur'], 0, True)} € on {_fmt(ls['long_mwh'])} MWh, "
                       f"short {_fmt(ls['short_net_eur'], 0, True)} € on {_fmt(ls['short_mwh'])} MWh.")
    if wb is not None:
        bullets.append(f"- **Spikes:** without the {nbest} best days, {_fmt(wb, 0, True)} € remain "
                       f"of {_fmt(m['net_eur'], 0, True)} €.")
    return L + ([""] + bullets if bullets else [])


def markdown(bt: dict, ex: dict | None, image: str = "reports/pnl.png", rob: dict | None = None,
             chk: dict | None = None) -> str:
    from . import checks, robustness
    a = bt["assumptions"]
    tp = bt["test_period"]
    L = [f"Test period {tp['from']} to {tp['to']} ({tp['days']} days, walk-forward, every month out of sample). "
         f"Position {a['size_mw']:.0f} MW per traded quarter hour, entry at the day-ahead price, exit valued "
         f"at the ID-AEP (benchmark, not a tradable price). "
         f"Costs: {_fmt(a['fee_eur_mwh_per_leg'], 2)} €/MWh per side, {_fmt(a['slippage_eur_mwh'], 1)} €/MWh slippage "
         f"on exit, {_fmt(a['missing_exit_penalty_eur_mwh'], 0)} €/MWh penalty if the ID-AEP is missing.\n",
         *verdict(bt), "",
         f"![PnL]({image})\n",
         "| Strategy | Net € | €/MWh | MWh | Hit rate | Sharpe (ann.) | t (HAC) | Max drawdown € | Worst day € | ID-AEP missing |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s in ORDER:
        v = bt["strategies"].get(s)
        if not v:
            continue
        name = f"**{LABEL[s]}**" if s == "model" else LABEL[s]
        L.append(f"| {name} | {_fmt(v['net_eur'], 0, True)} | {_fmt(v['eur_per_mwh'], 2, True)} | {_fmt(v['mwh'])} | "
                 f"{_fmt(None if v['hit_rate'] is None else v['hit_rate'] * 100, 0)} % | {_fmt(v['sharpe_daily_ann'], 2)} | "
                 f"{_fmt(v['t_daily_hac'], 2)} | {_fmt(v['max_drawdown_eur'])} | {_fmt(v['worst_day_eur'])} | {v['missing_exit_qh']} |")
    mc = bt.get("model_vs_capped", {})
    cap = mc.get("cap_eur_mwh")
    L += ["", "**Model minus baseline**, daily PnL (t > 2: a lead beyond noise):", "",
          "| vs. | Avg €/day | t (HAC) |" + (f" Avg €/day, spread capped ±{cap:.0f} | t |" if mc else ""),
          "|---|---:|---:|" + ("---:|---:|" if mc else "")]
    for b, v in bt["model_vs"].items():
        extra = f" {_fmt(mc[b]['mean_eur_per_day'], 1, True)} | {_fmt(mc[b]['t_hac'], 2)} |" if b in mc else ""
        L.append(f"| {LABEL[b]} | {_fmt(v['mean_eur_per_day'], 1, True)} | {_fmt(v['t_hac'], 2)} |" + extra)
    sp = bt.get("spike_sensitivity")
    if sp:
        first = next(iter(sp.values()))
        caps = [k for k in first if k != "top10_qh_net_eur" and not k.startswith("without_best_")]
        wb = next((k for k in first if k.startswith("without_best_")), None)
        wb_head = f" without the {wb.split('_')[2]} best days |" if wb else ""
        L += ["", "**Spike dependence**: net PnL in € if the spread were capped at ±X €/MWh (t in brackets). "
              "What disappears under the cap came from a few price spikes.", "",
              "| Strategy | uncapped | of which 10 largest quarter hours |" + wb_head + " "
              + " | ".join(f"±{c}" for c in caps) + " |",
              "|---|---:|---:|" + ("---:|" if wb else "") + "---:|" * len(caps)]
        for s in ORDER:
            row = sp.get(s)
            if not row:
                continue
            cells = " | ".join(f"{_fmt(row[c]['net_eur'], 0, True)} ({_fmt(row[c]['t_daily_hac'], 1)})" for c in caps)
            wb_cell = f" {_fmt(row[wb], 0, True)} |" if wb else ""
            L.append(f"| {LABEL[s]} | {_fmt(bt['strategies'][s]['net_eur'], 0, True)} | "
                     f"{_fmt(row['top10_qh_net_eur'], 0, True)} |{wb_cell} {cells} |")
    slips = list(next(iter(bt["slippage_sensitivity"].values())).keys())
    be = bt.get("break_even_slippage_eur_mwh") or {}
    L += ["", "**Cost sensitivity**: net PnL in € at a slippage (€/MWh against the ID-AEP) of", "",
          "| Strategy | " + " | ".join(_fmt(float(k), 1) for k in slips) + " |" + (" Break-even €/MWh |" if be else ""),
          "|---|" + "---:|" * len(slips) + ("---:|" if be else "")]
    for s in ORDER:
        row = bt["slippage_sensitivity"].get(s)
        if row:
            b = be.get(s)
            L.append(f"| {LABEL[s]} | " + " | ".join(_fmt(row[k], 0, True) for k in slips) + " |"
                     + (f" {_fmt(b, 1) if b is not None and b > 0 else '– (loses even without slippage)'} |" if be else ""))
    ls = bt.get("long_short")
    if ls:
        L += ["", "**Long and short side** (net €, MWh in brackets)", "",
              "| Strategy | long | short |", "|---|---:|---:|"]
        for s in ORDER:
            r = ls.get(s)
            if r:
                L.append(f"| {LABEL[s]} | {_fmt(r['long_net_eur'], 0, True)} ({_fmt(r['long_mwh'])}) | "
                         f"{_fmt(r['short_net_eur'], 0, True)} ({_fmt(r['short_mwh'])}) |")
    L += ["", "**Model per month**", "", "| Month | Net € | MWh | Threshold €/MWh | Training days |", "|---|---:|---:|---:|---:|"]
    th = {m["month"]: m for m in bt["months"]}
    for mon, v in bt["model_monthly"].items():
        mm = th.get(mon, {})
        L.append(f"| {mon} | {_fmt(v['net_eur'], 0, True)} | {_fmt(v['mwh'])} | {_fmt(mm.get('threshold'), 0)} | "
                 f"{mm.get('train_days', '–')} |")
    L += ["", "### Robustness: every variant tested", "",
          "Same walk-forward, same costs. Every variant is here, including the bad ones. Calling the best row "
          "the strategy would be fitting to the test period: the table shows how uncertain the headline "
          "number is.", "",
          robustness.markdown(rob)]
    L += ["### What a forecast error costs (ex post)", "", explain.markdown(ex) if ex else "_missing_"]
    L += ["### Are the weather data timestamps right?", "",
          "The lookahead test checks that the code respects every `available_at`. Whether the stamps themselves "
          "are right can be checked where the dataset has both kinds of forecast: archive values (\"day 1\" = at "
          "least 24 h old, \"day 2\" = 48 h) and complete runs (backfilled or recorded live).", "",
          checks.markdown(chk)]
    prov = bt.get("provenance") or {}
    if prov:
        rev = ", ".join(prov.get("hf_revisions") or []) or "–"
        cc = str(prov.get("code_commit") or "–")
        cc = cc[:7] + ("+dirty" if cc.endswith("+dirty") else "")
        L += ["", f"<sub>Computed {bt['generated_at'][:16].replace('T', ' ')} UTC, code {cc}, "
                  f"weather data {prov.get('hf_dataset')} @ {rev[:12] if rev != '–' else rev}.</sub>"]
    return "\n".join(L) + "\n"


def _rob(rob: dict | None) -> dict:
    return {r["key"]: r for r in (rob or {}).get("variants", [])}


def readme_markdown(bt: dict, ex: dict | None, rob: dict | None, image: str = "reports/pnl.png",
                    live_start: str | None = None) -> str:
    """The short version for the README (readers from power trading). Everything else is in
    REPORT.md. Every statement is derived from the numbers, so it stays true when the weekly
    run updates them."""
    st = bt["strategies"]
    m = st["model"]
    tp = bt["test_period"]
    a = bt["assumptions"]
    vs = bt["model_vs"]
    vc = bt.get("model_vs_capped") or {}
    rv = _rob(rob)
    spikes = bt.get("spike_sensitivity") or {}
    cap = str(int(config.SPIKE_CAPS[len(config.SPIKE_CAPS) // 2]))
    capped = {s: (spikes.get(s) or {}).get(cap, {}) for s in ORDER}
    passed = bt.get("verdict", {}).get("passed", False)
    be = (bt.get("break_even_slippage_eur_mwh") or {}).get("model")
    ls = (bt.get("long_short") or {}).get("model") or {}
    wb = next((v for k, v in spikes.get("model", {}).items() if k.startswith("without_best_")), None)
    L = [f"Out of sample {tp['from']} to {tp['to']} ({tp['days']} delivery days), walk-forward with monthly refit, "
         f"{_fmt(a['size_mw'], 0)} MW per traded quarter hour, costs {_fmt(a['fee_eur_mwh_per_leg'], 2)} €/MWh per leg "
         f"plus {_fmt(a['slippage_eur_mwh'], 1)} €/MWh slippage against the ID-AEP. As of {bt['generated_at'][:10]}.", "",
         "| Metric | Model |", "|---|---:|",
         f"| Net PnL | {_fmt(m['net_eur'], 0, True)} € |",
         f"| Net per traded MWh | {_fmt(m['eur_per_mwh'], 2, True)} € |",
         f"| Traded volume | {_fmt(m['mwh'])} MWh |",
         f"| t-stat of daily PnL (Newey-West) | {_fmt(m['t_daily_hac'], 2)} |",
         f"| Sharpe p.a. (daily PnL) | {_fmt(m['sharpe_daily_ann'], 2)} |",
         f"| Max drawdown | {_fmt(m['max_drawdown_eur'], 0)} € |"]
    if be is not None:
        L.append(f"| Break-even slippage against the ID-AEP | {_fmt(be, 1)} €/MWh |")
    if capped["model"].get("net_eur") is not None:
        L.append(f"| Net PnL, spread capped at ±{cap} €/MWh | {_fmt(capped['model']['net_eur'], 0, True)} € "
                 f"(t {_fmt(capped['model'].get('t_daily_hac'), 2)}) |")
    won = [f"\"{LABEL[b]}\" (t {_fmt(v['t_hac'], 2)})" for b, v in vs.items() if (v.get("t_hac") or 0) > 2]
    lost = [f"\"{LABEL[b]}\" (t {_fmt(v['t_hac'], 2)})" for b, v in vs.items() if not (v.get("t_hac") or 0) > 2]
    L += ["", "**Criterion fixed in advance** (daily PnL beats every baseline with HAC t > 2): "
          + ("**met**." if passed else "**not met**.")
          + (f" Significantly better than {', '.join(won)};" if won else "")
          + (f" not significant against {', '.join(lost)}." if lost else "")]
    notes = []
    al = st.get("always_long")
    if al and capped.get("always_long", {}).get("net_eur") is not None:
        notes.append(f"\"Always long\" makes {_fmt(al['net_eur'], 0, True)} € uncapped and "
                     f"{_fmt(capped['always_long']['net_eur'], 0, True)} € with the spread capped at ±{cap} €/MWh: mostly "
                     f"spike premium. With capped spreads the model is ahead, but not significantly "
                     f"(t {_fmt((vc.get('always_long') or {}).get('t_hac'), 2)}).")
    nw = rv.get("no_weather")
    if nw:
        notes.append(f"The edge comes from the NWP features: without them {_fmt(nw['net_eur'], 0, True)} € "
                     f"(t {_fmt(nw['t_daily_hac'], 2)}).")
    if ls and wb is not None:
        notes.append(f"Asymmetric and concentrated: long {_fmt(ls['long_net_eur'], 0, True)} €, short "
                     f"{_fmt(ls['short_net_eur'], 0, True)} €; without the 10 best days {_fmt(wb, 0, True)} €.")
    L += [""] + [f"- {n}" for n in notes]
    L += ["", "**Assessment:** " + ("Edge significant against all baselines." if passed else
                                    "A measurable but weak edge, statistically not separable from simple baselines "
                                    "and dependent on execution quality against the index."), "",
          f"![Cumulative net PnL, model vs. baselines]({image})", "",
          *([f"Dashed line: first live signal ({live_start}). From there the black line is the live record "
             "(actual signals, `live/ledger.csv`), drawn from the backtest's level on that day; all other lines "
             "are the backtest.", ""] if live_start else []),
          f"| Strategy | Net € | €/MWh | t (HAC) | Max DD € | Net €, spread capped ±{cap} |",
          "|---|---:|---:|---:|---:|---:|"]
    for s in ORDER:
        v = st.get(s)
        if v:
            name = f"**{LABEL[s]}**" if s == "model" else LABEL[s]
            L.append(f"| {name} | {_fmt(v['net_eur'], 0, True)} | {_fmt(v['eur_per_mwh'], 2, True)} | "
                     f"{_fmt(v['t_daily_hac'], 2)} | {_fmt(v['max_drawdown_eur'], 0)} | "
                     f"{_fmt(capped.get(s, {}).get('net_eur'), 0, True)} |")
    keys = [("main", "**Main model**"),
            ("with_load", "with DA load forecast as a feature"), ("no_weather", "without NWP features"),
            ("archive_only", "NWP only at the vintage of the previous-runs archive"),
            ("fixed_2", "fixed threshold 2 €/MWh instead of selection"), ("start_december", "test start December 2025")]
    rows = [(label, rv[k]) for k, label in keys if k in rv]
    single = [r for k, r in rv.items() if k.startswith("single_")]
    if rows:
        L += ["", "**Robustness** (excerpt; same splits, same costs):", "",
              "| Variant | Net € | t (HAC) |", "|---|---:|---:|"]
        L += [f"| {label} | {_fmt(r['net_eur'], 0, True)} | {_fmt(r['t_daily_hac'], 2)} |" for label, r in rows]
        if single:
            n = [r["net_eur"] for r in single]
            t = [r["t_daily_hac"] for r in single if r["t_daily_hac"] is not None]
            L.append(f"| Single fit instead of seed mean (seeds 0–4) | {_fmt(min(n), 0, True)} to {_fmt(max(n), 0, True)} | "
                     f"{_fmt(min(t), 2)} to {_fmt(max(t), 2)} |")
        L.append(f"\nAll {len(rv)} variants, cost sensitivity, long/short, monthly figures, ex-post regression and "
                 "data check: [reports/REPORT.md](reports/REPORT.md).")
    cc = ((ex or {}).get("all_capped") or {}).get("coef", {})
    parts = [(lbl, cc[k]) for k, lbl in (("err_solar", "solar"), ("err_wind_on", "wind onshore"),
                                         ("err_wind_off", "wind offshore")) if k in cc]
    if parts:
        L += ["", "**Ex post:** 1 GW of positive forecast error (actual minus TSO day-ahead forecast) moves the spread by "
              + ", ".join(f"{_fmt(c['eur_mwh_per_gw'], 1, True)} €/MWh for {lbl} (t {_fmt(c['t'], 1)})" for lbl, c in parts)
              + f" (spread capped at ±{_fmt(ex.get('capped_eur_mwh'), 0)} €/MWh, Newey-West)."]
    return "\n".join(L) + "\n"


def update_section(path: Path, name: str, body: str) -> bool:
    """Replace the text between <!-- name:START --> and <!-- name:END --> in a file."""
    if not path.is_file():
        return False
    text = path.read_text()
    pat = re.compile(rf"(<!-- {name}:START -->)(.*?)(<!-- {name}:END -->)", re.S)
    if not pat.search(text):
        return False
    new = pat.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", text)
    if new != text:
        path.write_text(new)
    return True


def run(readme: bool = True, title_note: str = "") -> str:
    rep = Path(config.REPORTS_DIR)
    bt = json.loads((rep / "backtest.json").read_text())
    ex_path = rep / "explain.json"
    ex = json.loads(ex_path.read_text()) if ex_path.is_file() else None
    rob_path = rep / "robustness.json"
    rob = json.loads(rob_path.read_text()) if rob_path.is_file() else None
    chk_path = rep / "checks.json"
    chk = json.loads(chk_path.read_text()) if chk_path.is_file() else None
    live = live_daily()
    chart(pd.read_parquet(rep / "backtest.parquet"), rep / "pnl.png", title_note, live=live)
    (rep / "REPORT.md").write_text("# Backtest report\n\nEvery number in detail. The short version is in the "
                                   "[README](../README.md).\n\n" + markdown(bt, ex, image="pnl.png", rob=rob, chk=chk))
    body = readme_markdown(bt, ex, rob, image=f"{rep.as_posix()}/pnl.png",
                           live_start=str(live.index.min().date()) if len(live) else None)
    if readme:
        update_section(Path(config.README), "RESULTS", body)
    LOG.info("report written to %s", rep / "REPORT.md")
    return body
