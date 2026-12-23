"""src/market_implied.py on a synthetic Black-Scholes chain (no market data needed)."""
import math
import os

import numpy as np
import pandas as pd
import pytest
from scipy.stats import norm

import market_implied as mi

S, R, T, VOL = 100.0, 0.04, 2.0, 0.40


def _bs(K, kind):
    d1 = (math.log(S / K) + (R + VOL ** 2 / 2) * T) / (VOL * math.sqrt(T))
    d2 = d1 - VOL * math.sqrt(T)
    if kind == "call":
        return S * norm.cdf(d1) - K * math.exp(-R * T) * norm.cdf(d2)
    return K * math.exp(-R * T) * norm.cdf(-d2) - S * norm.cdf(-d1)


def _chain(live=True):
    rows = []
    for K in np.arange(30, 205, 5.0):
        for kind in ("call", "put"):
            p = _bs(K, kind)
            rows.append(dict(strike=K, type=kind, expiration="2028-12-15",
                             bid=0.995 * p if live else 0.0, ask=1.005 * p if live else 0.0))
    return pd.DataFrame(rows)


def test_parity_recovers_discount_and_forward():
    D, F = mi.parity(mi.live(_chain()))
    assert D == pytest.approx(math.exp(-R * T), rel=1e-3)
    assert F == pytest.approx(S * math.exp(R * T), rel=1e-3)


def test_put_spread_gives_the_risk_neutral_probability():
    r = mi.prob_below(mi.live(_chain()), 62.5)             # brackets 60 and 65
    K = 62.5
    d2 = (math.log(S / K) + (R - VOL ** 2 / 2) * T) / (VOL * math.sqrt(T))
    assert r["prob"] == pytest.approx(norm.cdf(-d2), abs=0.01)


def test_stale_snapshot_is_refused(tmp_path):
    d = tmp_path / "options" / "2026-12-08"
    d.mkdir(parents=True)
    _chain(live=False).to_csv(d / "smh_options.csv", index=False)
    r = mi.fall_probability("SMH", 0.4, "2028-12-31", spot=100.0, data_dir=str(tmp_path))
    assert np.isnan(r["prob"]) and "stale" in r["note"]


def test_baseline_E_doubles_the_terminal_probability(tmp_path):
    d = tmp_path / "options" / "2026-12-11"
    d.mkdir(parents=True)
    _chain().to_csv(d / "smh_options.csv", index=False)
    pd.DataFrame({"Date": ["2026-12-11"], "Close": [S]}).to_csv(tmp_path / "smh_us_d.csv", index=False)
    r = mi.baseline_E(data_dir=str(tmp_path))
    assert r["baseline_E"] == pytest.approx(min(1, 2 * r["prob"])) and 0 < r["prob"] < 0.5


def test_smoothed_probability_is_right_and_shrugs_off_one_bad_quote():
    K = 62.5
    d2 = (math.log(S / K) + (R - VOL ** 2 / 2) * T) / (VOL * math.sqrt(T))
    c = mi.live(_chain())
    rows = [dict(strike=k, type="put", mid=_bs(k, "put")) for k in np.arange(50, 76, 2.5)]
    fine = pd.DataFrame(rows)
    assert mi.prob_below_smooth(fine, K, T) == pytest.approx(norm.cdf(-d2), abs=0.02)
    bad = fine.copy()
    bad.loc[bad.strike == 65, "mid"] -= 0.4                       # one stale quote just above K
    two_strike = lambda q: (q[q.strike == 65].mid.iloc[0] - q[q.strike == 62.5].mid.iloc[0]) / 2.5
    assert abs(two_strike(bad) - two_strike(fine)) > 0.15
    assert abs(mi.prob_below_smooth(bad, K, T) - mi.prob_below_smooth(fine, K, T)) < 0.03
    assert np.isnan(mi.prob_below_smooth(c, 25, T))               # nothing quoted below K
