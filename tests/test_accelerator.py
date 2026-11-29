"""Data-free tests for src/accelerator.py."""
import numpy as np
import pandas as pd

import accelerator as ac


def test_nvidia_fiscal_quarters_map_to_calendar():
    s = pd.Series([1.0, 2, 3, 4], index=pd.to_datetime(["2026-01-25", "2026-04-26", "2026-07-26", "2026-10-26"]))
    assert [str(p) for p in ac.nvda_calendar(s).index] == ["2025Q4", "2026Q1", "2026Q2", "2026Q3"]


def test_ratio_and_lead_lag_sign():
    idx = pd.period_range("2018Q1", periods=40, freq="Q")
    rng = np.random.default_rng(1)
    g = np.exp(np.cumsum(rng.normal(0.03, 0.15, 42)))
    nvda = pd.Series(g[2:], index=idx)                 # Nvidia at t ...
    capex = pd.Series(2 * g[:-2], index=idx)           # ... equals half of capex two quarters LATER
    x = ac.ratio_panel(nvda, capex)
    ll = ac.lead_lag(x)
    assert ll.idxmax() == 2 and ll[2] > 0.99           # positive k = capex later than Nvidia


def test_implied_capex():
    assert ac.implied(741, 0.53) == 741 / 0.53
