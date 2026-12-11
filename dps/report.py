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


def chart(results: pd.DataFrame, out: Path, title_note: str = "") -> None:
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
        ax.plot(cum.index, cum.to_numpy(), color=COLOR[s], linewidth=2.0, label=LABEL[s],
                zorder=3 if s == "model" else 2)
        if s == "model":
            ax.annotate(f"{LABEL[s]}  {_fmt(cum.iloc[-1], 1, signed=True)} k€", (cum.index[-1], cum.iloc[-1]),
                        xytext=(6, 0), textcoords="offset points", va="center", fontsize=8.5, color=INK)
    ax.axhline(0, color=INK2, linewidth=0.8)
    ax.set_ylabel("Cumulative net PnL, k€", color=INK2, fontsize=9)
    ax.set_title(f"Backtest: model vs. baselines{title_note}", loc="left", color=INK, fontsize=11)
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


def track_chart(bt_daily: pd.Series, ledger: pd.DataFrame, out: Path, live_start, bt: dict | None = None,
                title: str = "Model: backtest, then live") -> dict:
    """One time axis: the backtest's cumulative PnL up to the day before the live start, then the
    live record from the ledger. The two halves keep their own numbers; the line only continues so
    the timeline reads in one piece. Returns the numbers printed on the chart."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.dates
    import matplotlib.pyplot as plt
    from . import metrics
    live_start = pd.Timestamp(live_start)
    b = bt_daily.copy()
    b.index = pd.to_datetime(b.index.astype(str))
    b = b[b.index < live_start]
    counted = ledger[~ledger["late"].astype(bool)] if len(ledger) else ledger
    lv = (counted.assign(day=pd.to_datetime(counted["day"].astype(str))).groupby("day")["net_eur"].sum()
          if len(counted) else pd.Series(dtype="float64"))
    if len(lv):
        lv = lv.reindex(pd.date_range(live_start, lv.index.max(), freq="D"), fill_value=0.0)
    b_cum = b.cumsum() / 1000
    base = float(b_cum.iloc[-1]) if len(b_cum) else 0.0
    l_cum = base + lv.cumsum() / 1000
    nums = {"backtest_net": float(b.sum()), "backtest_t": (bt or {}).get("strategies", {}).get("model", {}).get("t_daily_hac"),
            "backtest_from": str(b.index.min().date()) if len(b) else None,
            "backtest_to": str(b.index.max().date()) if len(b) else None,
            "live_net": float(counted["net_eur"].sum()) if len(counted) else 0.0,
            "live_days": int(len(counted)),
            "live_t": metrics.hac_t(counted["net_eur"].to_numpy(dtype="float64")) if len(counted) > 2 else None,
            "live_to": str(lv.index.max().date()) if len(lv) else None}
    if len(counted):
        dd = counted.set_index(counted["day"].astype(str))["net_eur"]
        nums.update(best_day=str(dd.idxmax()), best_net=float(dd.max()), live_without_best=float(dd.sum() - dd.max()))

    fig, ax = plt.subplots(figsize=(9, 4.8), facecolor=SURFACE, constrained_layout=True)
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8.5)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    t_b = f", t {_fmt(nums['backtest_t'], 2)}" if nums["backtest_t"] is not None else ""
    if len(b_cum):
        ax.axvspan(b_cum.index.min(), live_start, color="#efeeea", zorder=0)
        ax.plot(b_cum.index, b_cum.to_numpy(), color="#8fb3e3", linewidth=2.0, zorder=2,
                label=f"Backtest (hypothetical), {b_cum.index.min():%-d %b} – {b_cum.index.max():%-d %b %Y}: "
                      f"{_fmt(nums['backtest_net'] / 1000, 1, True)} k€{t_b}")
    if len(l_cum):
        t_l = f", t {_fmt(nums['live_t'], 2)}" if nums["live_t"] is not None else ""
        best = (f"; without {pd.Timestamp(nums['best_day']):%-d %b}: {_fmt(nums['live_without_best'] / 1000, 1, True)} k€"
                if "best_day" in nums else "")
        x = [live_start - pd.Timedelta(days=1), *l_cum.index]
        ax.plot(x, [base, *l_cum.to_numpy()], color=COLOR["model"], linewidth=2.2, zorder=3,
                label=f"Live since {live_start:%-d %b %Y}: {_fmt(nums['live_net'] / 1000, 1, True)} k€ in "
                      f"{nums['live_days']} days{t_l}{best}")
    ax.axvline(live_start, color=INK2, linewidth=0.9, linestyle="--", zorder=1)
    ax.axhline(0, color=INK2, linewidth=0.8)
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %y"))
    leg = ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    for t in leg.get_texts():
        t.set_color(INK)
    ax.set_ylabel("Cumulative net PnL, k€", color=INK2, fontsize=9)
    ax.set_title(title, loc="left", color=INK, fontsize=11)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150, facecolor=SURFACE)
    plt.close(fig)
    return nums


def track(out: Path | None = None) -> dict:
    """Redraw reports/track.png from reports/daily.csv (frozen backtest) and live/ledger.csv."""
    rep = Path(config.REPORTS_DIR)
    daily = pd.read_csv(rep / "daily.csv", index_col="day")["model"]
    lp = Path(config.LIVE_DIR) / "ledger.csv"
    ledger = pd.read_csv(lp, dtype={"day": str}) if lp.is_file() else pd.DataFrame(columns=["day", "late", "net_eur"])
    bt = json.loads((rep / "backtest.json").read_text())
    return track_chart(daily, ledger, out or rep / "track.png", config.LIVE_START, bt)


def _best_day(bt: dict, s: str = "model") -> dict | None:
    """{"day", "net_eur"} of the strategy's best test day, if the backtest recorded it."""
    return ((bt.get("spike_sensitivity") or {}).get(s) or {}).get("best_day")


