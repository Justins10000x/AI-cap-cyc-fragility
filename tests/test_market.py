"""Data-free tests for src/market.py."""
import numpy as np
import pandas as pd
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
