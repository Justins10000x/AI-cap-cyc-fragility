import numpy as np
import pandas as pd
import pytest

import unpaid_bills as u


def q(v, start="2015Q1"):
    return pd.Series(np.array(v, float), index=pd.period_range(start, periods=len(v), freq="Q"))


def fact(rows):
    return {u.TAG: {"units": {"USD": [dict(start=s, end=e, val=v * 1e9, filed=f, accn=a) for s, e, v, f, a in rows]}}}


def test_a_pile_is_one_figure_a_day_as_first_reported():
    f = fact([("2025-04-01", "2025-06-30", 5, "2025-07-30", "a"), ("2025-01-01", "2025-06-30", 5, "2025-07-30", "a"), ("2025-01-01", "2025-06-30", 6, "2026-07-30", "b")])
    assert u.pile(f).to_dict() == {pd.Period("2025Q2"): 5.0}
    with pytest.raises(ValueError):
        u.pile(fact([("2025-04-01", "2025-06-30", 2, "2025-07-30", "a"), ("2025-01-01", "2025-06-30", 5, "2025-07-30", "a")]))


def test_a_pile_that_leads_spending_is_found_and_noise_is_not():
    r = np.random.default_rng(0); g = r.normal(0, .1, 60); c = q(100 * np.exp(np.cumsum(g)))
    lead = q(np.append(np.exp(5 * g[1:]), 1.0)) * c / 4                       # the pile knows the next quarter's growth
    rho, chance = u.shifted(u.pairs(lead, c)); assert rho > .4 and chance < .05
    rho, chance = u.shifted(u.pairs(q(np.exp(r.normal(0, .3, 60))) * c, c)); assert abs(rho) < .35 and chance > .05


def test_cuts_are_counted_once_with_the_pile_before_them():
    c = q([10] * 8 + [7, 7, 9, 9]); p = q([4] * 7 + [2, 2, 2, 2, 2])
    (t, y, g), = u.cuts(p, c); assert str(t) == "2017Q1" and y == pytest.approx(-.3) and g == pytest.approx([0, 0, 0, -.5, -.5])
