"""
rehearsal.py -- the 7 February update rehearsed on made-up readings, with research's own table (the audit's A059, repeated as it asked), and one of its guesses measured.

A059 found the update too sure of itself when the blocks move together, and proposes a second line with every block's evidence at half weight. How far they move together was a
guess there. Rules fixed before the first run (experiments/log.csv X065), after reading A059 and Astra's AS031:

  A  The test. Research's sealed table (sha256 in forecasts/lr_tables_research.sha256, checked before use) and prior. Worlds are drawn in which each block has exactly the table's
     chances given the future, tied by a common factor and a credit factor, as in A059: links 0 and 0; 0.1 and 0.3 for credit; 0.2 and 0.5. B8 gives no reading. 60,000 worlds each.
     Scored: average penalty (minus the log of the chance given to the true future), and how often it is right when it gives a future 80% or more.
     Weights 100%, 70%, 50%, 30%, and the three strongest blocks. RESEARCH AGREES to the half-weight line if it beats the headline in both linked cases.
  B  The measurement. Four credit blocks have a daily price behind them: broad credit (the US junk spread, B11), private credit (six listed lenders' average price, B14), neocloud
     credit (CoreWeave's shares, B10) and Oracle credit (Oracle's shares, B12). 40-trading-day changes, about the length from the start to the update, each turned so that up is
     worse, ranked and turned to normal scores. The link is the average correlation over the six pairs, from CoreWeave's listing (28 March 2025) on; the three pairs without
     CoreWeave also from December 2023. Then A is run once more with the measured credit link and 0.2 elsewhere.
     It leans high: a price moves with the market every day, a rating or a drawn guarantee doesn't. And prices that move together because the bust has begun are evidence, not noise.
Nothing printed shows what the table says about any block. No real reading is used.

    python3 src/rehearsal.py link                        -> results/rehearsal_link.csv      (needs data/)
    python3 src/rehearsal.py test <research's table>     -> results/rehearsal_test.csv
"""
from __future__ import annotations
import hashlib
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DATA = os.environ.get("DATA_DIR", "data")
LENDERS, STEP = ("arcc", "obdc", "bxsl", "fsk", "gbdc", "main"), 40
CREDIT, NO_READING = ("B9", "B10", "B11", "B12", "B13", "B14", "B15", "B16"), ("B8",)        # A059's list of blocks that share the credit factor
WORST_FIRST = ("stress_more", "stress", "neither", "easing", "on_2plus", "on_1", "on_0")
CASES = (("independent, as the update assumes", 0.0, 0.0), ("a little together", 0.1, 0.3), ("together", 0.2, 0.5))
WEIGHTS = {"as registered": 1.0, "70% weight": 0.7, "half weight": 0.5, "30% weight": 0.3}


def normal_scores(x: pd.Series) -> pd.Series:
    return pd.Series(norm.ppf((x.rank() - 0.5) / len(x)), index=x.index)


def measured_link(series: pd.DataFrame) -> float:
    """Average correlation over the pairs, in normal scores"""
    c = series.dropna().apply(normal_scores).corr().to_numpy()
    return float(c[np.triu_indices(len(c), 1)].mean())


def credit_moves() -> pd.DataFrame:
    """40-day changes, up = worse"""
    px = lambda t: pd.read_csv(os.path.join(DATA, f"{t}_us_d.csv"), parse_dates=["Date"]).set_index("Date").Close
    hy = pd.read_csv(os.path.join(DATA, "hy_spread.csv"), parse_dates=["observation_date"]).set_index("observation_date").iloc[:, 0]
    hy = pd.to_numeric(hy, errors="coerce")
    d = pd.DataFrame({"broad credit": np.log(hy), "private credit": -pd.concat([np.log(px(t)) for t in LENDERS], axis=1).mean(axis=1, skipna=False),
                      "neocloud credit": -np.log(px("crwv")), "Oracle credit": -np.log(px("orcl"))})
    d = d[d["Oracle credit"].notna()]
    d["broad credit"] = d["broad credit"].ffill(limit=3)
    return d.diff(STEP)


