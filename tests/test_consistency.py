"""Published text must follow the numbers."""
import pandas as pd

from dps import live, report


def test_live_block_shows_the_result_without_the_best_day():
    ledger = pd.DataFrame({"day": ["2026-12-05", "2026-12-06", "2026-12-07"], "late": [False] * 3,
                           "generated_at": ["2026-12-04T10:17:00Z"] * 3, "qh_traded": [40, 40, 95],
                           "mwh": [100.0, 100.0, 237.5], "net_eur": [-1000.0, 3000.0, 207152.0]})
    md = live.live_markdown(ledger, [])
    assert "Ohne den besten Tag (2026-12-07, +207\u202f152 €): +2\u202f000 €." in md


def test_changes_note_follows_the_numbers():
    rob = {"variants": [{"key": "first_version", "net_eur": 193196.0}, {"key": "main", "net_eur": 156016.0},
                        {"key": "single_0", "net_eur": 138051.0}, {"key": "single_4", "net_eur": 35233.0}]}
    note = report._changes_note(rob)
    assert all(f"+{x}" in note for x in ("193\u202f196", "156\u202f016", "35\u202f233", "138\u202f051"))
    assert "nicht zu messen" in note
    assert report._changes_note(None) == ""
