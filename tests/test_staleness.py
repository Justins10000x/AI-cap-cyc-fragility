"""src/staleness.py (R028): as-of dates, allowed ages, the stale state and its effect on the update."""
import os
from datetime import date

import pandas as pd
import pytest

import blocks
import staleness as st


def test_period_ends():
    assert st.period_end("2026-11") == date(2026, 11, 30)
    assert st.period_end("2026-10-01", "month_start") == date(2026, 10, 31)
    assert st.period_end("2026-07-01", "quarter_start") == date(2026, 9, 30)
    assert st.period_end("2026-10-01", "quarter_start") == date(2026, 12, 31)
    assert st.last_complete_month(date(2026, 12, 4)) == date(2026, 11, 30)
    assert st.last_complete_month(date(2026, 1, 15)) == date(2025, 12, 31)


def test_newest_monthly_reading_is_current_until_its_successor_is_due():
    ins = {"T2": {"TSMC monthly revenue": (date(2026, 11, 30), "monthly_by_10th")}}
    assert st.assess(ins, date(2026, 12, 18))[1]["T2"] == ("2026-11-30", "ok")       # December's is due about 10 Jan
    assert st.assess(ins, date(2027, 1, 20))[1]["T2"][1] == "stale"


def test_an_old_file_reads_stale_and_a_newer_by_hand_reading_rescues_it(tmp_path):
    (tmp_path / "hy_spread.csv").write_text("observation_date,BAMLH0A0HYM2\n2026-11-20,3.4\n2026-12-04,3.55\n")
    stale = st.assess(st.inputs({}, str(tmp_path)), date(2026, 12, 18))[1]
    assert stale["T6b"] == ("2026-12-04", "stale") and stale["T6"][1] in ("stale", "missing")
    rescued = st.assess(st.inputs({"us_high_yield_spread_pct": date(2026, 12, 17)}, str(tmp_path)), date(2026, 12, 18))[1]
    assert rescued["T6b"] == ("2026-12-17", "ok")
    assert stale["T7"][1] == "missing"                       # no Nvidia facts file in this folder


def test_x4_reads_not_disclosed_when_microsoft_filed_a_later_quarter():
    ins = {"X4": {"Microsoft backlog ex OpenAI": (date(2026, 6, 30), "quarterly_filing")}}
    assert st.assess(ins, date(2026, 12, 18), date(2026, 9, 30))[1]["X4"][1] == "not disclosed"
    assert st.assess(ins, date(2026, 12, 18), date(2026, 6, 30))[1]["X4"][1] == "stale"


def test_annotate_keeps_the_computed_status_and_the_update_treats_stale_as_no_reading():
    df = pd.DataFrame({"code": ["T2", "H2", "X4"], "status": ["clear", "clear", "easing"]})
    out = st.annotate(df, {"T2": ("2026-11-30", "ok"), "H2": ("2026-10-31", "stale"), "X4": ("2026-06-30", "not disclosed")})
    assert list(out.status) == ["clear", "stale", "not disclosed"]
    assert list(out.status_if_current) == ["clear", "clear", "easing"] and out.as_of[0] == "2026-11-30"
    assert {"stale", "not disclosed"} <= blocks.NO_READING


def test_the_real_inputs_have_dates():
    rows, lights, ref = st.run()
    assert len(lights) >= 30 and all(r["allowed_days"] > 0 for r in rows)
    assert lights["T2"][0] >= "2026-11-30"


def test_a_part_month_is_as_old_as_the_day_it_was_read(tmp_path):
    p = tmp_path / "r.csv"
    p.write_text("indicator,date,value,unit,source,grade\ngpu,2026-12,3.7,x,\"site, month to date to 18 Dec\",g\ntsm,2026-11,1,x,release,g\n")
    r = st.reported(str(p))
    assert r == {"gpu": date(2026, 12, 18), "tsm": date(2026, 11, 30)}


def test_a_companys_allowed_age_is_its_own_gap_last_year_plus_a_week():
    age = lambda c: st.filing_age(os.path.join(st.DATA, f"{c}_companyfacts.json"))
    assert age("crwv") == 153 + 7 and age("msft") == 120 + 7          # audit A021's own counts of days
    assert st.filing_age("no_such_file.json") == 150


def test_a_future_date_raises_and_a_reading_after_the_snapshot_has_age_zero():
    ins = lambda d: {"T6a": {"x": (d, "by_hand_daily")}}
    with pytest.raises(ValueError, match="future"):
        st.assess(ins(date(2100, 1, 1)), date(2026, 12, 18))
    rows, _ = st.assess(ins(date(2026, 12, 20)), date(2026, 12, 18))
    assert rows[0]["age_days"] == 0 and rows[0]["state"] == "ok"
