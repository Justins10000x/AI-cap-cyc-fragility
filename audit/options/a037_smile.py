"""
a037_smile.py -- src/market_implied.py checked: the chance that SMH ends 2028 40% lower, from three option snapshots.

Three routes to the same number: the registered two-strike slope, T1's quadratic, and the audit's own, which inverts each put to a volatility with an American
option tree, smooths the volatilities, and takes the slope of the European price. Also: when each snapshot was taken, and what the parity fit says of interest rates.

    python3 -B audit/options/a037_smile.py
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import market_implied as mi  # noqa: E402

DAYS = ("2026-12-08", "2026-12-17", "2026-12-23")
DATA = str(ROOT / "data")


def tree(S, K, T, r, q, v, put=True, american=True, n=300):
    dt = T / n
    u = np.exp(v * np.sqrt(dt)); p = (np.exp((r - q) * dt) - 1 / u) / (u - 1 / u); df = np.exp(-r * dt)
    s = S * u ** np.arange(n, -n - 1, -2.0)
    pay = lambda x: np.maximum(K - x, 0) if put else np.maximum(x - K, 0)
    c = pay(s)
    for i in range(n - 1, -1, -1):
        c = df * (p * c[:-1] + (1 - p) * c[1:])
        if american:
            c = np.maximum(c, pay(S * u ** np.arange(i, -i - 1, -2.0)))
    return float(c[0])


def euro_put(F, K, T, r, v):
    s = v * np.sqrt(T); d1 = np.log(F / K) / s + s / 2
    return np.exp(-r * T) * (K * norm.cdf(s - d1) - F * norm.cdf(-d1))


def own(x, S, K, T, r, q, band=.45, deg=2):
    """P(end below K): American vols, a quadratic in log strike weighted by quote width, slope of the European price"""
    p = x[(x.type == "put") & x.strike.between(K * (1 - band), K * (1 + band)) & (x.strike < S)]
    v, w = [], []
    for k, m, a, b in zip(p.strike, p.mid, p.ask, p.bid):
        try:
            v.append(brentq(lambda z: tree(S, k, T, r, q, z, n=150) - m, .05, 2.5, xtol=1e-4))
        except ValueError:
            v.append(np.nan)
        w.append(1 / max(a - b, .05))
    v, w, k = np.array(v), np.array(w), np.log(p.strike.to_numpy() / K)
    ok = ~np.isnan(v)
    c = np.polyfit(k[ok], v[ok], deg, w=w[ok])
    F = S * np.exp((r - q) * T); f = lambda z: euro_put(F, z, T, r, np.polyval(c, np.log(z / K)))
    return (f(K * 1.005) - f(K * .995)) / (K * .01) * np.exp(r * T), float(np.polyval(c, 0)), int(ok.sum())


def main() -> None:
    px = pd.read_csv(ROOT / "data/smh_us_d.csv", parse_dates=["Date"]).set_index("Date").Close
    for day in DAYS:
        c = mi.load_chain("SMH", day, DATA)
        if mi.live_share(c) < mi.MIN_LIVE_SHARE:
            print(f"\n{day}: fetched {c.fetched_utc.iloc[0]}, outside market hours, no live quotes: not used"); continue
        e = min(c.expiration.unique(), key=lambda z: abs(pd.Timestamp(z) - pd.Timestamp("2028-12-31")))
        x = mi.live(c[c.expiration == e]); T = (pd.Timestamp(e) - pd.Timestamp(day)).days / 365.25
        near = sorted(z for z in c.expiration.unique() if pd.Timestamp(z) > pd.Timestamp(day) + pd.Timedelta(days=5))[0]
        nx = mi.live(c[c.expiration == near]); pp, kk = (nx[nx.type == t].set_index("strike").mid for t in ("put", "call"))
        b = pp.index.intersection(kk.index); g = (kk[b] - pp[b]).abs().nsmallest(5).index
        S = float(np.median([z + kk[z] - pp[z] for z in g]))
        used = px[px.index <= pd.Timestamp(day)]
        print(f"\n{day}: fetched {c.fetched_utc.iloc[0]}; expiry {e} ({T:.2f} years); price in the options {S:.1f}; price the script uses {used.iloc[-1]:.1f} (close of {used.index[-1].date()})")
        r = mi.baseline_E(day, DATA)
        if "barrier" not in r:
            print("   not usable: " + r["note"]); continue
        K = r["barrier"]
        print(f"   registered: {r['prob']:.3f} between strikes {r['k_low']:g} and {r['k_high']:g}; parity's discount factor {r['D']:.3f}, an interest rate of {-np.log(r['D']) / T:.1%}")
        put = x[(x.type == "put")].sort_values("strike"); z = put[put.strike.between(K * .85, K * 1.15)]
        print("   puts near the strike (bid/ask, last trade): " + "; ".join(f"{a.strike:g} {a.bid:g}/{a.ask:g} {str(a.lastTradeDate)[5:10]}" for a in z.itertuples()))
        ks, ms = put.strike.to_numpy(), put.mid.to_numpy()
        sl = [(ms[i + 1] - ms[i]) / (ks[i + 1] - ks[i]) for i in range(len(ks) - 1) if K * .8 < ks[i] < K * 1.2]
        print(f"   slope between each pair of neighbours within 20%: {min(sl):.2f} to {max(sl):.2f}, {np.mean(np.array(sl) < 0):.0%} negative (impossible if quotes were clean)")
        print("   T1's quadratic, by width: " + ", ".join(f"{w:.0%} {mi_s(x, K, T, w):.3f}" for w in (.10, .15, .20, .25, .30, .40)))
        for rr in (.035, .04, .045):
            a = own(x, S, .6 * S, T, rr, .004); o = own(x, S, K, T, rr, .004)
            print(f"   own, rate {rr:.1%}: {o[0]:.3f} at the script's strike, {a[0]:.3f} at 60% of the options' own price (volatility {a[1]:.0%}, {a[2]} puts)")


def mi_s(x, K, T, w):
    old = mi.SMOOTH_BAND
    mi.SMOOTH_BAND = w
    try:
        return mi.prob_below_smooth(x, K, T)
    finally:
        mi.SMOOTH_BAND = old


if __name__ == "__main__":
    main()
