import pandas as pd
import pytest

import closed_window as c


def p(**k):
    base = dict(ocf=[10, 10, 10, 20.0], capex=[5, 5, 10, 20.0], fin=[1, 1, 1, 1.0], buybacks=[0, 0, 0, 2.0], dividends=[1, 1, 1, 1.0], liquid=[0, 0, 0, 40.0], due=[0, 0, 0, 8.0])
    return pd.DataFrame({**base, **k}, index=pd.period_range("2026Q1", periods=4, freq="Q").to_timestamp("Q"))


def test_central_case_by_hand():
    r = c.fund(p(), **c.CENTRAL)          # 50 + 30 - 8 - 4 = 68 against 80
    assert (r["own_money"], r["spending"], r["at_risk"]) == (68, 80, 12) and r["covered"] == pytest.approx(0.85)
    assert r["raised"] == 4 + 4 + 2


def test_the_other_settings_do_what_they_say():
    assert c.fund(p(), "last 2", "latest", 0.25, 0.0)["own_money"] == 60 + 30 - 8 - 4
    assert c.fund(p(), "last 4", "last 4", 0.25, 0.0)["spending"] == 40
    assert c.fund(p(), "last 4", "latest", 0.0, 1.0)["own_money"] == 50 + 40 - 4


def test_own_money_is_never_negative_and_missing_inputs_give_no_answer():
    assert c.fund(p(ocf=[-50.0] * 4), **c.CENTRAL)["covered"] == 0
    assert c.fund(p(due=[0, 0, 0, None]), **c.CENTRAL) is None and c.fund(p()[1:], **c.CENTRAL) is None


def test_there_are_24_variants_and_the_central_one_is_among_them():
    assert len(c.GRID) == 24 and c.CENTRAL in c.GRID
