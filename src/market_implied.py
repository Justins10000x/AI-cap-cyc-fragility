"""
market_implied.py -- what option prices say about the probability of a large fall (R002 item 9b).

The market-implied baseline for the forecast record: wherever the market prices a question, the
project's forecasts are compared with it as well as with the historical base rate (base_rates.py).

Method (risk-neutral, from one dated option-chain snapshot in data/options/<date>/):
  1. Keep live, two-sided quotes: bid > 0, ask >= bid, spread at most 50% of the mid.
  2. For each expiry, estimate the discount factor D and forward F from put-call parity,
     C - P = D (F - K), by least squares over strikes quoted on both sides.
  3. The probability of ending below K is the slope of the put price: P(S_T < K) = (1/D) dP/dK,
     taken between the two liquid put strikes that bracket K (a put spread).
These are risk-neutral probabilities. They include the premium investors pay for crash insurance,
so they overstate real-world odds of a fall. That bias is the reason to show them beside, not
instead of, the base rate.

Baseline for R001-E (SMH falls 40% from a peak set after 7 Dec 2026, by the end of 2028), fixed
11 Dec 2026, before the question resolves:
    min(1, 2 * P(S_T < 0.6 * S_0)) at the listed SMH expiry nearest 31 Dec 2028.
The factor 2 is the reflection principle (the chance of touching a barrier is about twice the
chance of ending below it, for a driftless random walk). A fall measured from a later, higher peak
is more likely still, so this is an approximate lower bound for E.

Added 23 Dec 2026, prob_smooth (a description; baseline_E keeps its rule): the two-strike slope above moves by a tenth on one stale quote. It put
a 40% SMH fall by end-2028 at 0.24 on 17 Dec and 0.14 on 23 Dec, while the whole curve barely moved. prob_smooth takes the slope of a
quadratic fitted to every live put mid within 20% of K (at least 7 strikes), and discounts at RATE, not at the parity fit.

    python src/market_implied.py              # latest snapshot in data/options/
Quotes captured outside US market hours have no live bid/ask; the script refuses to use them.
"""
from __future__ import annotations
import glob
import os

import numpy as np
import pandas as pd

DATA = os.environ.get("DATA_DIR", "data")
MAX_REL_SPREAD = 0.5
RATE, SMOOTH_BAND, SMOOTH_MIN = 0.04, 0.20, 7
MIN_LIVE_SHARE = 0.3            # share of contracts with a live bid; below this the snapshot is stale


def load_chain(ticker: str, date: str | None = None, data_dir: str | None = None) -> pd.DataFrame:
    d = data_dir or DATA
    days = sorted(os.path.basename(p) for p in glob.glob(os.path.join(d, "options", "*")))
    if not days:
        raise FileNotFoundError("no option snapshots in data/options/")
    day = date or days[-1]
    c = pd.read_csv(os.path.join(d, "options", day, f"{ticker.lower()}_options.csv"))
    c["snapshot"] = day
    return c


def live(c: pd.DataFrame) -> pd.DataFrame:
    c = c[(c.bid > 0) & (c.ask >= c.bid)].copy()
    c["mid"] = (c.bid + c.ask) / 2
    return c[(c.ask - c.bid) <= MAX_REL_SPREAD * c.mid]


def live_share(c: pd.DataFrame) -> float:
    return float((c.bid > 0).mean()) if len(c) else 0.0


def parity(c: pd.DataFrame) -> tuple:
    """(D, F) for one expiry from C - P = D*F - D*K over strikes with both sides live."""
    p = c[c.type == "put"].set_index("strike").mid
    k = c[c.type == "call"].set_index("strike").mid
    both = p.index.intersection(k.index)
    if len(both) < 3:
        return np.nan, np.nan
    y, K = (k[both] - p[both]).values, both.values.astype(float)
    slope, icpt = np.polyfit(K, y, 1)           # y = icpt + slope*K, slope = -D, icpt = D*F
    D = -slope
    return (D, icpt / D) if D > 0 else (np.nan, np.nan)


def prob_below(c: pd.DataFrame, K: float) -> dict:
    """Risk-neutral P(S_T < K) for one expiry, from the two liquid put strikes bracketing K."""
    D, F = parity(c)
    p = c[c.type == "put"].sort_values("strike")
    lo, hi = p[p.strike <= K], p[p.strike > K]
    if len(lo) == 0 or len(hi) == 0 or D != D:
        return dict(prob=np.nan, D=D, F=F, k_low=np.nan, k_high=np.nan)
    a, b = lo.iloc[-1], hi.iloc[0]
    pr = (b.mid - a.mid) / (b.strike - a.strike) / D
    return dict(prob=float(min(max(pr, 0.0), 1.0)), D=D, F=F, k_low=a.strike, k_high=b.strike)


