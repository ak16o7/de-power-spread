"""End to end on synthetic worlds: the pipeline finds a planted signal, invents none in
noise, never trains on labels it could not have known, and live settles like the backtest."""
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from dps import backtest, explain, live, report, store, trading
from dps.util import issue_time


def test_finds_planted_signal(planted):
    root, start, end = planted
    out = backtest.run(start, end)
    m = out["strategies"]["model"]
    assert m["net_eur"] > 0 and m["t_daily_hac"] > 2
    for b, v in out["model_vs"].items():
        assert v["t_hac"] > 2, f"model should beat {b}"


def test_invents_nothing_in_noise(noise):
    root, start, end = noise
    out = backtest.run(start, end)
    t = out["strategies"]["model"]["t_daily_hac"]
    assert t is None or t < 2


def test_no_label_from_after_the_decision(planted):
    root, start, end = planted
    out = backtest.run(start, end)
    assert out["months"]
    for m in out["months"]:
        first = date.fromisoformat(m["first_test_day"])
        assert date.fromisoformat(m["train_last_day"]) <= first - timedelta(days=3)


def test_explain_recovers_negative_wind_effect(planted):
    root, start, end = planted
    res = explain.run(start, end)
    c = res["all"]["coef"]
    assert c["err_wind_on"]["eur_mwh_per_gw"] < 0 and c["err_wind_on"]["t"] < -2
    assert "nan" not in explain.markdown(res)


def test_report_renders(planted):
    root, start, end = planted
    explain.run(start, end)
    backtest.run(start, end)
    (root / "README.md").write_text("x\n<!-- RESULTS:START -->\n<!-- RESULTS:END -->\n")
    body = report.run()
    assert (Path(root) / "reports" / "pnl.png").stat().st_size > 10_000
    assert "Model" in body and "nan" not in body.lower()
    assert "Model" in (root / "README.md").read_text()


def test_live_signal_window_and_settlement(planted, monkeypatch):
    root, start, end = planted
    day = end - timedelta(days=5)
    issue = issue_time(day)
    monkeypatch.setenv("DPS_NOW", (issue - pd.Timedelta(minutes=30)).isoformat())
    assert live.signal(day)["status"] == "too early"
    monkeypatch.setenv("DPS_NOW", (issue + pd.Timedelta(minutes=55)).isoformat())
    assert live.signal(day)["status"] == "too late"
    monkeypatch.setenv("DPS_NOW", (issue - pd.Timedelta(minutes=5)).isoformat())
    assert live.signal(day)["status"] == "too early"      # 10:55: before the window
    monkeypatch.setenv("DPS_NOW", (issue + pd.Timedelta(minutes=15)).isoformat())
    res = live.signal(day)
    assert res["status"] == "written" and not res["late"]
    assert res["as_of"] == issue.isoformat()               # run at 11:15, data as of 11:00
    assert live.signal(day)["status"] == "exists"
    sig = pd.read_csv(root / "signals" / f"{day}.csv")
    assert set(sig["side"].unique()) <= {-1, 0, 1}
    # settle after the ID-AEP is out: same numbers as the shared PnL function
    monkeypatch.setenv("DPS_NOW", f"{day + timedelta(days=3)}T12:00:00+00:00")
    (root / "README.md").write_text("x\n<!-- LIVE:START -->\n<!-- LIVE:END -->\n")
    out = live.settle()
    idx = pd.DatetimeIndex(pd.to_datetime(sig["ts_utc"], utc=True))
    expect = trading.pnl(sig["side"], store.read("da").set_index("ts")["da"].reindex(idx),
                         store.read("id_aep").set_index("ts")["id_aep"].reindex(idx))["net"].sum()
    assert out["net_eur"] == pytest.approx(round(expect, 2), abs=0.01)
    assert str(day) in (root / "README.md").read_text()
    meta = json.loads((root / "signals" / f"{day}.json").read_text())
    assert meta["gate_closure"] > meta["generated_at"]


