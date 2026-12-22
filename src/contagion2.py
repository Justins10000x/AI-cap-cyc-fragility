"""
contagion2.py -- R021: if CoreWeave or Oracle has a credit event, how likely is a second one within a year?

Scenario arithmetic, not a forecast (audit/r021_r022_acceptance.md). Every rule below was committed before
the first run (experiments/log.csv X043). Nodes: the five, CoreWeave and Nvidia. Exposures:
reported/contagion_edges.csv, where unknown links are listed as unknown.

Each node is a Merton firm: asset value V, asset volatility, default point F (market.py).
  Event at CoreWeave and the others: V below F.
  Event at Oracle: also two-agency junk. Its line is set so that, from today, the 12-month chance equals
  P0 with no first event anywhere. P0 is an input, from S&P 1981-2018 one-year moves to junk or default
  (Table 23): BBB- 9.8% and BBB 2.9%, or 10.5% and 3.1% without withdrawn ratings. The first version
  said Oracle is BBB- at S&P and one notch higher at Moody's, so 7% is central. (Corrected 22 Dec, audit A025: K needs
  junk at two agencies, and Moody's and Fitch are each two notches away, so ratings history alone suggests 3-5%.
  7% is kept as a compromise with the credit market, which prices Oracle near junk.) So THE LEVEL FOR ORACLE IS ASSUMED; the model gives the lift.

Timeline
  1. TAU years pass and the first node's assets fall exactly to its line. The other nodes' assets move with it
     by their correlation. Paths where another node is already past its own line are dropped (it came first).
  2. The shock lands. Repeated to a fixed point, at most 10 rounds:
     (b) guarantees: payout taken from the guarantor's assets
     (c) funding cost: SLOPE bp per $1B of SRISK added since today (SRISK counted from zero up), capped at
         1,000bp, paid for 5 years on debt due within a year plus the cash gap, taken from assets
     (d) equity access: lost if equity value is 50% or more below today's. The year's cash gap is then borrowed:
         added to assets and in full to the default point
     (a) lenders lose (1 - recovery) of the defaulted debt. NO HOLDER IS KNOWN, so this reaches no node. The
         loss is reported, and the recovery rate changes nothing else.
  3. Twelve more months pass with correlated shocks. A second event is read off the state at the end.

Cash gap: trailing four quarters of capex less operating cash flow, less cash, not below zero.
Not modelled: lenders pulling back from everyone, customers moving to the survivors, Nvidia's lost sales, and
anything at OpenAI (contagion v1).

    python src/contagion2.py              -> results/contagion2_grid.csv, contagion2_summary.csv
    python src/contagion2.py extension    -> results/contagion2_extension.csv: P0 at 10, 15, 20 and 25%, chosen after seeing
                                             the price of Oracle's default insurance (audit A027). Never the headline.
"""
from __future__ import annotations
import itertools
import os
import sys

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

import census
import circular_funding as cf
import hidden_leverage as hl
import hyperscalers as hs
import market as mk

NODES = ["crwv", "orcl", "msft", "googl", "amzn", "meta", "nvda"]
CHOICES = dict(slope=[0.5, 1.0, 2.0], p0=[0.031, 0.07, 0.105], tau=[0.0, 0.5, 1.0], window=[126, 252],
               debt=["D1", "D2"], guarantees=["none", "neocloud"])
CENTRAL = dict(slope=1.0, p0=0.07, tau=0.5, window=252, debt="D1", guarantees="none")
RECOVERY = (0.25, 0.40, 0.60)
EXTENSION_P0 = [0.10, 0.15, 0.20, 0.25]      # the audit's range is 8 to 20%, middle 13% (session 24); 25% is above it
CAP_BP, COST_YEARS, EQUITY_FALL, ROUNDS, PATHS = 1000.0, 5, 0.50, 10, 100_000
GUARANTEE = {"none": {}, "neocloud": {("crwv", "nvda"): 3.5}}      # (first node, guarantor): $B


def call(V, F, sigma, r):
    """Equity as a one-year call on the assets."""
    d1 = (np.log(V / F) + r + sigma ** 2 / 2) / sigma
    return V * norm.cdf(d1) - F * np.exp(-r) * norm.cdf(d1 - sigma)


def dd(V, F, sigma, r):
    return (np.log(V / F) + r - sigma ** 2 / 2) / sigma


