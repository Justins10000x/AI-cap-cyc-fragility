import pandas as pd
import pytest

import closed_window as cw
import telecom2000 as t


def test_same_formula_as_the_closed_window_central_case():
    p = pd.DataFrame(dict(ocf=[10.0] * 4, capex=20.0, fin=0.0, buybacks=0.0, dividends=1.0, liquid=40.0, due=8.0))
    a = cw.fund(p, "last 4", "last 4", 0.25, 0.0)["covered"]
    assert a == pytest.approx(t.cover(40, 80, 40, 8, 4)) and t.cover(-100, 80, 40, 8, 4) == 0


def test_rank_counts_pairs():
    x = pd.DataFrame(dict(failed=["yes", "yes", "no", "no"], c=[0.1, 0.5, 0.5, 0.9]))
    assert t.rank(x, "c") == (3.5, 4)


def test_the_fixed_list_is_whole():
    assert len(pd.read_csv("reported/telecom_2000.csv")) == 15
