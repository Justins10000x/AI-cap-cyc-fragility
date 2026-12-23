"""
who_moves_first.py -- which says more about investment a year ahead, lenders or profits? (experiments/log.csv X055)

The thesis names two triggers, earnings and credit. This asks which has said more about investment a year ahead since 1973. Rules fixed
before the first run.

  target    log growth of investment over the next four quarters. MAIN: information-processing equipment (Y034). SECOND: all equipment (Y033)
  known     at the end of quarter t: investment growth over the last year, one quarter late; profits growth over the last year, one quarter
            late (CP, nominal); the excess bond premium, the quarter's average (EBP: what lenders charge beyond default risk);
            from 1990, the bank survey (DRTSCILM), the quarter's own reading
  in sample OLS, every regressor in standard deviations, Newey-West errors with 6 lags. Models: own growth; + profits; + lenders; + both
  out       from 1995 Q1, refitted each quarter only on targets already complete; out-of-sample R2 against own growth alone, and a
            Clark-West test (one-sided, Newey-West 4 lags)
  verdict   "lenders" if, in the model with both, EBP has the wrong-signed chance under 5% (negative coefficient) AND adds out of sample while
            profits do not. "earnings" for the mirror image. "both" if both pass both. Otherwise "neither is shown"

Changed after the audit's check (A035, 23 Dec 2026):
  - verdict() now follows the sentence above. It had given "lenders" even though profits also add out of sample.
  - each forecast is fitted on targets five quarters back, not four: investment for quarter t isn't published at the end of t.
  - the order-of-events table is dropped: each warning is on about 30% of the time, so it turns up before any date.
  - new: "same date". The premium for quarter t is known at once and profits come a quarter late, so the main test partly rewards the
    fresher number. Both read one quarter back, and both read in quarter t, show what is left. Description, not part of the verdict.

Overlapping yearly targets leave few independent observations (about 50), and today's revised data are used for investment and profits.

    python3 src/who_moves_first.py     -> results/who_moves_first.csv
"""
from __future__ import annotations
import os

import numpy as np
import pandas as pd

DATA = os.environ.get("DATA_DIR", "data")
TARGETS = {"information-processing equipment": "hist_invest_ipe.csv", "all equipment": "hist_invest_info_equipment.csv"}
OUT_FROM = pd.Period("1995Q1", freq="Q")


def fred(name: str) -> pd.Series:
    s = pd.read_csv(os.path.join(DATA, name), index_col=0, parse_dates=True).iloc[:, 0]
    return pd.to_numeric(s, errors="coerce").dropna()


def quarterly(s: pd.Series) -> pd.Series:
    return s.groupby(pd.PeriodIndex(s.index, freq="Q")).mean()


def ols(y: np.ndarray, X: np.ndarray, lags: int) -> tuple:
    """(coefficients, Newey-West standard errors)"""
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    u = (y - X @ b)[:, None] * X
    S = u.T @ u
    for k in range(1, lags + 1):
        G = u[k:].T @ u[:-k]
        S += (1 - k / (lags + 1)) * (G + G.T)
    A = np.linalg.inv(X.T @ X)
    return b, np.sqrt(np.diag(A @ S @ A))


def frame(target: str, survey: bool = False, profits_lag: int = 1, lenders_lag: int = 0) -> pd.DataFrame:
    inv, cp = quarterly(fred(target)), quarterly(fred("hist_corporate_profits.csv"))
    e = pd.read_csv(os.path.join(DATA, "hist_ebp.csv"), index_col=0, parse_dates=True).ebp
    li, lc = np.log(inv), np.log(cp)
    d = pd.DataFrame(dict(y=li.shift(-4) - li, own=(li - li.shift(4)).shift(1), profits=(lc - lc.shift(4)).shift(profits_lag),
                          lenders=quarterly(e).shift(lenders_lag)))
    if survey:
        d["survey"] = quarterly(fred("hist_sloos_ci_large.csv"))
    return d[d.drop(columns="y").notna().all(axis=1)]


def fit(d: pd.DataFrame, cols: list, lags: int = 6) -> pd.DataFrame:
    x = d.dropna()
    Z = (x[cols] - x[cols].mean()) / x[cols].std()
    b, se = ols(x.y.to_numpy(), np.column_stack([np.ones(len(x)), Z]), lags)
    return pd.DataFrame(dict(coef=b[1:], t=b[1:] / se[1:]), index=cols).assign(n=len(x))


