"""
outside_k.py -- what do outside prices say about event K (CoreWeave or Oracle in serious credit trouble by the end of 2028)? A check of audit A052.

A052 says 0.31 to 0.39. Its upper end rests on one step: on Polymarket "any default by end-2027" costs CoreWeave twice what "bankruptcy" does.
Rules fixed before the first run (experiments/log.csv X063), after reading A052 and both markets' prices:

  1  The comparison group. A052 takes the floor from the safest names (Microsoft, Meta ...; about 0.055). CoreWeave is not a safe name to that crowd. So the floor is
     also taken from AI companies on the same market that sell software or models and are not known for debt: Safe Superintelligence, Cohere, Mistral AI, Thinking Machines,
     Reflection, Cognition, Physical Intelligence, Runway, Midjourney, Perplexity, Fireworks AI, Figure AI, Recursion, Poolside. Their true chance is set at 2% for the year.
     Both floors are removed as A052 does: chance = 1 - (1 - price) / (1 - floor).
  2  The ratio of default to bankruptcy for CoreWeave at end-2027 is redone with each.
  3  To the end of 2028: (a) the ratio of the two hazards stays the same; (b) the gap in points stays the same.
  4  K counts only part of the extra defaults (missed payments and labelled exchanges, not covenant breaches or default ratings): 25%, 50% or 75% of the gap.
  5  Oracle and the link as in A052: 0.08, 0.13, 0.20; correlation 0.3, 0.5, 0.7. Middle and middle half over all cases, each group apart.
  6  A second source: CoreWeave's 5-year default insurance (reported/watchlist_readings.csv, newest). Yearly rate = spread / (1 - recovery), recovery 30% or 40%, held flat
     to the end of 2028, divided by 1.2, 1.5 or 2.0, because insurance costs more than the average loss. (The range is from memory of Hull, Predescu and White, 2005, for B and
     weaker names; I could not open the paper.) It pays on bankruptcy and missed payments at the parent, so it is a little narrower than K.

ADDED 25 December, after the run and the audit's A056: the insurance line is also divided by 3.1, 3.5, 4.4 and 5.0, the medians by rating (Ca-C, Caa, B, Ba) that Berndt, Douglas, Duffie
and Ferguson measured on default insurance itself (NBER 24213, Table 3, as read separately by the audit and Astra). My 1.2 to 2.0 came from a study of bonds.

WHICH WAY I LEAN: my registered 0.25 is below all of this, so a lower outside figure suits me. No odds move before 7 February.

    python3 src/outside_k.py      -> results/outside_k.csv
"""
from __future__ import annotations
import glob
import itertools
import os

import numpy as np
import pandas as pd
from scipy.stats import multivariate_normal, norm

SAFE = ("Microsoft", "Meta", "Alphabet", "Databricks", "D. E. Shaw", "Jane Street", "NVIDIA")          # A052's list, less SpaceX (audit A063: a large borrower)
AI = ("Safe Superintelligence", "Cohere", "Mistral AI", "Thinking Machines", "Reflection", "Cognition", "Physical Intelligence", "Runway", "Midjourney", "Perplexity",
      "Fireworks AI", "Figure AI", "Recursion", "Poolside")
T27, T28 = 1.02, 2.02                      # years from 24 December 2026
FLOOR_BANKRUPT = (0.034, 0.042)            # a year, A052: anything larger makes bankruptcy less likely by 2029 than by 2028
ORACLE, LINK, SHARE = (0.08, 0.13, 0.20), (0.3, 0.5, 0.7), (0.25, 0.5, 0.75)
PRICE_OVER_LOSS = {"divided by 1.2 to 2.0 (bonds)": (1.2, 1.5, 2.0), "divided by 3.1 to 5.0 (insurance itself)": (3.1, 3.5, 4.4, 5.0)}


