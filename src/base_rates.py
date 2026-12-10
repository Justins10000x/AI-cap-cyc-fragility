"""
base_rates.py -- how often do industry price run-ups end in a crash? (audit proposal R004)

Replicates Greenwood, Shleifer & You (2019, JFE 131(1), "Bubbles for Fama") on Ken French's
Fama-French 49 value-weighted industry portfolios, then scores the current case. The definitions
are the paper's, unchanged (audit/r004_acceptance.md):
  run-up   in month t: 2-year raw return >= 100%, 2-year return net of the market >= 100%, and
           5-year raw return >= 100%; the industry has at least 10 firms
  episode  the first month the run-up condition holds; months within 2 years of that start belong
           to the same episode
  crash    a 40% drawdown from any point in the 2 years after the start (monthly total returns)
The paper reports 40 US episodes 1928-2012, 21 of which crashed (52.5%).

Also:
  unconditional   the share of all industry-months (>= 10 firms) followed by a crash within 2 years
  model           a ridge logistic of crash on characteristics known at the start (run-up size,
                  volatility, acceleration, growth in the number of firms), validated
                  leave-one-decade-out against the training folds' crash share
  current case    Chips (registered), Hardw and Softw (registered secondaries), latest month
  baseline()      the base-rate forecaster for R002, fixed in code (see its docstring)

    python src/base_rates.py
Data: data/french/ff49_monthly.zip and ff_factors_monthly.zip (fetch_data.py).
"""
from __future__ import annotations
import io
import os
import zipfile

import numpy as np
import pandas as pd

DATA = os.environ.get("DATA_DIR", "data")
RUNUP_2Y, NET_2Y, RUNUP_5Y, MIN_FIRMS = 1.0, 1.0, 1.0, 10
CRASH, HORIZON = 0.40, 24
SAMPLE = ("1928-01", "2012-12")
PAPER = dict(episodes=40, crashes=21)       # GSY (2019), Table 1 and text
TOLERANCE = 0.15                            # audit acceptance test, item 1
CURRENT = ["Chips", "Hardw", "Softw"]       # Chips registered; Hardw and Softw registered secondaries
FEATURES = ["net_2y", "vol", "accel", "firm_growth"]


# ------------------------------------------------------------------ data
def parse_french(text: str) -> dict:
    """Ken French CSV text -> {section title: DataFrame of monthly rows (index YYYY-MM periods)}."""
    lines = text.splitlines()
    out, title, i = {}, "", 0
    while i < len(lines):
        s = lines[i]
        if s.startswith(","):                                   # a header row: its title is above
            cols = [c.strip() for c in s.split(",")[1:]]
            rows = []
            i += 1
            while i < len(lines) and lines[i].strip() and lines[i].split(",")[0].strip().isdigit():
                parts = [p.strip() for p in lines[i].split(",")]
                if len(parts[0]) == 6:                          # monthly rows only (annual rows are YYYY)
                    rows.append([parts[0]] + [float(x) for x in parts[1:]])
                i += 1
            if rows:
                df = pd.DataFrame(rows, columns=["ym"] + cols)
                df.index = pd.PeriodIndex(df.pop("ym").map(lambda x: f"{x[:4]}-{x[4:]}"), freq="M")
                out[title or "main"] = df.replace([-99.99, -999.0], np.nan)
            continue
        if s.strip():
            title = s.strip()
        i += 1
    return out


def _read(zip_path: str) -> str:
    z = zipfile.ZipFile(zip_path)
    return z.read(z.namelist()[0]).decode("latin-1")


def load(data_dir: str = None) -> tuple:
    """(industry returns, number of firms, market returns), monthly decimals."""
    d = data_dir or DATA
    ff = parse_french(_read(os.path.join(d, "french", "ff49_monthly.zip")))
    ret = ff["Average Value Weighted Returns -- Monthly"] / 100
    nf = ff["Number of Firms in Portfolios"]
    fac = next(v for v in parse_french(_read(os.path.join(d, "french", "ff_factors_monthly.zip"))).values()
               if "Mkt-RF" in v.columns)
    mkt = (fac["Mkt-RF"] + fac["RF"]) / 100
    return ret, nf, mkt


