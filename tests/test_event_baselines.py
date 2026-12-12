"""Tests for src/event_baselines.py: the R018 acceptance test's synthetic check, plus sessions,
filters and the snapshot rules."""
import os
from datetime import date, datetime

import numpy as np
import pandas as pd
import pytest
from scipy.stats import norm

import event_baselines as eb


def _chain(F=100.0, T=7 / 365, sigma=0.8, r=0.04, strikes=np.arange(60, 142.5, 2.5), rel_spread=0.05,
           expiration="2026-12-18"):
    """Quotes priced from a lognormal (Black-76), with a symmetric bid-ask around the true price."""
    D = np.exp(-r * T)
    rows = []
    for K in strikes:
        for typ in ("call", "put"):
            p = float(eb.black76(F, K, T, sigma, D, typ == "call"))
            h = max(0.01, rel_spread * p)
            rows.append(dict(strike=K, type=typ, bid=max(p - h, 0.0), ask=p + h, expiration=expiration))
    return pd.DataFrame(rows), D


def test_recovers_a_known_lognormal_within_one_point():
    # acceptance item 5: P(move <= -10%) within 1 percentage point
    T, sigma = 7 / 365, 0.8
    c, _ = _chain(T=T, sigma=sigma)
    d = eb.distribution(c, T)
    assert d["status"] == "ok" and d["atm_iv"] == pytest.approx(sigma, abs=0.01)
    v = sigma ** 2 * T
    p = eb.event_probabilities(d, v, 0.10)                  # no isolation: the whole window is the "event"
    exact_down = norm.cdf((np.log(0.9) + v / 2) / np.sqrt(v))
    exact_up = 1 - norm.cdf((np.log(1.1) + v / 2) / np.sqrt(v))
    assert abs(p["p_down"] - exact_down) < 0.01
    assert abs(p["p_abs"] - (exact_down + exact_up)) < 0.01


def test_isolates_the_event_day_within_one_point():
    # an event day with a 10% standard deviation plus three normal days at 40% a year
    v_e, dv, n = 0.10 ** 2, 0.40 ** 2 / 252, 3
    T = 4 / 365
    v = v_e + dv * n
    c, _ = _chain(T=T, sigma=np.sqrt(v / T))
    d = eb.distribution(c, T)
    p = eb.event_probabilities(d, d["v_total"] - dv * n, 0.10)
    exact = norm.cdf((np.log(0.9) + v_e / 2) / np.sqrt(v_e))
    assert abs(p["p_down"] - exact) < 0.01


def test_skew_raises_the_downside_probability():
    T = 7 / 365
    flat, _ = _chain(T=T, sigma=0.6)
    D = np.exp(-0.04 * T)
    rows = []
    for K in np.arange(60, 142.5, 2.5):
        s = 0.6 - 0.8 * np.log(K / 100)                     # higher vol on low strikes
        for typ in ("call", "put"):
            pr = float(eb.black76(100, K, T, s, D, typ == "call"))
            rows.append(dict(strike=K, type=typ, bid=max(pr - 0.02, 0), ask=pr + 0.02, expiration="2026-12-18"))
    skew = pd.DataFrame(rows)
    a, b = eb.distribution(flat, T), eb.distribution(skew, T)
    v = a["v_total"]
    assert eb.event_probabilities(b, b["v_total"], 0.10)["p_down"] > eb.event_probabilities(a, v, 0.10)["p_down"]


def test_too_few_strikes_or_wide_quotes_make_it_unavailable():
    T = 7 / 365
    c, _ = _chain(T=T, strikes=np.arange(90, 110, 2.5))                         # 8 strikes, half each side
    c = c[c.strike.isin([90, 92.5, 95, 97.5, 102.5, 105, 107.5])]
    assert eb.distribution(c, T)["status"].startswith("unavailable")
    wide, _ = _chain(T=T, rel_spread=0.4)                                       # spread 80% of mid: excluded
    assert eb.distribution(wide, T)["status"].startswith("unavailable")


