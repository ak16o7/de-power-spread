"""Published text must follow the numbers."""
import pandas as pd

from dps import live, report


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


def test_changes_note_follows_the_numbers():
    rob = {"variants": [{"key": "first_version", "net_eur": 193196.0}, {"key": "main", "net_eur": 156016.0},
                        {"key": "single_0", "net_eur": 138051.0}, {"key": "single_4", "net_eur": 35233.0}]}
    note = report._changes_note(rob)
    assert all(f"+{x}" in note for x in ("193,196", "156,016", "35,233", "138,051"))
    assert "can't be measured" in note
    assert report._changes_note(None) == ""


def _bt(t_capped_vs_long: float, best: dict | None = None) -> dict:
    strat = {"net_eur": 100.0, "eur_per_mwh": 1.0, "mwh": 100.0, "t_daily_hac": 1.0, "sharpe_daily_ann": 1.0,
             "max_drawdown_eur": -10.0}
    spikes = {"top10_qh_net_eur": 5.0, "without_best_10_days_eur": 1.0, "200": {"net_eur": 50.0, "t_daily_hac": 1.0}}
    if best:
        spikes["best_day"] = best
    return {"strategies": {"model": strat, "always_long": dict(strat, net_eur=80.0)},
            "test_period": {"from": "2026-01-01", "to": "2026-01-31", "days": 31},
            "assumptions": {"size_mw": 10, "fee_eur_mwh_per_leg": 0.25, "slippage_eur_mwh": 1.0},
            "model_vs": {"always_long": {"t_hac": 0.5}}, "model_vs_capped": {"always_long": {"t_hac": t_capped_vs_long}},
            "spike_sensitivity": {"model": spikes, "always_long": {"200": {"net_eur": 10.0, "t_daily_hac": 0.1}}},
            "long_short": {"model": {"long_net_eur": 90.0, "short_net_eur": 10.0}},
            "verdict": {"passed": False}, "generated_at": "2026-02-01T00:00:00"}


def test_readme_wording_follows_the_t_stat():
    assert "but not significantly (t 1.20)" in report.readme_markdown(_bt(1.2), None, None)
    assert "ahead, significantly (t 2.50)" in report.readme_markdown(_bt(2.5), None, None)


def test_readme_names_the_best_day_when_known():
    md = report.readme_markdown(_bt(1.0, {"day": "2026-01-07", "net_eur": 70.0}), None, None)
    assert "the best day alone (2026-01-07) +70 €" in md
    assert "best day alone" not in report.readme_markdown(_bt(1.0), None, None)