# ------------------------------------------------------------------ definitions
def index_levels(r: pd.DataFrame) -> pd.DataFrame:
    """Total-return index; a missing month breaks the chain (no filling)."""
    return (1 + r).cumprod()


def runup_table(ret: pd.DataFrame, nf: pd.DataFrame, mkt: pd.Series) -> pd.DataFrame:
    """Long table: one row per industry-month with the paper's run-up inputs, characteristics known at
    t, and the crash outcome over the next HORIZON months."""
    P = index_levels(ret)
    M = (1 + mkt).cumprod().reindex(P.index)
    r2 = P / P.shift(24) - 1
    m2 = M / M.shift(24) - 1
    r5 = P / P.shift(60) - 1
    vol = ret.rolling(24).std() * np.sqrt(12)
    accel = P / P.shift(6) - 1
    fg = nf / nf.shift(24) - 1
    # crash: within t+1..t+24, a close 40% below the running peak since t (t included)
    arr = P.values
    T, K = arr.shape
    crash = np.full((T, K), np.nan)
    for t in range(T - HORIZON):
        w = arr[t:t + HORIZON + 1]
        if np.isnan(w).any(axis=0).all():
            continue
        dd = w / np.fmax.accumulate(w, axis=0) - 1
        ok = ~np.isnan(w).any(axis=0)
        crash[t, ok] = (np.nanmin(dd[:, ok], axis=0) <= -CRASH).astype(float)
    crash = pd.DataFrame(crash, index=P.index, columns=P.columns)
    def long(df, name):
        try:
            return df.stack(future_stack=True).rename(name)
        except TypeError:                                   # pandas < 2.1
            return df.stack(dropna=False).rename(name)
    mkt2 = pd.DataFrame({c: m2 for c in P.columns})
    t = pd.concat([long(r2, "raw_2y"), long(mkt2, "mkt_2y"), long(r5, "raw_5y"), long(nf.reindex(P.index), "n_firms"),
                   long(vol, "vol"), long(accel, "accel"), long(fg, "firm_growth"), long(crash, "crash")], axis=1)
    t.index.names = ["month", "industry"]
    t["net_2y"] = t.raw_2y - t.mkt_2y
    t["runup"] = (t.raw_2y >= RUNUP_2Y) & (t.net_2y >= NET_2Y) & (t.raw_5y >= RUNUP_5Y) & (t.n_firms >= MIN_FIRMS)
    return t.reset_index()


def episodes(t: pd.DataFrame, start: str = SAMPLE[0], end: str = SAMPLE[1]) -> pd.DataFrame:
    """First run-up month per industry; months within 24 of an episode start are the same episode."""
    x = t[t.runup & (t.month >= pd.Period(start, "M")) & (t.month <= pd.Period(end, "M"))]
    out = []
    for ind, g in x.groupby("industry"):
        last = None
        for row in g.sort_values("month").itertuples():
            if last is None or (row.month - last).n >= HORIZON:
                out.append(row._asdict())
                last = row.month
    if not out:
        return x.iloc[0:0].reset_index(drop=True)
    e = pd.DataFrame(out).drop(columns=["Index"], errors="ignore")
    return e.sort_values("month").reset_index(drop=True)


def unconditional(t: pd.DataFrame, start: str = SAMPLE[0], end: str = SAMPLE[1]) -> float:
    x = t[(t.n_firms >= MIN_FIRMS) & (t.month >= pd.Period(start, "M")) & (t.month <= pd.Period(end, "M"))].crash.dropna()
    return float(x.mean())