def barrier(node: str, s: dict, p0: float) -> float:
    """The asset value, as a multiple of F, at which the node has its event."""
    if node != "orcl":
        return 1.0
    # V_1 < b F with probability p0 from today: ln(V_0/F) + (r - sigma^2/2) + sigma z = ln b
    return float(np.exp(np.log(s["V"] / s["F"]) + s["r"] - s["sigma"] ** 2 / 2 + s["sigma"] * norm.ppf(p0)))


def simulate(first: str, S: dict, corr: pd.DataFrame, c: dict, rng: np.random.Generator, paths: int = PATHS,
             mechanisms: bool = True) -> dict:
    """P(second event within 12 months | first event at `first`), in total and by node, and the drivers."""
    others = [n for n in S if n != first]
    b = {n: barrier(n, S[n], c["p0"]) for n in S}
    s0, tau = S[first], c["tau"]
    rho = corr.loc[others, first].to_numpy()
    C = corr.loc[others, others].to_numpy()
    V = {n: np.full(paths, S[n]["V"], float) for n in others}
    if tau > 0:
        z1 = (np.log(b[first] * s0["F"] / s0["V"]) - (s0["r"] - s0["sigma"] ** 2 / 2) * tau) / (s0["sigma"] * tau ** 0.5)
        z = rho * z1 + rng.multivariate_normal(np.zeros(len(others)), C - np.outer(rho, rho), paths, method="eigh")
        for i, n in enumerate(others):
            s = S[n]
            V[n] = s["V"] * np.exp((s["r"] - s["sigma"] ** 2 / 2) * tau + s["sigma"] * tau ** 0.5 * z[:, i])
    keep = np.ones(paths, bool)
    for n in others:
        keep &= V[n] >= b[n] * S[n]["F"]
    z2 = rng.multivariate_normal(np.zeros(len(others)), C, paths, method="eigh")
    hit, lost_access, bp = {}, {}, {}
    for i, n in enumerate(others):
        s = S[n]
        v, F = V[n].copy(), np.full(paths, s["F"], float)
        cost, shut = np.zeros(paths), np.zeros(paths, bool)
        if mechanisms:
            paid = GUARANTEE[c["guarantees"]].get((first, n), 0.0)
            sr = lambda e: np.maximum(census.K_PRUDENTIAL * s["D"] - (1 - census.K_PRUDENTIAL) * e * (1 - s["lrmes"]), 0)
            base = sr(np.array([s["E"]]))[0]
            for _ in range(ROUNDS):
                v_new = np.maximum(V[n] - paid - cost / 1e4 * (s["due"] + s["gap"]) * COST_YEARS + shut * s["gap"], 1e-6)
                F_new = s["F"] + shut * s["gap"]
                e = call(v_new, F_new, s["sigma"], s["r"])
                cost2 = np.minimum(c["slope"] * np.maximum(sr(e) - base, 0) * 100, CAP_BP)
                shut2 = shut | (e < (1 - EQUITY_FALL) * s["E"])
                done = np.allclose(cost2, cost, atol=0.1) and (shut2 == shut).all() and np.allclose(v_new, v)
                v, F, cost, shut = v_new, F_new, cost2, shut2
                if done:
                    break
        end = v * np.exp(s["r"] - s["sigma"] ** 2 / 2 + s["sigma"] * z2[:, i])
        hit[n] = (end < b[n] * F) & keep
        lost_access[n], bp[n] = float(shut[keep].mean()), float(cost[keep].mean())
    n_keep = keep.sum()
    any_hit = np.any([hit[n] for n in others], axis=0)
    return dict(p_second=float(any_hit.sum() / n_keep), kept=float(keep.mean()), **{f"p_{n}": float(hit[n].sum() / n_keep) for n in others},
                **{f"shut_{n}": lost_access[n] for n in ("crwv", "orcl") if n in others},
                **{f"bp_{n}": bp[n] for n in ("crwv", "orcl") if n in others})


def alone(node: str, S: dict, p0: float) -> float:
    """12-month chance of the node's event from today, with nothing else happening."""
    s = S[node]
    return float(norm.cdf((np.log(barrier(node, s, p0) * s["F"] / s["V"]) - s["r"] + s["sigma"] ** 2 / 2) / s["sigma"]))


