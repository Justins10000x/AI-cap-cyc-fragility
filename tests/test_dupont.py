"""Data-free tests for src/dupont.py."""
import numpy as np
import pandas as pd

import dupont as du


def test_identity_and_exact_log_split():
    idx = pd.date_range("2023-03-31", periods=12, freq="QE")
    rev = pd.Series(np.linspace(100, 200, 12), index=idx)
    oi = rev * np.linspace(.20, .30, 12)
    k = pd.Series(np.linspace(100, 600, 12), index=idx)
    p = du.panel(oi, rev, k).dropna(subset=["return_on_capital"])
    assert np.allclose(p.return_on_capital, p.op_income_4q / p.capital_avg)      # margin x turnover
    s = du.split(p.iloc[0], p.iloc[-1])
    assert np.isclose(s["from_margin"] + s["from_turnover"], np.log(s["roc_end"] / s["roc_start"]))
    assert s["from_margin"] > 0 and s["from_turnover"] < 0                         # margin up, capital outran revenue


def test_revenue_pools_tags():
    def F(start, end, val, filed): return dict(start=start, end=end, val=val, filed=filed)
    f = {"Revenues": {"units": {"USD": [F("2024-01-01", "2024-03-31", 10, "2024-05-01")]}},
         "RevenueFromContractWithCustomerExcludingAssessedTax":
             {"units": {"USD": [F("2024-04-01", "2024-06-30", 12, "2024-08-01")]}}}
    r = du.revenue(f)
    assert list(r.values) == [10, 12]
