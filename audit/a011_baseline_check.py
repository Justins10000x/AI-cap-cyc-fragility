"""A011: is R004's baseline() a fair base-rate forecaster for R001-E (SMH, daily closes)?
Read-only: uses src/base_rates.py's own loaders and definitions on the current data/ (snapshot 20261209);
writes nothing outside stdout. Run from the repo root: python audit/a011_baseline_check.py"""
import sys, os
sys.path.insert(0, "src")
import numpy as np, pandas as pd
import base_rates as br
ret, nf, mkt = br.load()
t = br.runup_table(ret, nf, mkt)
s, e = br.SAMPLE
def uncond(ind=None, start=s, end=e):
    x = t[(t.n_firms >= br.MIN_FIRMS) & (t.month >= pd.Period(start, "M")) & (t.month <= pd.Period(end, "M"))]
    if ind: x = x[x.industry == ind]
    return x.crash.dropna().mean(), x.crash.dropna().size
print("all-industry unconditional (baseline uses this):", "%.3f (n=%d)" % uncond())
for ind in ("Chips", "Hardw", "Softw"):
    print(f"{ind} own unconditional, {s}-{e}: %.3f (n=%d)" % uncond(ind))
    print(f"{ind} own unconditional, 1990-01 to {e}: %.3f (n=%d)" % uncond(ind, "1990-01"))
# monthly vs daily drawdown on SMH (the instrument E is judged on)
px = pd.read_csv("data/smh_us_d.csv", parse_dates=["Date"]).set_index("Date")["Close"].dropna()
def share(p, horizon):
    v = p.values; hits = []
    for i in range(0, len(v) - horizon, max(1, horizon // 24)):
        w = v[i:i + horizon + 1]; dd = w / np.maximum.accumulate(w) - 1
        hits.append(dd.min() <= -0.40)
    return np.mean(hits), len(hits)
m = px.resample("ME").last()
print("SMH 2-year 40%%-drawdown share, month-end closes: %.3f (n=%d)" % share(m, 24))
print("SMH 2-year 40%%-drawdown share, daily closes:     %.3f (n=%d)" % share(px, 504))
