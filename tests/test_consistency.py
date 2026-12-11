"""Published text follows the numbers."""
import pandas as pd

from dps import config, live, report


def test_numbers_in_english_format():
    assert report._fmt(156016.0, 0, True) == "+156,016"
    assert report._fmt(4.04, 2, True) == "+4.04"
    assert report._fmt(-66416.0) == "-66,416"
    assert report._fmt(None) == "–"


def test_live_block_shows_the_result_without_the_best_day():
    ledger = pd.DataFrame({"day": ["2026-12-05", "2026-12-06", "2026-12-07"], "late": [False] * 3,
                           "generated_at": ["2026-12-04T10:17:00Z"] * 3, "qh_traded": [40, 40, 95],
                           "mwh": [100.0, 100.0, 237.5], "net_eur": [-1000.0, 3000.0, 207152.0]})
    md = live.live_markdown(ledger, [])
    assert "Without the best day (2026-12-07, +207,152 €): +2,000 €." in md


def _bt(t_long: float, best: dict | None = None) -> dict:
    strat = {"net_eur": 100.0, "eur_per_mwh": 1.0, "mwh": 100.0, "t_daily_hac": 1.0, "sharpe_daily_ann": 1.0,
             "max_drawdown_eur": -10.0}
    spikes = {"top10_qh_net_eur": 5.0, "without_best_10_days_eur": 1.0, "200": {"net_eur": 50.0, "t_daily_hac": 1.0}}
    if best:
        spikes["best_day"] = best
    return {"strategies": {"model": strat, "always_long": dict(strat, net_eur=80.0)},
            "test_period": {"from": "2026-01-01", "to": "2026-01-31", "days": 31},
            "assumptions": {"size_mw": 10, "fee_eur_mwh_per_leg": 0.25, "slippage_eur_mwh": 1.0},
            "model_vs": {"always_long": {"t_hac": t_long}},
            "spike_sensitivity": {"model": spikes, "always_long": {"200": {"net_eur": 10.0, "t_daily_hac": 0.1}}},
            "generated_at": "2026-02-01T00:00:00"}


def test_criterion_follows_the_t_stat():
    assert "t > 2: **not met**" in report.readme_markdown(_bt(1.2), None, None)
    assert "t > 2: **met**" in report.readme_markdown(_bt(2.5), None, None)


def test_readme_names_the_best_day_when_known():
    md = report.readme_markdown(_bt(1.0, {"day": "2026-01-07", "net_eur": 70.0}), None, None)
    assert "The best day (2026-01-07) alone brings +70 €; without the 10 best days +1 € remain." in md
    assert "best day (" not in report.readme_markdown(_bt(1.0), None, None)


def test_backtest_never_runs_into_the_live_period(monkeypatch):
    from dps import backtest
    monkeypatch.setattr(config, "HF_REVISION", None)     # restored after the test
    start, end = backtest.frozen_window()
    assert start == config.START and end <= config.LIVE_START
    assert config.HF_REVISION == config.BACKTEST_HF_REVISION


def test_track_chart_keeps_backtest_and_live_apart(tmp_path):
    days = pd.date_range("2026-09-01", "2026-10-15", freq="D").strftime("%Y-%m-%d")
    bt_daily = pd.Series(100.0, index=days)                      # backtest also runs past the live start
    ledger = pd.DataFrame({"day": ["2026-10-10", "2026-10-11", "2026-10-12"], "late": [False, True, False],
                           "net_eur": [50.0, 999.0, 5000.0]})
    nums = report.track_chart(bt_daily, ledger, tmp_path / "track.png", "2026-10-10")
    assert (tmp_path / "track.png").stat().st_size > 10_000
    assert nums["backtest_to"] == "2026-10-09" and nums["backtest_net"] == 100.0 * 39
    assert nums["live_net"] == 5050.0 and nums["live_days"] == 2              # the late day never counts
    assert nums["best_day"] == "2026-10-12" and nums["live_without_best"] == 50.0