def states(debt: str) -> dict:
    H, r, out = pd.read_csv(hl.FILE), hl.risk_free(), {}
    for n in NODES:
        b = hl.balance(n)
        t = hl.totals(n, H)
        F = b["F"] + (0.5 * (b["op_leases"] + t["leases_pv"]) if debt == "D2" else 0.0)
        m = mk.merton(b["E"], b["sigma_E"], F, r)
        f = cf.load_facts(os.path.join(hl.DATA, f"{n}_companyfacts.json"))
        tag = hs.CAPEX_TAG.get(n, "PaymentsToAcquirePropertyPlantAndEquipment")
        capex = cf.quarterly(f, tag)
        if not len(capex):
            capex = cf.quarterly(f, "PaymentsToAcquireProductiveAssets")
        ocf = cf.quarterly(f, hs.OCF_TAG)
        cash = cf.instant(f, "CashAndCashEquivalentsAtCarryingValue")
        gap = max((capex.tail(4).sum() - ocf.tail(4).sum() - cash.iloc[-1]) / 1e9, 0.0)
        out[n] = dict(V=float(m["V"]), sigma=float(m["sigma_V"]), F=F, r=r, E=b["E"], D=t["D2"] if debt == "D2" else b["D1"] + b["op_leases"],
                      lrmes=b["lrmes"], due=b["due"], gap=float(gap))
    return out


def correlations(window: int) -> pd.DataFrame:
    p = pd.concat([mk.prices(hl.TICKERS[n]).rename(n) for n in NODES], axis=1).dropna()
    return np.log(p).diff().dropna().tail(window).corr()


def summarise(G: pd.DataFrame) -> pd.DataFrame:
    """Headline, median, range and percentile, on the registered grid and again without tau = 0. There the first
    node fails with no market move, so the correlation is off by construction (audit A025)."""
    rank = lambda g, h: 100 * ((g.p_second < h.p_second).sum() + 0.5 * (g.p_second == h.p_second).sum()) / len(g)
    out = []
    for first, g in G.groupby("first"):
        h, t = g[g.central].iloc[0], g[g.tau > 0]
        out.append(dict(first=first, headline=h.p_second, median=g.p_second.median(), low=g.p_second.min(), high=g.p_second.max(),
                        percentile=rank(g, h), median_tau_above_0=t.p_second.median(), low_tau_above_0=t.p_second.min(),
                        percentile_tau_above_0=rank(t, h), alone=h.p_alone, correlation_only=h.p_correlation_only, variants=len(g),
                        **{f"loss_recovery_{int(100 * x)}": (1 - x) * {"crwv": 47.505, "orcl": 134.851}[first] for x in RECOVERY}))
    return pd.DataFrame(out)


def run(choices: dict, S: dict, C: dict) -> pd.DataFrame:
    rows = []
    for first in ("crwv", "orcl"):
        for vals in itertools.product(*choices.values()):
            c = dict(zip(choices, vals))
            full = simulate(first, S[c["debt"]], C[c["window"]], c, np.random.default_rng(0))
            corr = simulate(first, S[c["debt"]], C[c["window"]], c, np.random.default_rng(0), mechanisms=False)
            other = "orcl" if first == "crwv" else "crwv"
            rows.append(dict(first=first, **c, central=c == CENTRAL, p_alone=alone(other, S[c["debt"]], c["p0"]),
                             p_correlation_only=corr["p_second"], **full))
    return pd.DataFrame(rows)


def main() -> None:
    S = {d: states(d) for d in CHOICES["debt"]}
    C = {w: correlations(w) for w in CHOICES["window"]}
    if sys.argv[1:] == ["extension"]:
        G = run(dict(CHOICES, p0=EXTENSION_P0), S, C)
        rest = {k: v for k, v in CENTRAL.items() if k != "p0"}
        G["central"] = (G[list(rest)] == pd.Series(rest)).all(axis=1)
        t = G[G.tau > 0].groupby(["first", "p0"]).p_second.agg(["median", "min", "max"])
        E = G[G.central].set_index(["first", "p0"])[["p_alone", "p_correlation_only", "p_second"]].join(t).reset_index()
        E.to_csv("results/contagion2_extension.csv", index=False, float_format="%.4f")
        print(E.round(3).to_string(index=False))
        return
    G = run(CHOICES, S, C)
    G.to_csv("results/contagion2_grid.csv", index=False, float_format="%.4f")
    out = summarise(G)
    out.to_csv("results/contagion2_summary.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 220); pd.set_option("display.max_columns", 40)
    print(pd.DataFrame({n: S["D1"][n] for n in NODES}).T.round(3).to_string())
    print(C[252].round(2).to_string())
    print(out.round(3).to_string(index=False))
    print(G[G.central].T.to_string())
    for k in CHOICES:
        print(G.groupby(["first", k]).p_second.median().unstack().round(3).to_string())


if __name__ == "__main__":
    main()
