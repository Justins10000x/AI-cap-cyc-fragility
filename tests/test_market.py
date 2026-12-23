"""Data-free tests for src/market.py."""
import numpy as np
import pandas as pd
import pytest
from scipy.stats import norm

import market as mk


def test_merton_solution_reproduces_equity_and_its_volatility():
    E, sE, F, r = 25.0, 0.97, 21.0, 0.04
    m = mk.merton(E, sE, F, r)
    V, sV = m["V"], m["sigma_V"]
    d1 = (np.log(V / F) + (r + sV ** 2 / 2)) / sV
    d2 = d1 - sV
    assert m["converged"]
    assert np.isclose(V * norm.cdf(d1) - F * np.exp(-r) * norm.cdf(d2), E, rtol=1e-6)   # equity = call on assets
    assert np.isclose(norm.cdf(d1) * sV * V, sE * E, rtol=1e-6)                          # volatility link
    assert np.isclose(m["pd"], norm.cdf(-m["dd"]))


def test_safer_firm_has_larger_distance():
    a = mk.merton(100, 0.25, 20, 0.04)["dd"]
    b = mk.merton(25, 0.97, 21, 0.04)["dd"]
    assert a > b > 0


def test_naive_dd_formula():
    n = mk.naive_dd(E=50, sigma_E=0.4, F=50, mu=0.1)
    sV = 0.5 * 0.4 + 0.5 * (0.05 + 0.25 * 0.4)
    assert np.isclose(n["dd"], (np.log(2) + 0.1 - sV ** 2 / 2) / sV)


def test_default_point_kmv():
    assert mk.default_point(6, 36) == 6 + 15


def test_absorption_ratio_one_factor_vs_independent():
    rng = np.random.default_rng(0)
    idx = pd.bdate_range("2020-01-01", periods=700)
    f = rng.normal(0, 0.02, (700, 1))
    coupled = pd.DataFrame(f + rng.normal(0, 0.004, (700, 10)), index=idx)
    indep = pd.DataFrame(rng.normal(0, 0.02, (700, 10)), index=idx)
    assert mk.absorption_ratio(coupled, k=2).iloc[-1] > 0.9
    assert mk.absorption_ratio(indep, k=2).iloc[-1] < 0.35          # ~2/10 for independent names


def test_breadth_ratio_vs_peak():
    idx = pd.bdate_range("2024-01-01", periods=300)
    rsp = pd.Series(np.r_[np.linspace(100, 120, 150), np.linspace(120, 110, 150)], index=idx)
    spy = pd.Series(100.0, index=idx)
    b = mk.breadth(rsp, spy)
    assert np.isclose(b.ratio_vs_peak.iloc[-1], 110 / 120 - 1)


def _facts(rows):
    return {t: {"units": {"USD": [dict(end=e, filed=f, form="10-Q", val=v) for e, f, v in r]}} for t, r in rows.items()}


def test_the_newest_filed_balance_sheet_is_used_and_no_older_debt_is_mixed_in():
    import market as mk
    f = _facts({"StockholdersEquity": [("2026-08-31", "2026-09-11", 1), ("2026-11-30", "2026-12-15", 2)],
                "LongTermNotesAndLoans": [("2026-08-31", "2026-09-11", 100.0), ("2026-11-30", "2026-12-15", 120.0)],
                "NotesPayableCurrent": [("2026-08-31", "2026-09-11", 7.0), ("2026-11-30", "2026-12-15", 9.0)],
                "DebtCurrent": [("2026-05-31", "2026-06-22", 5.0)]})
    assert str(mk.balance_date(f, "2026-12-14").date()) == "2026-08-31" and str(mk.balance_date(f, "2026-12-15").date()) == "2026-11-30"
    d = mk.balance_date(f, "2026-12-21")
    assert mk.debt_and_leases("orcl", f, d)[:2] == (129.0, 9.0)
    del f["NotesPayableCurrent"]
    with pytest.raises(ValueError, match="none of"):
        mk.debt_and_leases("orcl", f, d)                       # May's figure is not used in its place