# ------------------------------------------------------------------ model
def _fit(X: np.ndarray, y: np.ndarray, lam: float = 1.0) -> np.ndarray:
    """Ridge logistic regression (intercept unpenalised) by Newton's method; X is standardised."""
    Z = np.column_stack([np.ones(len(X)), X])
    b = np.zeros(Z.shape[1])
    pen = np.r_[0.0, np.full(X.shape[1], lam)]
    for _ in range(100):
        p = 1 / (1 + np.exp(-Z @ b))
        g = Z.T @ (y - p) - pen * b
        H = -(Z.T * (p * (1 - p))) @ Z - np.diag(pen)
        step = np.linalg.solve(H, g)
        b -= step
        if np.abs(step).max() < 1e-10:
            break
    return b


def _predict(b, X):
    return 1 / (1 + np.exp(-np.column_stack([np.ones(len(X)), X]) @ b))


def standardise(E: pd.DataFrame, ref: pd.DataFrame | None = None) -> tuple:
    ref = E if ref is None else ref
    mu, sd = ref[FEATURES].mean(), ref[FEATURES].std(ddof=0).replace(0, 1)
    return ((E[FEATURES] - mu) / sd).values, mu, sd


def leave_one_decade_out(E: pd.DataFrame, lam: float = 1.0) -> pd.DataFrame:
    """Out-of-sample predictions: each decade's episodes predicted by a model fitted on the others,
    against the other decades' crash share (the 'no-skill' forecast)."""
    E = E.dropna(subset=FEATURES + ["crash"]).copy()
    E["decade"] = E.month.map(lambda p: p.year // 10 * 10)
    E["p_model"], E["p_base"] = np.nan, np.nan
    for dec in E.decade.unique():
        tr, te = E[E.decade != dec], E[E.decade == dec]
        Xtr, mu, sd = standardise(tr)
        b = _fit(Xtr, tr.crash.values, lam)
        E.loc[te.index, "p_model"] = _predict(b, ((te[FEATURES] - mu) / sd).values)
        E.loc[te.index, "p_base"] = tr.crash.mean()
    return E


def brier(p, y) -> float:
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2))


# ------------------------------------------------------------------ the R002 baseline forecaster
def baseline(t: pd.DataFrame, E: pd.DataFrame, industry: str = "Chips", asof: str | None = None) -> dict:
    """Base-rate probability of a 40% drawdown within two years for an industry, as of a month.
    Fixed on 9 Dec 2026, before any question it scores resolves (R002 item 9, R004 item 6):
      - if the paper's run-up condition holds that month: the crash share of all US episodes to date
        (episodes starting at least 24 months earlier, so their outcome is known);
      - otherwise: the industry's OWN unconditional share of months followed by a crash, over the
        same history (amended 11 Dec 2026, audit finding A011, before anything it scores resolved;
        the first version pooled all 49 industries, which understates a volatile industry's risk).
        The pooled rate is reported beside it.
    No model, no tuning: the simplest honest base rate."""
    x = t[t.industry == industry].dropna(subset=["raw_2y"])
    row = x.iloc[-1] if asof is None else x[x.month == pd.Period(asof, "M")].iloc[0]
    known = row.month - HORIZON
    if bool(row.runup):
        past = E[E.month <= known].crash.dropna()
        return dict(industry=industry, month=str(row.month), runup=True, probability=float(past.mean()), n=int(len(past)))
    pooled = t[(t.n_firms >= MIN_FIRMS) & (t.month <= known)].crash.dropna()
    own = x[(x.n_firms >= MIN_FIRMS) & (x.month <= known)].crash.dropna()
    return dict(industry=industry, month=str(row.month), runup=False, probability=float(own.mean()), n=int(len(own)),
                pooled_probability=float(pooled.mean()))


