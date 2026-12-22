"""A021: checks of three research builds, 22 Dec 2026 (audit session 19). Snapshot 20261218. Read-only.
  python -B audit/a021_checks.py
1 R025 history: raw prices against the audit's own list of known closes; the model re-solved; the discount rate
2 R028 allowed ages against how long each company actually took to file last year
3 R024 trips: M2 decomposed; Oracle's backlog arithmetic; M1's crossing date"""
import json, sys
from math import log
import numpy as np, pandas as pd
sys.path.insert(0, "src")
H = pd.read_csv("results/expectations_history.csv"); N = pd.read_csv("results/expectations.csv")
TAX = .18
def pv(n, x, r, g=.15, k=.20, gt=.03):
    v = 0.; c = x
    for t in range(1, n + 1): c *= 1 + g; v += c * (1 - g / k) / (1 + r) ** t
    return v + c * (1 + gt) * (1 - gt / r) / (r - gt) / (1 + r) ** n
def yrs(ev, oi, r=.09, tax=TAX):
    x = oi * (1 - tax); p = pv(0, x, r)
    if ev <= p: return 0.
    for n in range(1, 61):
        c = pv(n, x, r)
        if c >= ev: return n - 1 + (ev - p) / (c - p)
        p = c
    return float("inf")
print("1a. Undone dividend adjustment against closes the audit knows (split-adjusted), % error")
KNOWN = {("Microsoft","2016-12-31"):62.14,("Microsoft","2020-12-31"):222.42,("Oracle","2016-12-31"):38.45,("Oracle","2020-12-31"):64.69,
         ("Alphabet","2020-12-31"):87.632,("Amazon","2016-12-31"):37.4935,("Amazon","2020-12-31"):162.8465,("Meta","2020-12-31"):273.16}
for (c, d), x in KNOWN.items():
    r = H[(H.company == c) & (H.date == d)]
    print(f"   {c:10}{d}  {r.price.iloc[0]:.2f} vs {x:.2f}  {r.price.iloc[0]/x-1:+.2%}" if len(r) else f"   {c} {d}: no row")
f = H[H.company == "the five"].copy(); now = N[N.company == "the five"].iloc[0]
f["mine"] = [yrs(e, o) for e, o in zip(f.ev_bn, f.oi_ttm_bn)]
print(f"1b. Model re-solved on the five: largest difference {abs(f.mine-f.years_15).max():.3f} years over {len(f)} quarters; today {yrs(now.ev_bn, now.oi_ttm_bn):.2f}")
print("1c. Discount rate. History valued at a LOWER rate than today's 9%: median years needed, and share of quarters at or above today's 11.9")
for cut in (0, .005, .01, .015, .02):
    v = pd.Series([yrs(e, o, .09 - cut) for e, o in zip(f.ev_bn, f.oi_ttm_bn)])
    print(f"   history at {9-cut*100:.1f}%: median {v.median():5.1f}   at or above today {np.mean(v >= now.years_15):.0%}")
ff = pd.read_csv("data/fedfunds.csv"); ff.columns = ["d", "v"]; ff["q"] = pd.PeriodIndex(ff.d, freq="M").asfreq("Q"); qff = ff.groupby("q").v.last()
q = pd.PeriodIndex(f.date, freq="Q"); rate = qff.reindex(q).values; cur = float(ff.v.iloc[-1])
print(f"   Fed funds: median over these quarters {np.median(rate):.2f}%, now {cur:.2f}%")
for pas in (.25, .5):
    rr = .09 + pas * (rate - cur) / 100; v = np.array([yrs(e, o, r) for e, o, r in zip(f.ev_bn, f.oi_ttm_bn, rr)])
    print(f"   if the discount rate moves {pas:.0%} as much as fed funds: median {np.median(v):.1f}, at or above today {np.mean(v >= now.years_15):.0%}")