def test_live_uses_the_backtest_procedure(planted, monkeypatch):
    """Same data, same day, decision at 11:00: the live signal must equal the backtest's positions."""
    root, start, end = planted
    backtest.run(start, end)
    res = pd.read_parquet(root / "reports" / "backtest.parquet")
    day = end - timedelta(days=9)
    bt = res[(res["strategy"] == "model") & (res["day"] == str(day))].set_index("ts")["side"]
    assert len(bt) and (bt != 0).any()
    monkeypatch.setattr("dps.config.SIGNALS_DIR", str(root / "signals_proc"))
    monkeypatch.setenv("DPS_NOW", (issue_time(day) + pd.Timedelta(minutes=15)).isoformat())
    out = live.signal(day)
    assert out["status"] == "written"
    sig = pd.read_csv(root / "signals_proc" / f"{day}.csv")
    live_side = pd.Series(sig["side"].to_numpy(dtype=float), index=pd.to_datetime(sig["ts_utc"], utc=True))
    assert (live_side.to_numpy() == bt.reindex(live_side.index).to_numpy()).all()


def test_live_freezes_one_model_per_month(planted, monkeypatch, tmp_path):
    """The month's first signal fits and stores the model; later signals of the month load
    it (no refit), and still equal the backtest; a new month fits a new one; a changed
    scikit-learn forces a visible refit."""
    root, start, end = planted
    backtest.run(start, end)
    res = pd.read_parquet(root / "reports" / "backtest.parquet")
    monkeypatch.setattr("dps.config.SIGNALS_DIR", str(tmp_path / "signals"))
    monkeypatch.setattr("dps.config.LIVE_DIR", str(tmp_path / "live"))
    fits = []
    real_fit = live.fit_for_day
    monkeypatch.setattr("dps.live.fit_for_day", lambda *a, **k: fits.append(a[2]) or real_fit(*a, **k))
    d1, d2 = end - timedelta(days=14), end - timedelta(days=9)
    assert d1.month == d2.month
    first_of_month = d1.replace(day=1)

    def run(day):
        monkeypatch.setenv("DPS_NOW", (issue_time(day) + pd.Timedelta(minutes=15)).isoformat())
        out = live.signal(day)
        assert out["status"] == "written"
        sig = pd.read_csv(tmp_path / "signals" / f"{day}.csv")
        bt = res[(res["strategy"] == "model") & (res["day"] == str(day))].set_index("ts")["side"]
        idx = pd.to_datetime(sig["ts_utc"], utc=True)
        assert (sig["side"].to_numpy(dtype=float) == bt.reindex(idx).to_numpy()).all()
        return out

    o1 = run(d1)
    assert fits == [d1] and o1["model"]["loaded"] is False
    pkl, js = live.model_paths(d1)
    info = json.loads(js.read_text())
    assert pkl.is_file() and info["trained_for_day"] == str(d1)
    assert info["train_cutoff"] == issue_time(first_of_month).isoformat()
    o2 = run(d2)
    assert fits == [d1] and o2["model"]["loaded"] is True               # loaded, not refit
    assert o2["threshold_eur_mwh"] == o1["threshold_eur_mwh"] and o2["model"]["trained_for_day"] == str(d1)
    prev = first_of_month - timedelta(days=3)                          # the month before: its own model
    run(prev)
    assert fits == [d1, prev] and live.model_paths(prev)[0].is_file()
    info["sklearn"] = "0.0"                                            # e.g. a runner with another version
    js.write_text(json.dumps(info))
    d3 = d2 + timedelta(days=1)
    o3 = run(d3)
    assert fits[-1] == d3 and o3["model"]["refit_reason"].startswith("scikit-learn 0.0 ->")
    assert json.loads(js.read_text())["refit_reason"].startswith("scikit-learn 0.0 ->")


def test_signal_finished_after_the_window_is_not_counted(planted, monkeypatch):
    root, start, end = planted
    day = end - timedelta(days=6)
    issue = issue_time(day)
    monkeypatch.setattr("dps.config.SIGNALS_DIR", str(root / "signals_late"))
    monkeypatch.setattr("dps.config.LIVE_DIR", str(root / "live_late"))
    clock = iter([issue + pd.Timedelta(minutes=45)] * 2 + [issue + pd.Timedelta(minutes=55)] * 50)
    monkeypatch.setattr("dps.live.now", lambda: next(clock))
    out = live.signal(day)
    assert out["status"] == "written" and out["late"]
    monkeypatch.setattr("dps.live.now", lambda: pd.Timestamp(f"{day + timedelta(days=3)}T12:00:00", tz="UTC"))
    (root / "README.md").write_text("x\n<!-- LIVE:START -->\n<!-- LIVE:END -->\n")
    settled = live.settle()
    assert settled["settled_days"] == 0 and settled["net_eur"] == 0.0
    assert "not counted" in (root / "live_late" / "SUMMARY.md").read_text()