def _spike_caps(row: dict) -> list[str]:
    return [k for k in row if k.isdigit()]


def _vs_line(bt: dict) -> str:
    """Model minus each baseline in daily PnL, and the criterion fixed in advance."""
    vs = bt["model_vs"]
    passed = bt.get("verdict", {}).get("passed", all((v.get("t_hac") or 0) > 2 for v in vs.values()))
    parts = ", ".join(f"{LABEL[b].lower()} t {_fmt(v['t_hac'], 2)}" for b, v in vs.items())
    return (f"Model minus baseline, daily PnL (Newey-West): {parts}. Criterion fixed in advance, "
            f"beat every baseline with t > 2: **{'met' if passed else 'not met'}**.")


def _strategy_table(bt: dict, cap: str) -> list[str]:
    st = bt["strategies"]
    spikes = bt.get("spike_sensitivity") or {}
    L = [f"| Strategy | Net PnL € | € per MWh | t-stat | Sharpe | Max drawdown € | Net PnL €, spread capped ±{cap} |",
         "|---|---:|---:|---:|---:|---:|---:|"]
    for s in ORDER:
        v = st.get(s)
        if not v:
            continue
        name = f"**{LABEL[s]}**" if s == "model" else LABEL[s]
        c = ((spikes.get(s) or {}).get(cap) or {}).get("net_eur")
        L.append(f"| {name} | {_fmt(v['net_eur'], 0, True)} | {_fmt(v['eur_per_mwh'], 2, True)} | "
                 f"{_fmt(v['t_daily_hac'], 2)} | {_fmt(v['sharpe_daily_ann'], 2)} | {_fmt(v['max_drawdown_eur'], 0)} | "
                 f"{_fmt(c, 0, True)} |")
    return L


def _concentration(bt: dict) -> str:
    sp = (bt.get("spike_sensitivity") or {}).get("model", {})
    wb = next((v for k, v in sp.items() if k.startswith("without_best_")), None)
    n = next((k.split("_")[2] for k in sp if k.startswith("without_best_")), "10")
    best = _best_day(bt)
    if wb is None:
        return ""
    s = f"Without the {n} best days {_fmt(wb, 0, True)} € remain"
    if best:
        s = f"The best day ({best['day']}) alone brings {_fmt(best['net_eur'], 0, True)} €; w" + s[1:]
    return s + "."


def _setup_line(bt: dict) -> str:
    tp, a = bt["test_period"], bt["assumptions"]
    return (f"{tp['from']} to {tp['to']}, {tp['days']} delivery days. Walk-forward: the model is refit at the "
            f"start of every month on what was known then and trades that month. {_fmt(a['size_mw'], 0)} MW per "
            f"traded quarter hour, costs {_fmt(a['fee_eur_mwh_per_leg'], 2)} €/MWh per leg plus "
            f"{_fmt(a['slippage_eur_mwh'], 1)} €/MWh slippage against the ID-AEP.")