t35 = np.array([yrs(e, o, .09, .35 if d < "2018" else TAX) for e, o, d in zip(f.ev_bn, f.oi_ttm_bn, f.date)])
print(f"   35% tax before 2018 instead: median {np.median(t35):.1f}, at or above today {np.mean(t35 >= now.years_15):.0%}")
x = H[H.company.isin(["Microsoft","Alphabet","Meta","Oracle"])].groupby("date").agg(ev=("ev_bn","sum"), oi=("oi_ttm_bn","sum"), n=("company","count")); x = x[x.n == 4]
y = N[N.company.isin(["Microsoft","Alphabet","Meta","Oracle"])]; y0 = yrs(y.ev_bn.sum(), y.oi_ttm_bn.sum()); v = np.array([yrs(e, o) for e, o in zip(x.ev, x.oi)])
print(f"1d. Without Amazon: today {y0:.1f}, median {np.median(v):.1f}, at or above today {np.mean(v >= y0):.0%} of {len(v)}")

print("\n2. Days from the September quarter's end to the filing that carried the December quarter, last year")
for c in ("msft","googl","amzn","meta","crwv","bdc_arcc","bdc_obdc","bdc_bxsl"):
    g = json.load(open(f"data/{c}_companyfacts.json"))["facts"]["us-gaap"]
    fl = [u["filed"] for t in g.values() for us in t["units"].values() for u in us if u.get("form") in ("10-K","10-Q") and u["end"] == "2025-12-31"]
    if fl: print(f"   {c:9} filed {min(fl)}: {(pd.Timestamp(min(fl))-pd.Timestamp('2025-09-30')).days} d (allowed 150)")

print("\n3a. M2: CoreWeave, naive distance to default (Bharath-Shumway, no drift); default point = due in 12 months + half the rest")
dd = lambda E, D, s: log((E + D) / D) / (E / (E + D) * s + D / (E + D) * (.05 + .25 * s))
t = pd.read_csv("results/market_crwv_dd_trend.csv").set_index("date"); a, b = t.loc["2026-06-30"], t.loc["2026-11-30"]
g = json.load(open("data/crwv_companyfacts.json"))["facts"]["us-gaap"]
def fact(tag, end):
    v = [u["val"] for us in g.get(tag, {}).get("units", {}).values() for u in us if u["end"] == end and "start" not in u]; return v[0] / 1e9 if v else float("nan")
dp = {}
for e in ("2026-03-31", "2026-06-30", "2026-09-30"):
    tot, st = fact("DebtInstrumentCarryingAmount", e), fact("LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths", e); dp[e] = st + .5 * (tot - st); print(f"   debt {e}: total {tot:.1f}, due in 12 months {st:.1f}, default point {dp[e]:.1f}")
D0, D1 = dp["2026-06-30"], dp["2026-09-30"]
if D0 == D0 and D1 == D1:
    E0, E1 = a.equity / 1e9, b.equity / 1e9; base = dd(E0, D0, a.vol)
    print(f"   June {base:.2f}; only equity moves {dd(E1,D0,a.vol):.2f}; only debt {dd(E0,D1,a.vol):.2f}; only volatility {dd(E0,D0,b.vol):.2f}; all {dd(E1,D1,b.vol):.2f}   (equity {E0:.1f} -> {E1:.1f})")
print(f"3b. Oracle: 664.0 + 42 signed - 22.1 revenue = {664+42-22.1:.1f} against 638.0 filed: about ${664+42-22.1-638:.0f}B left the backlog another way (at least, if other bookings were positive; some revenue never passes through RPO)")
m = pd.read_csv("results/market_absorption.csv"); print("3c. market_absorption columns", list(m.columns)); c = [k for k in m.columns if "shift" in k.lower()]
if c:
    s = m.set_index(m.columns[0])[c[0]].dropna(); s = s[s.index >= "2026-09-01"]; up = s[(s >= 1) & (s.shift() < 1)]; print("   crossings of +1.0 since September:", dict(up.round(2)), "latest", s.index[-1], round(s.iloc[-1], 2))
