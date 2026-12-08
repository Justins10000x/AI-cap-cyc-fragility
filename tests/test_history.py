"""Data-free tests for src/history.py (event detection, scoring, the circular-shift null)."""
import numpy as np
import pandas as pd

import history as h


def test_capex_events_need_a_year_of_growth_first():
    idx = pd.date_range("2000-01-01", periods=20, freq="QS")
    v = np.r_[np.linspace(100, 160, 12), np.linspace(150, 120, 8)]       # grows, then falls
    ev = h.capex_events(pd.Series(v, index=idx))
    assert len(ev) == 1 and ev[0] == pd.Timestamp("2003-06-30")           # Q2 2003, dated to its last month


def test_equity_events_reset_after_recovery():
    # peak 100 -> 60 (bear), recovers 50% off the low to 90, new peak 120 -> 80 (second bear)
    px = pd.Series(np.r_[np.linspace(50, 100, 10), np.linspace(100, 60, 10), np.linspace(60, 120, 10),
                         np.linspace(120, 80, 10)], index=pd.date_range("2000-01-31", periods=40, freq="ME"))
    ev = h.equity_events(px)
    assert len(ev) == 2


def test_score_counts_hits_late_missed_and_false():
    idx = pd.date_range("1990-01-31", periods=240, freq="ME")
    sig = pd.Series(0.0, index=idx)
    sig.iloc[60:63] = 1          # 1995-01: 12 months before event A  -> hit, lead 12
    sig.iloc[150:152] = 1        # 2002-07: no event near             -> false alarm
    events = [idx[72], idx[200]]  # 1996-01 (A), 2006-09 (B: nothing before or after -> missed)
    r = h.score(sig, events)
    assert (r["hits"], r["late"], r["missed"], r["false_alarms"], r["episodes"]) == (1, 0, 1, 1, 2)
    assert r["median_lead"] == 12


def test_fast_scorer_matches_slow_scorer_on_random_signals():
    rng = np.random.default_rng(3)
    idx = pd.date_range("1986-01-31", periods=480, freq="ME")
    events = list(idx[[60, 170, 260, 400]])
    for _ in range(30):
        v = (rng.random(480) < 0.15).astype(float)
        v = pd.Series(np.convolve(v, np.ones(4), "same") > 0, index=idx).astype(float)   # persistent spells
        r = h.score(v, events)
        st = h._starts_idx(v.values.astype(int), h.GAP)
        per = idx.to_period("M")
        pos = np.array([(e.to_period("M") - per[0]).n for e in events])
        ev_in = np.array([(e.to_period("M") - per[0]).n for e in events if idx[0] + pd.DateOffset(months=24) <= e])
        f, hits = h._fast_skill(v.values.astype(int), pos, ev_in)
        assert hits == r["hits"] and np.isclose(f, h.skill(r), equal_nan=True)


def test_null_rejects_for_a_signal_that_always_warns_ahead():
    rng = np.random.default_rng(5)
    idx = pd.date_range("1986-01-31", periods=480, freq="ME")
    v = pd.Series((np.convolve(rng.random(480) < .05, np.ones(6), "same") > 0).astype(float), index=idx)
    events = list(idx[[100, 220, 340]])
    lead = pd.Series(0.0, index=idx)
    for e in (100, 220, 340):
        lead.iloc[e - 8:e] = 1                                         # always warns 8 months ahead, never falsely
    assert h.null_test(lead, events, n=400)["p_skill"] < 0.05


def test_window_bounds_use_month_arithmetic():
    # DateOffset(months=18) from 30 Apr 2001 gives 30 Oct 2002, which would miss an event dated
    # 31 Oct 2002 that is exactly 18 months later (R003 harness, 9 Dec 2026)
    import pandas as pd
    assert h.mshift(pd.Timestamp("2001-04-30"), 18) == pd.Timestamp("2002-10-31")
    assert h.mshift(pd.Timestamp("1998-02-28"), 24) == pd.Timestamp("2000-02-29")
    assert h.mshift(pd.Timestamp("2000-03-31"), -1) == pd.Timestamp("2000-02-29")
