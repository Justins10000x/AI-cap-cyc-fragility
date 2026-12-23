import pandas as pd
import pytest

import window_forward as w


def test_rent_starts_slowly():
    assert w.new_rent(150, 15, 2.5) == (pytest.approx(10 / 5 / 2), 10)
    assert w.new_rent(120, 12, 0.25)[0] == pytest.approx(5)              # never more than half the first year's rent


def test_ceiling_by_hand():
    p = pd.DataFrame(dict(ocf=[10.0] * 4 + [15.0] * 4, capex=[5.0] * 7 + [10.0], dividends=1.0, liquid=40.0, due=8.0))
    r = w.ahead(p, 2.0, 0.5)                                             # flow 60 x 1.25 = 75
    assert r["growth_last_year"] == pytest.approx(0.5) and r["steady"] == pytest.approx(75 - 4 - 2) and r["ceiling"] == pytest.approx(75 + 30 - 8 - 4 - 2)


def test_a_fall_in_cash_flow_counts_in_full():
    p = pd.DataFrame(dict(ocf=[20.0] * 4 + [10.0] * 4, capex=5.0, dividends=0.0, liquid=0.0, due=0.0))
    assert w.ahead(p, 0.0, 0.0)["ceiling"] == pytest.approx(20)
