"""src/base_rates.py on synthetic data (no French files needed)."""
import numpy as np
import pandas as pd
import pytest

import base_rates as br

TEXT = """This file was created using the 202609 CRSP database.

  Average Value Weighted Returns -- Monthly
,A    ,B
192607,   1.00, -99.99
192608,   2.00,   3.00

  Annual
,A    ,B
  1926,   3.00,   3.00

  Number of Firms in Portfolios
,A    ,B
192607,   12,   5
192608,   12,   6
"""


def test_parse_french_reads_monthly_sections_and_missing_values():
    s = br.parse_french(TEXT)
    r = s["Average Value Weighted Returns -- Monthly"]
    assert list(r.columns) == ["A", "B"] and np.isnan(r.loc[pd.Period("1926-07", "M"), "B"])
    assert r.loc[pd.Period("1926-08", "M"), "A"] == 2.0
    assert s["Number of Firms in Portfolios"].loc[pd.Period("1926-08", "M"), "B"] == 6
    assert "Annual" not in s                       # annual rows (YYYY) are skipped


def _panel(path):
    """One industry X with a given monthly return path; market flat."""
    idx = pd.period_range("1990-01", periods=len(path), freq="M")
    ret = pd.DataFrame({"X": path}, index=idx)
    nf = pd.DataFrame({"X": 20}, index=idx)
    mkt = pd.Series(0.0, index=idx)
    return br.runup_table(ret, nf, mkt)


def test_runup_episode_and_crash_follow_the_paper():
    # 40 flat months, then +4% a month for 24 months (2-year +156%), then -5% a month for 30
    path = [0.0] * 40 + [0.04] * 24 + [-0.05] * 30
    t = _panel(path)
    E = br.episodes(t, "1990-01", "2000-12")
    assert len(E) == 1                              # later qualifying months are the same episode
    first = t[t.runup].month.min()
    assert E.month.iloc[0] == first and E.crash.iloc[0] == 1     # 0.95^24 = -71%: a crash
    # the 5-year condition: with only 24 strong months after 36 flat ones, 5-year raw must reach 100%
    assert (t[t.runup].raw_5y >= 1.0).all()


def test_baseline_uses_unconditional_rate_without_a_runup():
    path = [0.01, -0.01] * 80
    t = _panel(path)
    E = br.episodes(t, "1990-01", "2003-12")
    b = br.baseline(t, E, "X")
    assert not b["runup"] and b["probability"] == pytest.approx(0.0)