def link_range(series: pd.DataFrame, draws: int = 2000, seed: int = 251227) -> tuple:
    """Nine in ten of the links found when whole 40-day stretches are redrawn. Added 27 December after the audit's A060: nine separate periods can't pin the link down."""
    x, r = series.dropna(), np.random.default_rng(seed)
    n = len(x); found = [measured_link(pd.concat([x.iloc[i:i + STEP] for i in r.integers(0, n - STEP + 1, n // STEP)]).reset_index(drop=True)) for _ in range(draws)]
    return float(np.quantile(found, 0.05)), float(np.quantile(found, 0.95))


def link() -> pd.DataFrame:
    m = credit_moves()
    full, three = m.dropna(), m.drop(columns="neocloud credit").dropna()
    rows = [dict(window=f"{x.index[0].date()} to {x.index[-1].date()}", blocks=len(x.columns), separate_periods=len(x) // STEP, link=measured_link(x), **dict(zip(("low", "high"), link_range(x))))
            for x in (full, three, full.drop(columns="neocloud credit"))]
    print(full.apply(normal_scores).corr().round(2).to_string())
    return pd.DataFrame(rows)


def worlds(tables: dict, prior, common: float, credit: float, n: int, rng) -> tuple:
    """(true futures, {block: log likelihood of the state drawn, one row a world}) with the capped likelihoods the update uses"""
    import lr_update as lu
    blocks = sorted({b for b, v in tables if v == "central"} - set(NO_READING))
    F, g, c = rng.choice(3, n, p=prior), rng.standard_normal(n), rng.standard_normal(n)
    out = {}
    for b in blocks:
        t = tables[(b, "central")]; states = [s for s in WORST_FIRST if s in t]
        assert len(states) == len(t), b
        p = np.array([t[s] for s in states]); cut = norm.ppf(np.clip(np.cumsum(p, axis=0), 0, 1 - 1e-12))[:-1]
        extra = credit - common if b in CREDIT else 0.0
        z = np.sqrt(common) * g + np.sqrt(extra) * c + np.sqrt(1 - common - extra) * rng.standard_normal(n)
        out[b] = np.log(np.array([lu.capped(tuple(x)) for x in p]))[(z[:, None] > cut[:, F].T).sum(axis=1)]
    return F, out


def score(F, evidence, prior) -> dict:
    q = np.log(np.array(prior)) + evidence
    q = np.exp(q - q.max(axis=1, keepdims=True)); q /= q.sum(axis=1, keepdims=True)
    top = q.max(axis=1); sure = top >= 0.8
    return dict(penalty=float(-np.log(q[np.arange(len(F)), F]).mean()), sure=float(sure.mean()), says=float(top[sure].mean()) if sure.any() else np.nan,
                right=float((q.argmax(axis=1) == F)[sure].mean()) if sure.any() else np.nan)


def test(path: str, measured: float, n: int = 60_000, seed: int = 251225) -> pd.DataFrame:
    import lr_update as lu
    tables, prior, rows = lu.read_tables(path), lu.PRIORS["research"], []
    strongest = lu.top_blocks(tables)
    for name, common, credit in CASES + (("credit link as measured", 0.2, measured),):
        F, L = worlds(tables, prior, common, credit, n, np.random.default_rng(seed))
        all_ = sum(L.values())
        for w, x in WEIGHTS.items():
            rows.append(dict(case=name, common=common, credit=credit, weight=w, **score(F, x * all_, prior)))
        rows.append(dict(case=name, common=common, credit=credit, weight="three strongest blocks", **score(F, sum(L[b] for b in strongest if b in L), prior)))
        rows.append(dict(case=name, common=common, credit=credit, weight="no update", **score(F, 0 * all_, prior)))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1] == "link":
        out = link(); out.to_csv("results/rehearsal_link.csv", index=False, float_format="%.3f")
    else:
        sealed = open("forecasts/lr_tables_research.sha256").read()
        if hashlib.sha256(open(sys.argv[2], "rb").read()).hexdigest() not in sealed:
            sys.exit("this isn't the table that was sealed")
        out = test(sys.argv[2], float(pd.read_csv("results/rehearsal_link.csv").link.iloc[0])); out.to_csv("results/rehearsal_test.csv", index=False, float_format="%.3f")
    print(out.round(3).to_string(index=False))
