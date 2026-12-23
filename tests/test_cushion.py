import pandas as pd
import pytest

import cushion as c


def test_by_hand_and_a_company_without_dividends():
    i = pd.period_range("2025Q1", periods=4, freq="Q").to_timestamp("Q")
    a = pd.DataFrame(dict(ocf=10.0, capex=[5.0, 5, 5, 15], dividends=1.0, liquid=7.0), index=i)
    b = pd.DataFrame(dict(ocf=5.0, capex=5.0, dividends=float("nan"), liquid=3.0), index=i)
    t = c.series(dict(a=a, b=b)).iloc[-1]
    assert t.over_year == pytest.approx((40 - 4 + 20) / 50) and t.over_pace == pytest.approx(56 / 80) and t.liquid_bn == 10


def test_agrees_with_the_audits_own_reader():
    t = pd.read_csv("results/cushion.csv").set_index("quarter")          # audit/funding/a033_output.txt, section 5
    for q, y, p in (("2023Q4", 2.30, 1.97), ("2024Q4", 1.85, 1.46), ("2025Q4", 1.44, 1.14), ("2026Q3", 1.03, 0.78)):
        assert t.over_year[q] == pytest.approx(y, abs=0.011) and t.over_pace[q] == pytest.approx(p, abs=0.011), q
