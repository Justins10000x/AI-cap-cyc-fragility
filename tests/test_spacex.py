"""tests/test_spacex.py -- SpaceX on the tests fixed for the six (audit A063)"""
import json
import os
import sys

import pandas as pd
import pytest

sys.path.insert(0, "src")
import closed_window as cw
import fetch_data
import spacex as sx


def test_quarters_add_up_to_the_filed_nine_months():
    v = sx.read()
    nine = ("2026Q1", "2026Q2", "2026Q3")
    assert sum(v["operating_cash_flow", q] for q in nine) == pytest.approx(13.097) and sum(v["capital_spending", q] for q in nine) == pytest.approx(48.069)


def test_it_gets_the_same_rule_as_the_six():
    v = sx.read(); t = sx.lines(v).set_index("line")
    own = 2.665 + 13.097 + .75 * 89.855 - 2.698
    r = t.loc["the rule for the six: September quarter x 4"]
    assert r.own_money == pytest.approx(own) and r.covered == pytest.approx(own / (4 * 19.593))
    assert len(sx.grid(v)) == len(cw.GRID)


def test_months_and_rent():
    assert sx.months(30, 10, 20) == 9 and sx.months(30, 20, 10) == float("inf")
    left = 100.0
    for _ in range(sx.TERM):
        left = left * (1 + sx.RATE) - sx.rent(100.0)
    assert left == pytest.approx(0, abs=1e-9)


def test_spacex_is_downloaded_but_is_not_one_of_the_five():
    assert "0001181412" in fetch_data.SEC_FILES["spcx_companyfacts.json"] and "spcx" not in fetch_data.HYPERSCALERS and "spcx" not in cw.LABEL


def test_check_compares_by_hand_with_the_companys_file(tmp_path):
    q = [("2025-10-01", "2025-12-31", 2.7), ("2026-01-01", "2026-03-31", 1.047), ("2026-04-01", "2026-06-30", 2.419), ("2026-07-01", "2026-09-30", 9.631)]
    pts = [dict(start=a, end=b, val=x * 1e9, filed="2026-10-22", form="10-Q", accn="a") for a, b, x in q]
    f = tmp_path / "f.json"
    f.write_text(json.dumps({"facts": {"us-gaap": {t: {"units": {"USD": pts}} for t in (cw.OCF_TAG, "PaymentsToAcquirePropertyPlantAndEquipment")}}}))
    c = sx.check(sx.read(), str(f)).set_index(["item", "quarter"])
    assert c.gap["operating_cash_flow", "2026Q3"] == pytest.approx(0) and c.gap["operating_cash_flow", "2025Q4"] == pytest.approx(2.665 - 2.7)
