"""Research's independent check of audit/a025 (R025), written from its docstring only, 20 Dec 2026: solve g in
PV = sum_{t=1..10} N0(1+g)^t (1-g/RONIC)/(1+r)^t + TV/(1+r)^10, TV = N11 (1-0.03/r)/(r-0.03), N11 = N0(1+g)^10 * 1.03."""
import sys; sys.path.insert(0, "src")
import numpy as np, pandas as pd
from scipy.optimize import brentq
import circular_funding as cf
def pv(g, n0, r, ronic):
    t = np.arange(1, 11); n = n0 * (1 + g) ** t
    tv = n[-1] * 1.03 * (1 - 0.03 / r) / (r - 0.03)
    return float(np.sum(n * (1 - g / ronic) / (1 + r) ** t) + tv / (1 + r) ** 10)
def implied(ev, n0, r=0.09, ronic=0.20):
    f = lambda g: pv(g, n0, r, ronic) - ev
    hi = ronic - 1e-9
    if f(hi) < 0:                      # PV peaks below EV even at g -> RONIC: no solution
        return float("nan")
    return brentq(f, -0.5, hi) if f(-0.5) < 0 else float("nan")
# the audit's own EV and TTM OI (output file), to check the solve
aud = {"msft": (3232, 163.2, 0.16), "googl": (3289, 157.0, 0.17), "amzn": (2883, 104.4, None), "meta": (1801, 79.4, 0.19),
       "orcl": (466, 25.8, 0.14), "nvda": (3242, 239.1, 0.08)}
for co, (ev, oi, g_a) in aud.items():
    g = implied(ev, oi * 0.82)
    # PV is not monotone in g when cash flow = N(1-g/RONIC): find where it peaks
    gs = np.linspace(0, 0.199, 400); peak = gs[np.argmax([pv(x, oi * 0.82, 0.09, 0.20) for x in gs])]
    print(f"{co:5} solve on audit inputs: g {g:+.3f} (audit {g_a})   PV peaks at g {peak:.3f}, max PV {max(pv(x, oi*0.82, .09, .2) for x in gs):,.0f} vs EV {ev:,}")
# independent TTM operating income
for co in aud:
    f = cf.load_facts(f"data/{co}_companyfacts.json")
    q = cf.quarterly(f, "OperatingIncomeLoss").dropna()
    print(f"{co:5} TTM OI {q.tail(4).sum()/1e9:6.1f} to {q.index[-1].date()}  (audit {aud[co][1]})")
