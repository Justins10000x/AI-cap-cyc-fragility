import pandas as pd
import pytest
import question_base_rates as q


def test_succession():
    assert q.succession([True, False, True]) == (2, 3, pytest.approx(3 / 5))


def test_place_in_range():
    assert q.position(52.3, 52.3, 54.3) == pytest.approx(0)
    assert q.position(54.3, 52.3, 54.3) == pytest.approx(1)


def test_drawdown_uses_the_running_high_inside_the_window():
    s = pd.Series([100.0, 50.0, 60.0, 80.0, 61.0])
    assert q.drawdown_windows(s, 2, 0.25) == [True, False, False, False]
    assert q.drawdown_windows(s, 3, 0.23) == [True, False, True]


def test_tsmc_history_is_complete_and_guidance_matches_the_months():
    m = pd.read_csv("reported/tsmc_monthly_revenue.csv", index_col="month")["revenue_ntd_m"]
    assert m.index.is_unique and len(m) == 83
    g = pd.read_csv("reported/tsmc_guidance.csv", index_col="quarter").dropna(subset=["actual_usd_bn"])
    for quarter, r in g.iterrows():      # months in NT$ over the stated rate give the reported US dollars
        y, k = quarter[:4], int(quarter[5])
        total = sum(m[f"{y}-{3 * k - i:02d}"] for i in range(3))
        assert total / r.actual_fx / 1000 == pytest.approx(r.actual_usd_bn, abs=0.02), quarter


def test_a_higher_bar_never_has_a_higher_base_rate():
    m = pd.read_csv("reported/tsmc_monthly_revenue.csv", index_col="month")["revenue_ntd_m"]
    g = pd.read_csv("reported/tsmc_guidance.csv", index_col="quarter")
    t = q.tsmc([("a", 561907, True), ("b", 620000, False), ("c", 650000, False)], m, g, 32.7)
    assert t.base_rate.is_monotonic_decreasing and t.other_rate.is_monotonic_decreasing
