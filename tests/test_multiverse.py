"""src/multiverse.py helpers (synthetic data only)."""
import numpy as np
import pandas as pd
import pytest

import multiverse as mv


def test_grid_sizes_match_the_audit_choice_sets():
    assert len(mv.grid(mv.CHOICES["returns"])) == 12
    assert len(mv.grid(mv.CHOICES["contagion"])) == 162
    assert len(mv.grid(mv.CHOICES["dd"])) == 12
    assert len(mv.grid(mv.CHOICES["history"])) == 72
    for k in ("contagion", "dd", "history"):
        assert mv.CURRENT[k] in mv.grid(mv.CHOICES[k])          # the published choice is one of the specs


def test_summarize_percentile_counts_ties_half():
    s = mv.summarize([1, 2, 3, 4], 4)
    assert s["percentile"] == pytest.approx(87.5) and not s["in_middle_half"]
    s = mv.summarize([1, 2, 2, 3], 2)
    assert s["percentile"] == pytest.approx(50.0) and s["in_middle_half"] and s["median"] == 2


def test_returns_spec_lags_capital_by_quarters():
    q = pd.PeriodIndex([f"2024Q{i}" for i in range(1, 5)] + [f"2025Q{i}" for i in range(1, 5)], freq="Q")
    rows = []
    for co in range(5):
        for i, p in enumerate(q):
            rows.append(dict(quarter=p, op_income_4q=10.0 * i, capital=100.0 * i * i, rou=1.0, company=co))
    P = pd.DataFrame(rows)
    x = mv.returns_spec(P, window=4, lag=0, capital="ppe_incl_finance_leases")
    # last quarter: (5*70 - 5*30) / (5*4900 - 5*900)
    assert x.iloc[-1] == pytest.approx(200 / 20000)
    y = mv.returns_spec(P, window=4, lag=2, capital="ppe_incl_finance_leases")
    assert y.iloc[-1] == pytest.approx(200 / (5 * 2500 - 5 * 100))


def test_lag_signals_shifts_by_publication_lag_and_rebuilds_any3():
    idx = pd.date_range("2000-01-31", periods=6, freq="ME")
    S = pd.DataFrame({c: [0, 0, 1, 1, 1, 1] for c in mv.BASE}, index=idx).astype(float)
    S["any3"] = 0.0
    L = mv.lag_signals(S)
    assert L.credit.iloc[2] == 1                       # no lag for credit spreads
    assert L.orders_core.iloc[2] == 0 and L.orders_core.iloc[3] == 1
    assert L.earnings_squeeze.iloc[3] == 0 and L.earnings_squeeze.iloc[4] == 1
    assert L.any3.iloc[3] == 1                          # credit, orders_*, supplier, capex_decel on by month 4