def test_status_gate(planted, monkeypatch):
    root, start, end = planted
    day = end - timedelta(days=4)
    issue = issue_time(day)
    monkeypatch.setattr("dps.config.SIGNALS_DIR", str(root / "signals_status"))
    for minutes, expect in ((-30, "too early"), (-10, "too early"), (9, "too early"), (11, "due"), (49, "due"),
                            (51, "too late")):
        monkeypatch.setenv("DPS_NOW", (issue + pd.Timedelta(minutes=minutes)).isoformat())
        assert live.status(day)["status"] == expect, minutes


def test_days_without_signal_are_listed():
    first = date(2026, 10, 10)
    have = [first, date(2026, 10, 12)]
    before = pd.Timestamp("2026-10-12T09:00:00Z")      # 11:00 CEST, window for 13.10 still open
    after = pd.Timestamp("2026-10-12T10:00:00Z")       # 12:00 CEST, window for 13.10 closed
    assert live.missing_days(have, before) == ["2026-10-11"]
    assert live.missing_days(have, after) == ["2026-10-11", "2026-10-13"]
    assert live.missing_days([], after) == []
    md = live.live_markdown(pd.DataFrame(columns=["day", "late", "net_eur", "mwh"]), [], ["2026-10-11"])
    assert "No signal" in md and "2026-10-11" in md


def test_a_blocked_day_is_recorded_with_its_reason(planted, monkeypatch, tmp_path):
    """When the data check blocks a signal, the record says why, with the date it means."""
    root, start, end = planted
    monkeypatch.setattr("dps.config.SIGNALS_DIR", str(tmp_path / "signals"))
    monkeypatch.setattr("dps.config.LIVE_DIR", str(tmp_path / "live"))
    day = end - timedelta(days=5)
    monkeypatch.setenv("DPS_NOW", (issue_time(day) + pd.Timedelta(minutes=15)).isoformat())
    monkeypatch.setattr(live, "data_problem", lambda t: "no known spread history (ID-AEP of D-3 missing)")
    out = live.signal(day)
    d3 = str(day - timedelta(days=3))
    assert out["status"] == f"not traded: no known spread history (ID-AEP of {d3} missing)"
    assert not (tmp_path / "signals" / f"{day}.csv").exists()
    assert live.blocked_reasons() == {str(day): f"no known spread history (ID-AEP of {d3} missing)"}
    note = live.no_signal_note(["2026-10-11", str(day)], live.blocked_reasons())
    assert note == (f"No signal on 2026-10-11: no run completed in the signal window. No signal on {day}: blocked "
                    f"by the data check at the decision time, no known spread history (ID-AEP of {d3} missing).")


def test_robustness_main_row_equals_backtest(planted):
    from dps import robustness
    root, start, end = planted
    bt = backtest.run(start, end)
    rob = robustness.run(start, end, only=["main", "fixed_2", "no_weather"])
    rows = {r["key"]: r for r in rob["variants"]}
    assert rows["main"]["net_eur"] == bt["strategies"]["model"]["net_eur"]
    assert rows["main"]["t_daily_hac"] == bt["strategies"]["model"]["t_daily_hac"]
    assert rows["no_weather"]["net_eur"] < rows["main"]["net_eur"]   # the planted signal lives in the weather
    md = robustness.markdown(rob)
    assert "main model" in md and "without weather" in md and "nan" not in md.lower()


def test_weather_gaps_note_missing_runs():
    cet = pd.Timestamp("2026-12-01T10:00:00Z")      # 11:00 CET
    cest = pd.Timestamp("2026-07-01T09:00:00Z")     # 11:00 CEST
    for t in (cet, cest):
        day = t.normalize()
        assert live.expected_run("icon_eu", t) == day + pd.Timedelta(hours=3)
        assert live.expected_run("ecmwf_ifs", t) == day
    ok = {"icon_eu": pd.Timestamp("2026-12-01T06:00Z"), "ecmwf_ifs": pd.Timestamp("2026-12-01T00:00Z")}
    assert live.weather_gaps(cet, ok) == []
    gaps = live.weather_gaps(cet, {"icon_eu": pd.Timestamp("2026-11-30T21:00Z"), "ecmwf_ifs": None})
    assert gaps == ["icon_eu: run 01 Dec 03 UTC missing, newest 30 Nov 21 UTC",
                    "ecmwf_ifs: run 01 Dec 00 UTC missing, newest none"]
    md = live.live_markdown(pd.DataFrame(columns=["day", "late", "net_eur", "mwh"]), [], [], {"2026-12-02": gaps[0]})
    assert "Weather run missing" in md and "2026-12-02" in md