def out_of_sample(d: pd.DataFrame, base: list, more: list) -> dict:
    """Each quarter, fit on rows whose target is already published (five quarters back), forecast the next year."""
    full = d.dropna()
    e0, e1, f0, f1 = [], [], [], []
    for t in full.index[full.index >= OUT_FROM]:
        past = full[full.index <= t - 5]
        p = {}
        for name, cols in (("0", base), ("1", more)):
            X = np.column_stack([np.ones(len(past)), past[cols]])
            b = np.linalg.lstsq(X, past.y.to_numpy(), rcond=None)[0]
            p[name] = float(b[0] + full.loc[t, cols].to_numpy(float) @ b[1:])
        y = full.y[t]
        e0.append(y - p["0"]); e1.append(y - p["1"]); f0.append(p["0"]); f1.append(p["1"])
    e0, e1, f0, f1 = map(np.array, (e0, e1, f0, f1))
    cw = e0 ** 2 - (e1 ** 2 - (f0 - f1) ** 2)
    b, se = ols(cw, np.ones((len(cw), 1)), 4)
    return dict(r2_out=1 - (e1 ** 2).sum() / (e0 ** 2).sum(), clark_west_t=float(b[0] / se[0]), n_out=len(e0))


def verdict(both: pd.DataFrame, lend: dict, prof: dict) -> str:
    out = lambda r: r["r2_out"] > 0 and r["clark_west_t"] > 1.645
    L, P = both.t["lenders"] < -1.96 and out(lend), both.t["profits"] > 1.96 and out(prof)
    return "both" if L and P else "lenders" if L and not out(prof) else "earnings" if P and not out(lend) else "neither is shown"


def main() -> None:
    out = []
    for name, f in TARGETS.items():
        if not os.path.exists(os.path.join(DATA, f)):
            print(f"{name}: {f} isn't in data/ yet"); continue
        d = frame(f)
        both = fit(d, ["own", "profits", "lenders"])
        L, P = out_of_sample(d, ["own"], ["own", "lenders"]), out_of_sample(d, ["own"], ["own", "profits"])
        v = verdict(both, L, P)
        print(f"\n{name}: {d.index[0]} to {d.dropna().index[-1]}. Verdict: {v}")
        print(both.round(3).to_string())
        print(f"  out of sample, added to own growth: lenders R2 {L['r2_out']:+.3f} (t {L['clark_west_t']:.2f}); profits R2 {P['r2_out']:+.3f} (t {P['clark_west_t']:.2f}); {L['n_out']} quarters")
        for c in both.index:
            out.append(dict(target=name, model="own, profits, lenders", term=c, coef=both.coef[c], t=both.t[c], n=both.n[c]))
        for c, r in (("lenders", L), ("profits", P)):
            out.append(dict(target=name, model="out of sample", term=c, coef=r["r2_out"], t=r["clark_west_t"], n=r["n_out"]))
        out.append(dict(target=name, model="verdict", term=v))
        if os.path.exists(os.path.join(DATA, "hist_sloos_ci_large.csv")):
            s = fit(frame(f, survey=True), ["own", "profits", "lenders", "survey"])
            print("  with the bank survey, from 1990"); print(s.round(3).to_string())
            for c in s.index:
                out.append(dict(target=name, model="with bank survey, 1990 on", term=c, coef=s.coef[c], t=s.t[c], n=s.n[c]))
        for label, pl, ll in (("same date, both one quarter back", 1, 1), ("same date, both in the quarter", 0, 0)):
            g = frame(f, profits_lag=pl, lenders_lag=ll)
            b, l, p = fit(g, ["own", "profits", "lenders"]), out_of_sample(g, ["own"], ["own", "lenders"]), out_of_sample(g, ["own"], ["own", "profits"])
            print(f"  {label}: lenders t {b.t['lenders']:.2f}, out {l['r2_out']:+.3f} (t {l['clark_west_t']:.2f}); profits t {b.t['profits']:.2f}, out {p['r2_out']:+.3f} (t {p['clark_west_t']:.2f})")
            for c, r in (("lenders", l), ("profits", p)):
                out.append(dict(target=name, model=label, term=c, coef=b.coef[c], t=b.t[c], n=b.n[c]))
                out.append(dict(target=name, model=label + ", out of sample", term=c, coef=r["r2_out"], t=r["clark_west_t"], n=r["n_out"]))
        now = d.iloc[-1]
        print(f"  now ({d.index[-1]}): own growth {now.own:+.1%}, profits {now.profits:+.1%}, lenders {now.lenders:+.2f}")
    pd.DataFrame(out).to_csv("results/who_moves_first.csv", index=False, float_format="%.4f")


if __name__ == "__main__":
    main()