def either(a: float, b: float, rho: float) -> float:
    """Chance of at least one of two linked events"""
    return a + b - float(multivariate_normal.cdf([norm.ppf(a), norm.ppf(b)], mean=[0, 0], cov=[[1, rho], [rho, 1]]))


def remove(price: float, floor: float, years: float = 1.0) -> float:
    return 1 - (1 - price) / (1 - floor) ** years


def by_2028(d27: float, b27: float, b28: float, how: str) -> float:
    """Any default by end-2028 from the end-2027 pair and bankruptcy by end-2028"""
    if how == "same ratio of hazards":
        return 1 - (1 - b28) ** max(1.0, np.log(1 - d27) / np.log(1 - b27))
    return b28 + max(0.0, d27 - b27)


def insurance(spread_bp: float, recovery: float, ratio: float, years: float = T28) -> float:
    return 1 - float(np.exp(-spread_bp / 1e4 / (1 - recovery) / ratio * years))


def main() -> None:
    f = sorted(glob.glob("data/markets/*.csv"))[-1]
    m = pd.read_csv(f); m = m[m.read_utc == m.read_utc.max()]; m["mid"] = (m.bid + m.ask) / 2
    x = m[m.event == "which-ai-companies-default-before-2028"].sort_values("volume_usd")
    x = x.assign(name=x.question.str.extract(r"Will (.+) default", expand=False)).drop_duplicates("name", keep="last")      # Oracle and Nvidia are listed twice: the busier line
    d = x.set_index("name").mid
    b = {y: float(m[m.question.str.contains(f"CoreWeave announce bankruptcy by December 31, {y}")].mid.iloc[0]) for y in (2027, 2028)}
    ai = d[list(AI)].median()
    floors = {"safest names": d[list(SAFE)].median(), "AI companies without much debt": 1 - (1 - ai) / (1 - 0.02)}
    print(f"prices read {m.read_utc.iloc[0]}. CoreWeave: any default by end-2027 {d['CoreWeave']:.3f}; bankruptcy {b[2027]:.3f} by 2027, {b[2028]:.3f} by 2028")
    print(f"AI companies: middle {ai:.3f}, from {d[list(AI)].min():.3f} to {d[list(AI)].max():.3f}")
    rows = []
    for name, fl in floors.items():
        d27 = remove(d["CoreWeave"], fl)
        print(f"floor from {name}: {fl:.3f}. Default by end-2027 {d27:.3f}, " + ", ".join(f"{d27 / remove(b[2027], a, T27):.2f} times bankruptcy (its floor {a})" for a in FLOOR_BANKRUPT))
        for a, how, sh, o, r in itertools.product(FLOOR_BANKRUPT, ("same ratio of hazards", "same gap"), SHARE, ORACLE, LINK):
            b27, b28 = remove(b[2027], a, T27), remove(b[2028], a, T28)
            c = b28 + sh * (by_2028(d27, b27, b28, how) - b28)
            rows.append(dict(source=f"Polymarket, floor from {name}", coreweave=c, K=either(c, o, r)))
    c = pd.read_csv("reported/watchlist_readings.csv"); c = c[c.indicator == "crwv_cds_5y_bp"].sort_values("date").iloc[-1]
    for (name, ratios), rec, o, r in itertools.product(PRICE_OVER_LOSS.items(), (0.3, 0.4), ORACLE, LINK):
        for ra in ratios:
            p = insurance(float(c.value), rec, ra)
            rows.append(dict(source=f"default insurance, {float(c.value):.0f}bp on {c.date}, {name}", coreweave=p, K=either(p, o, r)))
    R = pd.DataFrame(rows)
    q = lambda x: pd.Series({"low": x.min(), "quarter": x.quantile(.25), "middle": x.median(), "three_quarters": x.quantile(.75), "high": x.max()})
    out = pd.concat({k: R.groupby("source", sort=False)[k].apply(q).unstack() for k in ("coreweave", "K")}, names=["what"]).reset_index()
    out.to_csv("results/outside_k.csv", index=False, float_format="%.3f")
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