def test_backtest_ends_the_day_before_the_live_start(planted, monkeypatch):
    """No day that was traded live is simulated again; the baselines continue past it for the chart,
    and the live record continues the model line."""
    from dps import config, features, panel
    root, start, end = planted
    live_start = end - timedelta(days=20)
    monkeypatch.setattr(config, "LIVE_START", live_start)
    out = backtest.run(start, end)
    assert out["test_period"]["to"] == str(live_start - timedelta(days=1))
    assert out["live_start"] == str(live_start)
    res = pd.read_parquet(root / "reports" / "backtest.parquet")
    assert res["day"].max() == str(live_start - timedelta(days=1))
    after = pd.read_parquet(root / "reports" / backtest.AFTER_FILE)
    assert after["day"].min() == str(live_start) and set(after["strategy"]) == set(backtest.baselines.BASELINES)
    # the baselines after the live start come from prices alone, with the same spread history
    p = panel.build(start - timedelta(days=backtest.HISTORY_DAYS), end)
    full = features.build(p, live_start, live_start + timedelta(days=3))
    alone = features.spread_history(p, live_start, live_start + timedelta(days=3))
    for c in ("sp_slot_mean14", "sp_slot_mean28", "sp_slot_last", "sp_mean7", "sp_absmean7"):
        assert np.allclose(full[c].to_numpy(dtype=float), alone[c].to_numpy(dtype=float), equal_nan=True)
    # chart and README with a live record
    led = pd.DataFrame({"day": [str(live_start + timedelta(days=i)) for i in range(10)], "late": False,
                        "net_eur": np.linspace(-500, 900, 10), "mwh": 100.0})
    (root / "live").mkdir(exist_ok=True)
    led.to_csv(root / "live" / "ledger.csv", index=False)
    (root / "README.md").write_text("x\n<!-- RESULTS:START -->\n<!-- RESULTS:END -->\n")
    body = report.run()
    assert "up to the day before the first live signal" in body and f"first live signal ({live_start})" in body
    assert (root / "reports" / "pnl.png").stat().st_size > 10_000
    (root / "live" / "ledger.csv").unlink()
    (root / "reports" / backtest.AFTER_FILE).unlink()


def test_parity_recomputes_live_signals(planted, monkeypatch, tmp_path):
    """The weekly check rebuilds a live signal with the backtest functions and finds it identical;
    a changed position is caught."""
    from dps import config, parity
    root, start, end = planted
    monkeypatch.setattr(config, "SIGNALS_DIR", str(tmp_path / "signals"))
    monkeypatch.setattr(config, "LIVE_DIR", str(tmp_path / "live"))
    monkeypatch.setattr(config, "REPORTS_DIR", str(tmp_path / "reports"))
    d1, d2 = end - timedelta(days=12), end - timedelta(days=11)
    monkeypatch.setattr(config, "PARITY_START", d2)
    for d in (d1, d2):
        monkeypatch.setenv("DPS_NOW", (issue_time(d) + pd.Timedelta(minutes=15)).isoformat())
        assert live.signal(d)["status"] == "written"
    monkeypatch.setenv("DPS_NOW", f"{d2}T12:00:00+00:00")
    res = parity.run()
    assert res["identical"] and [r["delivery_day"] for r in res["rows"]] == [str(d2)]   # d1: before PARITY_START
    assert res["rows"][0]["positions_differing"] == 0 and res["rows"][0]["max_forecast_diff_eur_mwh"] == 0
    csv = tmp_path / "signals" / f"{d2}.csv"
    sig = pd.read_csv(csv)
    sig.loc[0, "side"] = 1 if sig.loc[0, "side"] != 1 else -1
    sig.to_csv(csv, index=False)
    res = parity.run()
    assert not res["identical"] and res["rows"][0]["positions_differing"] == 1
