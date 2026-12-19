"""R026 base rates for the audit's mid-horizon questions (registered 2026-12-19). Read-only.
    python audit/a026_base_rates.py   (from the repo root; needs pandas, numpy)"""
import numpy as np, pandas as pd
from math import erf, log, sqrt
H = 130
px = pd.read_csv("data/smh_us_d.csv", parse_dates=["Date"]).set_index("Date").Close.dropna().values
h25 = h40 = n = 0
for i in range(0, len(px) - H, 5):
    mx = px[i]; a = b = False
    for j in range(i + 1, i + H + 1):
        mx = max(mx, px[j]); dd = px[j] / mx - 1
        a |= dd <= -0.25; b |= dd <= -0.40
    h25 += a; h40 += b; n += 1
print(f"SMH: n {n}, >=25% drawdown {h25/n:.3f}, >=40% {h40/n:.3f}")
hy = pd.read_csv("data/hy_spread.csv").iloc[:, 1]; hv = pd.to_numeric(hy, errors="coerce").dropna().values
m45 = m50 = n = 0
for i in range(0, len(hv) - H, 5):
    if hv[i] < 4.0:
        mx = hv[i + 1:i + H + 1].max(); m45 += mx >= 4.5; m50 += mx >= 5.0; n += 1
print(f"HY OAS: starts below 4.0% n {n}: max >= 4.5% {m45/n:.3f}, >= 5.0% {m50/n:.3f}")
c = pd.read_csv("data/crwv_us_d.csv").Close.dropna()
vol = np.log(c).diff().dropna().iloc[-126:].std() * sqrt(252); Phi = lambda x: 0.5 * (1 + erf(x / sqrt(2)))
for v in (vol, 0.90):
    t = (134 / 252) ** 0.5 * v
    print(f"CRWV touch (vol {v:.2f}): $30 {2*(1-Phi(abs(log(30/c.iloc[-1]))/t)):.2f}, $75 {2*(1-Phi(abs(log(75/c.iloc[-1]))/t)):.2f}")
