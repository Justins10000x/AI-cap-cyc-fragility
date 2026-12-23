import numpy as np
import pandas as pd
import pytest

import history as h
import history_v2 as v


def months(n, start="2000-01-01"):
    return pd.date_range(start, periods=n, freq="MS")


def test_a_first_print_counts_only_once_it_is_out():
    i = months(16)
    f = pd.DataFrame(dict(v=[100.0] * 13 + [50, 50, 50], rel=[t + pd.DateOffset(months=2) for t in i]), index=i)
    s = v.as_first_known(f, v.below_year_ago, pd.date_range("2001-03-31", "2001-07-31", freq="ME"))
    assert s.isna().tolist() == [True, True, False, False, False]           # the 15th month, March 2001, came out on 1 May
    assert s["2001-05-31"] == 1.0


def test_below_year_ago_needs_fifteen_months_in_a_row():
    x = pd.Series([10.0] * 12 + [9, 9, 9], index=months(15))
    assert v.below_year_ago(x) == 1.0 and v.below_year_ago(x[::-1].sort_index() * 0 + 1) == 0.0
    assert np.isnan(v.below_year_ago(x.drop(x.index[5])))


def test_squeeze_wants_profits_down_and_investment_up():
    q = pd.date_range("2000-01-01", periods=5, freq="QS")
    assert v.squeeze(pd.Series([5.0, 5, 5, 5, 4], q), pd.Series([1.0, 1, 1, 1, 2], q)) == 1.0
    assert v.squeeze(pd.Series([5.0, 5, 5, 5, 4], q), pd.Series([2.0, 1, 1, 1, 1], q)) == 0.0


def test_calibrated_p_matches_the_audits_definition():
    r = np.random.default_rng(1)
    for _ in range(5):
        c = np.round(r.normal(size=200), 1)
        def published(at):
            far = np.roll(c, -at)[24:len(c) - 24]
            return (np.sum(far >= c[at] - 1e-12) + 1) / (len(far) + 1)
        p = np.array([published(k) for k in range(len(c))])
        assert v.calibrated(c)[0] == pytest.approx(np.mean(p <= p[0] + 1e-12)) and v.calibrated(c)[1] == pytest.approx(np.mean(p <= p.min() + 1e-12))


def test_a_planted_light_gets_the_best_p_and_a_random_one_does_not():
    i = pd.date_range("1986-01-31", periods=480, freq="ME")
    ev = [i[k] for k in (60, 130, 220, 290, 370, 440)]
    s = pd.Series(0.0, index=i)
    for e in ev:
        k = i.get_loc(e); s.iloc[k - 12:k - 6] = 1
    r = v.pair(s, ev, published=False)
    assert r["skill"] == 1.0 and r["p_calibrated"] == r["p_best"]
    assert v.pair(s.shift(-30).fillna(0), ev, published=False)["p_calibrated"] > r["p_calibrated"]


def test_hot_but_safe_needs_four_hot_quarters_and_no_downturn():
    q = pd.date_range("2000-01-01", periods=40, freq="QS")
    x = pd.Series(100.0, index=q)
    for k in range(4, 40):
        x.iloc[k] = x.iloc[k - 4] * 1.2
    z = v.hot_but_safe(x, [])
    assert z["2001-10-31"] == 1 and z["2001-07-31"] == 0        # the fourth hot quarter is 2001 Q4
    assert v.hot_but_safe(x, [pd.Timestamp("2003-06-30")])["2002-05-31"] == 0
    assert z.index[-1] <= h.mshift(h.to_monthly_q(x).index[-1], -24)


def test_the_misnamed_file_is_never_read():
    assert not any("alfred_ipe.json" in f for fs in v.FIRST.values() for f in fs)
    assert len([1 for s in v.FAMILY for e in ("capex", "supplier", "equity") if (s, e) not in v.COUPLED]) == 28


def test_a_vintage_is_the_series_as_it_stood_that_day():
    d = pd.DataFrame([dict(date=t, v=100.0, a=t + pd.DateOffset(months=1), b=pd.Timestamp("2001-06-10")) for t in months(16)]
                     + [dict(date=t, v=(200.0 if t < pd.Timestamp("2000-04-01") else 100.0), a=pd.Timestamp("2001-06-11"), b=pd.Timestamp("2200-01-01")) for t in months(16)])
    s = v.as_vintage(d, v.below_year_ago, pd.date_range("2001-05-31", "2001-06-30", freq="ME"))
    assert s.tolist() == [0.0, 1.0]                                # the revision of 11 June doubled early 2000


def test_first_prints_can_miss_what_people_saw():
    """The year-ago figure is revised up before the comparison: people see a fall, first prints don't."""
    i = months(15)
    out = pd.Timestamp("2001-04-10")
    first = pd.DataFrame(dict(v=[100.0] * 12 + [105] * 3, rel=[out] * 15), index=i)
    seen = pd.DataFrame(dict(date=i, v=[120.0] * 12 + [105] * 3, a=out, b=pd.Timestamp("2200-01-01")))
    t = pd.DatetimeIndex(["2001-04-30"])
    assert v.as_first_known(first, v.below_year_ago, t).iloc[0] == 0 and v.as_vintage(seen, v.below_year_ago, t).iloc[0] == 1