def test_sessions():
    t = lambda s: datetime.strptime(s, "%Y-%m-%dT%H:%MZ")
    assert eb.event_session(t("2026-12-14T21:00Z")) == date(2026, 12, 15)       # Oracle, after the close
    assert eb.event_session(t("2026-12-17T21:00Z")) == date(2026, 12, 18)       # Micron
    assert eb.event_session(t("2027-01-28T13:30Z")) == date(2027, 1, 28)        # before the open
    assert eb.event_session(t("2026-12-31T21:00Z")) == date(2027, 1, 4)         # 1 Jan is a holiday
    assert eb.step(date(2026, 12, 15), -1) == date(2026, 12, 14)
    assert eb.sessions_between(date(2026, 12, 15), date(2026, 12, 18)) == 3
    o, c = eb.bounds(date(2026, 12, 14))
    assert (o.hour, o.minute, c.hour) == (14, 30, 21)                          # 9:30-16:00 New York, winter
    assert eb.bounds(date(2027, 3, 25))[1].hour == 20                           # daylight time


def _write_snapshot(root, day, fetched, live=True):
    c, _ = _chain(T=4 / 365, sigma=0.9, expiration="2026-12-18")
    if not live:
        c["bid"] = 0.0
    c = c.assign(fetched_utc=fetched, underlying="TEST")
    os.makedirs(os.path.join(root, "options", day), exist_ok=True)
    c.to_csv(os.path.join(root, "options", day, "test_options.csv"), index=False)


def _write_prices(root, daily_sd=0.02):
    rng = np.random.default_rng(0)
    dates = pd.bdate_range("2026-10-01", "2026-12-14")
    close = 100 * np.exp(np.cumsum(rng.normal(0, daily_sd, len(dates))))
    pd.DataFrame({"Date": dates, "Close": close}).to_csv(os.path.join(root, "test_us_d.csv"), index=False)


def test_snapshot_rules(tmp_path):
    root, spec, rel = str(tmp_path), "market_implied(TEST,down,0.10)", "2026-12-14T21:00Z"
    _write_prices(root)
    before = datetime(2026, 12, 14, 12, 0)
    after = datetime(2026, 12, 16, 0, 0)
    assert eb.baseline("Q", spec, rel, root, before)["status"].startswith("pending")
    assert eb.baseline("Q", spec, rel, root, after)["status"].startswith("unavailable: no snapshot")
    _write_snapshot(root, "2026-12-14", "2026-12-14T11:00:00Z")                # before the open
    assert "outside US hours" in eb.baseline("Q", spec, rel, root, after)["status"]
    _write_snapshot(root, "2026-12-14", "2026-12-14T18:00:00Z", live=False)    # in hours but no bids
    assert "stale" in eb.baseline("Q", spec, rel, root, after)["status"]
    _write_snapshot(root, "2026-12-14", "2026-12-14T18:00:00Z")
    r = eb.baseline("Q", spec, rel, root, after)
    assert r["status"] == "ok" and r["expiry"] == "2026-12-18" and 0 < r["prob"] < 0.5
    assert r["non_event_sessions"] == pytest.approx(3 / 6.5 + 3)               # 3h of the session left, 16-18 Dec
    assert 0 < r["event_share"] < 1 and "event_share" in r
    assert "no close" not in r["flags"] and abs(r["forward_gap"]) < 1        # the price file has 14 Dec
    assert eb.baseline("Q", "market_implied(TEST,abs,0.10)", rel, root, after)["prob"] > r["prob"]


def test_flags_low_reliability_and_a_forward_far_from_the_close(tmp_path):
    root, rel = str(tmp_path), "2026-12-14T21:00Z"
    _write_prices(root, daily_sd=0.045)                                         # normal days nearly as wild as the event
    _write_snapshot(root, "2026-12-14", "2026-12-14T18:00:00Z")
    px = pd.read_csv(os.path.join(root, "test_us_d.csv"))
    px.loc[px.Date == "2026-12-14", "Close"] = 90.0                           # chain's forward is 100: 11% gap
    px.to_csv(os.path.join(root, "test_us_d.csv"), index=False)
    r = eb.baseline("Q", "market_implied(TEST,down,0.10)", rel, root, datetime(2026, 12, 16))
    assert r["status"] == "ok" and "from the session's close" in r["flags"]
    # a flat 90% vol over four days against 4.5%-a-day normal moves: the event is under half the variance
    assert r["event_share"] < 0.5 and "low reliability" in r["flags"]


def test_forward_is_the_median_of_near_the_money_strikes():
    T = 7 / 365
    c, D = _chain(T=T, sigma=0.6, r=0.04)
    c.loc[(c.strike == 140) & (c.type == "call"), ["bid", "ask"]] = [0.5, 0.6]   # a bad far quote
    d = eb.distribution(c, T)
    assert d["F"] == pytest.approx(100.0, abs=1e-6) and d["fwd_strikes"] == 5