def prob_below_smooth(c: pd.DataFrame, K: float, years: float) -> float:
    """P(S_T < K) from a quadratic through all live put mids within SMOOTH_BAND of K."""
    p = c[(c.type == "put") & (c.strike.between((1 - SMOOTH_BAND) * K, (1 + SMOOTH_BAND) * K))]
    if len(p) < SMOOTH_MIN or not p.strike.min() < K < p.strike.max():
        return np.nan
    slope = np.polyfit(p.strike - K, p.mid, 2)[1]
    return float(min(max(slope * np.exp(RATE * years), 0.0), 1.0))


def fall_probability(ticker: str, fall: float, expiry_near: str, spot: float | None = None,
                     date: str | None = None, data_dir: str | None = None) -> dict:
    """Risk-neutral probability that the underlying ends at least `fall` below spot at the listed
    expiry nearest `expiry_near`."""
    c = load_chain(ticker, date, data_dir)
    share = live_share(c)
    if share < MIN_LIVE_SHARE:
        return dict(ticker=ticker, fall=fall, expiry_near=expiry_near, snapshot=c.snapshot.iloc[0],
                    live_share=share, prob=np.nan, note="stale snapshot (captured outside market hours): not used")
    exps = sorted(c.expiration.unique(), key=lambda e: abs(pd.Timestamp(e) - pd.Timestamp(expiry_near)))
    e = exps[0]
    x = live(c[c.expiration == e])
    if spot is None:
        spot = implied_spot(c)
        if spot != spot:
            px = pd.read_csv(os.path.join(data_dir or DATA, f"{ticker.lower()}_us_d.csv"), parse_dates=["Date"])
            spot = float(px[px.Date <= pd.Timestamp(c.snapshot.iloc[0])].Close.iloc[-1])
    r = prob_below(x, (1 - fall) * spot)
    years = (pd.Timestamp(e) - pd.Timestamp(c.snapshot.iloc[0])).days / 365.25
    return dict(ticker=ticker, fall=fall, expiry_near=expiry_near, snapshot=c.snapshot.iloc[0],
                live_share=share, expiry=e, spot=spot,
                barrier=(1 - fall) * spot, **r, prob_smooth=prob_below_smooth(x, (1 - fall) * spot, years), note="")


E_BASELINE = 0.46     # fixed 23 Dec 2026 (audit A037): twice the 0.228 of the first usable snapshot, 17 Dec. The 11 December rule named no
                      # snapshot. baseline_E() below is still computed, to show how much the two-strike rule moves


def implied_spot(c: pd.DataFrame) -> float:
    """The price inside the quotes themselves: strike + call - put at the nearest expiry, median of the 5 strikes where call and put are
    closest. A chain fetched after the close belongs to a later session than the last price on file (audit A037: SMH 444, not 466)."""
    x = live(c)
    for e in sorted(x.expiration.unique()):
        y = x[x.expiration == e]
        k = y[y.type == "call"].groupby("strike").mid.first() - y[y.type == "put"].groupby("strike").mid.first()
        k = k.dropna()
        if len(k) >= 5:
            near = k[k.abs().sort_values().index[:5]]
            return float(np.median(near.index.values + near.values))
    return float("nan")


def baseline_E(date: str | None = None, data_dir: str | None = None) -> dict:
    """The market-implied baseline for R001-E (rule in the module docstring)."""
    r = fall_probability("SMH", 0.40, "2028-12-31", date=date, data_dir=data_dir)
    r["baseline_E"] = float(min(1.0, 2 * r["prob"])) if r["prob"] == r["prob"] else np.nan
    return r


if __name__ == "__main__":
    rows = [dict(baseline_E(), baseline_E_fixed=E_BASELINE)]
    for t, fall, near in (("NVDA", 0.40, "2027-12-31"), ("ORCL", 0.40, "2027-12-31"), ("CRWV", 0.40, "2027-12-31"),
                          ("CRWV", 0.90, "2028-12-31"), ("SMH", 0.40, "2027-12-31")):
        try:
            rows.append(fall_probability(t, fall, near))
        except FileNotFoundError as e:
            rows.append(dict(ticker=t, fall=fall, expiry_near=near, note=str(e)))
    R = pd.DataFrame(rows)
    os.makedirs("results", exist_ok=True)
    R.to_csv("results/market_implied.csv", index=False)
    pd.set_option("display.width", 220)
    print(R.round(3).to_string(index=False))
