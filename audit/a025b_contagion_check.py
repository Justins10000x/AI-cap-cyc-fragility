"""A025: audit check of R021 (src/contagion2.py), 22 Dec 2026. Read-only. python -B audit/a025b_contagion_check.py
Takes the model's calibrated inputs, then recomputes the correlation-only odds by numerical integration (no simulation, no shared
code for the probability), and splits the grid by the time-to-first-event choice."""
import sys; sys.path.insert(0, "src")
import numpy as np, pandas as pd
from scipy.stats import norm
import contagion2 as c2
S, C = c2.states("D1"), c2.correlations(252)
def second(first, other, tau=.5, p0=.07):
    a, b = S[first], S[other]; ba, bb = c2.barrier(first, a, p0), c2.barrier(other, b, p0); rho = C.loc[first, other]
    m = lambda s: s["r"] - s["sigma"] ** 2 / 2
    line = np.log(bb * b["F"] / b["V"]); z1 = (np.log(ba * a["F"] / a["V"]) - m(a) * tau) / (a["sigma"] * tau ** .5)
    mu, sd = m(b) * tau + b["sigma"] * tau ** .5 * rho * z1, b["sigma"] * (tau * (1 - rho ** 2)) ** .5
    x = np.linspace(line, max(line, mu) + 12 * sd, 200001); w = norm.pdf(x, mu, sd); dx = x[1] - x[0]
    return float((w * norm.cdf((line - x - m(b)) / b["sigma"])).sum() * dx / (w.sum() * dx)), rho
print("1. Correlation-only odds by integration, against the simulation")
s = pd.read_csv("results/contagion2_summary.csv").set_index("first")
for f, o in (("crwv", "orcl"), ("orcl", "crwv")):
    p, rho = second(f, o); print(f"   {f} first: {p:.4f} vs {s.correlation_only[f]:.4f}   (asset correlation {rho:.2f})")
g = pd.read_csv("results/contagion2_grid.csv")
print("2. The grid by years to the first event (tau). At tau 0 the first firm fails with no market move, so the link is switched off by construction")
print(g.groupby(["first", "tau"]).p_second.agg(["median", "min", "max", "count"]).round(3).to_string())
h = g[g.tau > 0]; print("   without tau 0: median", h.groupby("first").p_second.median().round(3).to_dict(), " central's percentile", {f: round(100 * (x.p_second < s.headline[f]).mean()) for f, x in h.groupby("first")})
print("3. Oracle's own 12-month input"); print(g[(g.first == "crwv") if False else (g["first"] == "crwv")].groupby("p0").p_second.median().round(3).to_dict())
print("   K needs junk at TWO of three agencies. S&P is at BBB- (one notch away); Moody's Baa2 and Fitch BBB are two notches away.")
print("   So the binding step is a two-notch cut, whose record is the BBB rate (2.9-3.1% a year per agency), not BBB-'s 9.8%.")