def markdown(bt: dict, ex: dict | None, image: str = "reports/pnl.png", rob: dict | None = None,
             chk: dict | None = None) -> str:
    from . import checks, robustness
    a = bt["assumptions"]
    cap = str(int(config.SPIKE_CAPS[len(config.SPIKE_CAPS) // 2]))
    L = [_setup_line(bt) + f" If the ID-AEP is missing, {_fmt(a['missing_exit_penalty_eur_mwh'], 0)} €/MWh "
         "are booked as a loss.", "",
         f"![PnL]({image})", "", *_strategy_table(bt, cap), "", _vs_line(bt), ""]
    conc = _concentration(bt)
    if conc:
        L += [conc, ""]
    be = bt.get("break_even_slippage_eur_mwh") or {}
    slips = list(next(iter(bt["slippage_sensitivity"].values())).keys())
    L += ["## Costs", "",
          "Net PnL in € by slippage against the ID-AEP (€/MWh). Break-even: the slippage at which the profit is gone.", "",
          "| Strategy | " + " | ".join(_fmt(float(k), 1) for k in slips) + " | Break-even €/MWh |",
          "|---|" + "---:|" * len(slips) + "---:|"]
    for s in ORDER:
        row = bt["slippage_sensitivity"].get(s)
        if row:
            b = be.get(s)
            L.append(f"| {LABEL[s]} | " + " | ".join(_fmt(row[k], 0, True) for k in slips)
                     + f" | {_fmt(b, 1) if b is not None and b > 0 else '–'} |")
    sp = bt.get("spike_sensitivity")
    if sp:
        caps = _spike_caps(next(iter(sp.values())))
        L += ["", "## Price spikes", "",
              "Net PnL in € if the spread were capped at ±X €/MWh (t in brackets). What disappears under the cap "
              "came from a few spikes.", "",
              "| Strategy | uncapped | " + " | ".join(f"±{c}" for c in caps) + " |",
              "|---|---:|" + "---:|" * len(caps)]
        for s in ORDER:
            row = sp.get(s)
            if row:
                L.append(f"| {LABEL[s]} | {_fmt(bt['strategies'][s]['net_eur'], 0, True)} | " + " | ".join(
                    f"{_fmt(row[c]['net_eur'], 0, True)} ({_fmt(row[c]['t_daily_hac'], 1)})" for c in caps) + " |")
    ls = (bt.get("long_short") or {}).get("model")
    L += ["", "## Months", "", "| Month | Net € | MWh | Threshold €/MWh |", "|---|---:|---:|---:|"]
    th = {m["month"]: m for m in bt["months"]}
    for mon, v in bt["model_monthly"].items():
        L.append(f"| {mon} | {_fmt(v['net_eur'], 0, True)} | {_fmt(v['mwh'])} | {_fmt(th.get(mon, {}).get('threshold'), 0)} |")
    if ls:
        L += ["", f"Long side {_fmt(ls['long_net_eur'], 0, True)} € on {_fmt(ls['long_mwh'])} MWh, short side "
                  f"{_fmt(ls['short_net_eur'], 0, True)} € on {_fmt(ls['short_mwh'])} MWh."]
    L += ["", "## Sensitivity", "",
          "The same walk-forward with one thing changed. Other seeds show how much the result moves from "
          "estimation noise alone.", "", robustness.markdown(rob),
          "## What moves the spread (ex post)", "",
          "Regression of the spread on the TSO day-ahead forecast errors (actual minus forecast). Not used by the "
          "model; it shows what the model is trying to anticipate.", "",
          explain.markdown(ex) if ex else "_missing_",
          "## Weather data timestamps", "",
          "The lookahead test checks that the code respects every `available_at`. This checks the stamps "
          "themselves: archive values against complete model runs.", "",
          checks.markdown(chk)]
    prov = bt.get("provenance") or {}
    if prov:
        rev = ", ".join(prov.get("hf_revisions") or []) or "–"
        cc = str(prov.get("code_commit") or "–")
        cc = cc[:7] + ("+dirty" if cc.endswith("+dirty") else "")
        L += ["", f"<sub>Code {cc}, weather data {prov.get('hf_dataset')} @ {rev[:12] if rev != '–' else rev}.</sub>"]
    return "\n".join(L) + "\n"


def _rob(rob: dict | None) -> dict:
    return {r["key"]: r for r in (rob or {}).get("variants", [])}


def readme_markdown(bt: dict, ex: dict | None, rob: dict | None, image: str = "reports/pnl.png") -> str:
    """The README block. Every statement is derived from the numbers."""
    cap = str(int(config.SPIKE_CAPS[len(config.SPIKE_CAPS) // 2]))
    L = [_setup_line(bt), "", f"![Cumulative net PnL, backtest]({image})", "", *_strategy_table(bt, cap), "",
         "t-stat and Sharpe from daily PnL. " + _vs_line(bt)]
    notes = [n for n in (_concentration(bt),) if n]
    capped = ((bt.get("spike_sensitivity") or {}).get("model") or {}).get(cap) or {}
    if capped.get("net_eur") is not None:
        notes.append(f"With the spread capped at ±{cap} €/MWh, so that single spikes can't decide it, the model "
                     f"makes {_fmt(capped['net_eur'], 0, True)} € (t {_fmt(capped.get('t_daily_hac'), 2)}).")
    nw = _rob(rob).get("no_weather")
    if nw:
        notes.append(f"Without the weather features: {_fmt(nw['net_eur'], 0, True)} €.")
    if notes:
        L += ["", " ".join(notes)]
    L += ["", "Costs, price spikes, months, sensitivity and data checks: [reports/REPORT.md](reports/REPORT.md)."]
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
    chart(pd.read_parquet(rep / "backtest.parquet"), rep / "pnl.png", title_note)
    (rep / "REPORT.md").write_text("# Backtest report (hypothetical)\n\n" + markdown(bt, ex, image="pnl.png", rob=rob, chk=chk))
    body = readme_markdown(bt, ex, rob, image=f"{rep.as_posix()}/pnl.png")
    if readme:
        update_section(Path(config.README), "RESULTS", body)
    LOG.info("report written to %s", rep / "REPORT.md")
    return body