if __name__ == "__main__":
    ret, nf, mkt = load()
    t = runup_table(ret, nf, mkt)
    E = episodes(t)
    n, c = len(E), int(E.crash.sum())
    share = c / n
    ok_n = abs(n / PAPER["episodes"] - 1) <= TOLERANCE
    ok_s = abs(share / (PAPER["crashes"] / PAPER["episodes"]) - 1) <= TOLERANCE
    os.makedirs("results", exist_ok=True)
    E.to_csv("results/base_rates_episodes.csv", index=False)
    print(f"French data through {ret.index[-1]}; sample {SAMPLE[0]} to {SAMPLE[1]}")
    print(f"REPLICATION: {n} episodes (paper 40), {c} crashed = {share:.1%} (paper 52.5%)  "
          f"-> {'PASS' if ok_n and ok_s else 'FAIL'} (tolerance +/-{TOLERANCE:.0%} relative)")
    print("  episodes: " + "; ".join(f"{r.industry} {r.month}{'*' if r.crash == 1 else ''}" for r in E.itertuples()))
    u = unconditional(t)
    print(f"unconditional: {u:.1%} of industry-months are followed by a 40% drawdown within 2 years")
    rows = [dict(item="replication_episodes", value=n, paper=40), dict(item="replication_crashes", value=c, paper=21),
            dict(item="replication_pass", value=bool(ok_n and ok_s), paper=""), dict(item="unconditional_rate", value=u, paper="")]
    if not (ok_n and ok_s):
        print("Replication failed: stopping before any use (acceptance test item 1).")
    else:
        O = leave_one_decade_out(E)
        bm, bb = brier(O.p_model, O.crash), brier(O.p_base, O.crash)
        print(f"leave-one-decade-out ({len(O)} episodes): Brier model {bm:.3f} vs crash share {bb:.3f} "
              f"-> skill {1 - bm / bb:+.1%}")
        rows += [dict(item="oos_brier_model", value=bm, paper=""), dict(item="oos_brier_base", value=bb, paper="")]
        Xall, mu, sd = standardise(E.dropna(subset=FEATURES + ["crash"]))
        Efit = E.dropna(subset=FEATURES + ["crash"])
        b = _fit(Xall, Efit.crash.values)
        print("  coefficients (standardised): " + ", ".join(f"{f} {v:+.2f}" for f, v in zip(["const"] + FEATURES, b)))
        rng = np.random.default_rng(0)
        print("\nCURRENT CASE (latest month in the French data):")
        for ind in CURRENT:
            x = t[t.industry == ind].dropna(subset=["raw_2y"]).iloc[-1]
            base = baseline(t, E, ind)
            line = (f"  {ind:5} {x.month}: 2-year {x.raw_2y:+.0%} (net of market {x.net_2y:+.0%}), 5-year {x.raw_5y:+.0%}, "
                    f"{int(x.n_firms)} firms -> ")
            if not bool(x.runup):
                line += (f"no run-up by the paper's definition; base rate = its own unconditional rate "
                         f"{base['probability']:.1%} (all industries pooled {base['pooled_probability']:.1%})")
            else:
                xi = ((pd.DataFrame([x])[FEATURES] - mu) / sd).values
                boots = []
                for _ in range(500):
                    s = Efit.sample(len(Efit), replace=True, random_state=int(rng.integers(1e9)))
                    Xs, ms, ss = standardise(s)
                    boots.append(_predict(_fit(Xs, s.crash.values), ((pd.DataFrame([x])[FEATURES] - ms) / ss).values)[0])
                line += (f"RUN-UP; episode crash share {base['probability']:.0%}; model {_predict(b, xi)[0]:.0%} "
                         f"(90% interval {np.percentile(boots, 5):.0%}-{np.percentile(boots, 95):.0%})")
            print(line)
            rows.append(dict(item=f"current_{ind}", value=base["probability"], paper=f"runup={base['runup']} {base['month']}"))
    pd.DataFrame(rows).to_csv("results/base_rates_summary.csv", index=False)
    print("\nwrote results/base_rates_episodes.csv, results/base_rates_summary.csv")
