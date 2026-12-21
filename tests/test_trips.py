"""src/trips.py (R024 item 1): the trips log and its checks."""
import trips


def test_the_real_log_covers_every_light_in_stress():
    assert trips.check() == []
    rows = {r["light"]: r for r in trips.read()}
    assert rows["T5"]["cause"] == "policy" and "canceled" in rows["T5"]["quote"]     # R024 acceptance item 2


def test_check_catches_missing_rows_and_bad_causes(tmp_path):
    (tmp_path / "reported").mkdir(); (tmp_path / "results").mkdir()
    (tmp_path / "reported" / "trips.csv").write_text(",".join(trips.COLUMNS) + "\n2026-12-03,M1,r,weather,q,c,research,x,research,y,\n")
    (tmp_path / "results" / "watchlist_status.csv").write_text("code,status\nM1,TRIPPED\nT5,TRIPPED\nT2,clear\n")
    errs = " ".join(trips.check(str(tmp_path)))
    assert "cause must be" in errs and "T5 reads TRIPPED" in errs and "checked by the chat that recorded it" in errs
    assert "T2" not in errs
