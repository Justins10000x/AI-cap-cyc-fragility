"""
a035_check.py -- the statistics in src/who_moves_first.py (X055), checked on the target it has already run on (all equipment, snapshot 20261218).

1 rebuild the t values and the Clark-West test in other code   2 publication timing   3 the verdict rule against its own text
4 what the result leans on   5 a placebo: the lender series shifted in time   6 the order-of-events table against how often each warning is on

    python3 -B audit/who_first/a035_check.py
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import who_moves_first as w  # noqa: E402

F = w.TARGETS["all equipment"]
C3 = ["own", "profits", "lenders"]


def nw_loops(y, X, L):
    """Newey-West written out observation by observation"""
    b = np.linalg.solve(X.T @ X, X.T @ y)
    e = y - X @ b
    n, k = X.shape
    S = np.zeros((k, k))
    for t in range(n):
        for s in range(max(0, t - L), min(n, t + L + 1)):
            S += (1 - abs(t - s) / (L + 1)) * e[t] * e[s] * np.outer(X[t], X[s])
    A = np.linalg.inv(X.T @ X)
    return b, np.sqrt(np.diag(A @ S @ A))


def oos(d, base, more, gap=4, start=w.OUT_FROM, drop=None):
    full = d.dropna()
    r = []
    for t in full.index[full.index >= start]:
        p = full[full.index <= t - gap]
        f = []
        for cols in (base, more):
            X = np.column_stack([np.ones(len(p))] + [p[c] for c in cols])
            b = np.linalg.lstsq(X, p.y.to_numpy(), rcond=None)[0]
            f.append(b[0] + sum(b[i + 1] * full.at[t, c] for i, c in enumerate(cols)))
        r.append((t, full.at[t, "y"], *f))
    r = pd.DataFrame(r, columns=["t", "y", "f0", "f1"]).set_index("t")
    if drop is not None:
        r = r[~r.index.isin(drop)]
    a, b = (r.y - r.f0) ** 2, (r.y - r.f1) ** 2
    cw = (a - b + (r.f0 - r.f1) ** 2).to_numpy()
    m, se = nw_loops(cw, np.ones((len(cw), 1)), 4)
    return 1 - b.sum() / a.sum(), m[0] / se[0], len(r)


def ts(d, lags=6, cols=C3):
    x = d.dropna()
    Z = (x[cols] - x[cols].mean()) / x[cols].std()
    b, se = nw_loops(x.y.to_numpy(), np.column_stack([np.ones(len(x)), Z]), lags)
    return pd.Series(b[1:] / se[1:], index=cols), pd.Series(b[1:], index=cols), len(x)


def line(label, d, lags=6):
    t, b, n = ts(d, lags)
    print(f"   {label:52s} lenders {b.lenders*100:+.1f} pts t {t.lenders:5.2f} | profits {b.profits*100:+.1f} pts t {t.profits:5.2f} | n {n}")


def main() -> None:
    d = w.frame(F)
    x = d.dropna()
    print("0. Sample", x.index[0], x.index[-1], "rows", len(x), "gaps", int((np.diff(x.index.asi8) != 1).sum()))
    print("1. Rebuilt")
    print("   theirs: t", w.fit(d, C3).t.round(3).to_dict()); print("   mine:   t", ts(d)[0].round(3).to_dict())
    for nm in ("lenders", "profits"):
        q = w.out_of_sample(d, ["own"], ["own", nm]); m = oos(d, ["own"], ["own", nm])
        print(f"   {nm}: theirs R2 {q['r2_out']:.4f} t {q['clark_west_t']:.3f} n {q['n_out']}; mine {m[0]:.4f} {m[1]:.3f} {m[2]}")
    print("2. Timing. At the end of quarter t, quarter t's investment isn't published, so the newest usable target ends in t-1 (gap 5, not 4)")
    lag = d.assign(lenders=d.lenders.shift(1))
    for nm in ("lenders", "profits"):
        print(f"   {nm}: gap 4 {oos(d, ['own'], ['own', nm])[0]:+.3f}, gap 5 %+.3f (t %.2f)" % oos(d, ["own"], ["own", nm], 5)[:2])
    print("   lenders one quarter older, as profits are: R2 %+.3f t %.2f" % oos(lag, ["own"], ["own", "lenders"], 5)[:2]); line("lenders one quarter older", lag)
    even = d.assign(profits=d.profits.shift(-1))
    line("profits one quarter newer (not public then)", even)
    print("   both from the same quarter, profits not public yet: lenders R2 %+.3f t %.2f;" % oos(even, ["own"], ["own", "lenders"], 5)[:2], "profits R2 %+.3f t %.2f" % oos(even, ["own"], ["own", "profits"], 5)[:2])
    li = np.log(w.quarterly(w.fred(F)))
    print("   when the lender effect lands, growth in each single quarter after t (points, t):", end=" ")
    for h in range(1, 7):
        y = (li.shift(-h) - li.shift(-h + 1)).reindex(d.index)
        t_, b_, _ = ts(d.assign(y=y), 6)
        print(f"+{h}: {b_.lenders*100:+.1f} ({t_.lenders:.1f}), profits {b_.profits*100:+.1f} ({t_.profits:.1f});", end=" ")
    print()
    print("3. The verdict. Its text: 'lenders' if EBP passes in sample AND adds out of sample WHILE PROFITS DO NOT; 'both' if both pass both; otherwise 'neither is shown'")
    L, P = oos(d, ["own"], ["own", "lenders"]), oos(d, ["own"], ["own", "profits"])
    ok = lambda r: r[0] > 0 and r[1] > 1.645
    t = ts(d)[0]
    lit = "lenders" if t.lenders < -1.96 and ok(L) and not ok(P) else "earnings" if t.profits > 1.96 and ok(P) and not ok(L) else "both" if t.lenders < -1.96 and t.profits > 1.96 and ok(L) and ok(P) else "neither is shown"
    print(f"   profits add out of sample on this rule: {ok(P)}. Code says: {w.verdict(w.fit(d, C3), dict(r2_out=L[0], clark_west_t=L[1]), dict(r2_out=P[0], clark_west_t=P[1]))}. The text, read literally: {lit}")
    print("   the direct test, what each adds once the other is in: profits on top of lenders R2 %+.3f t %.2f;" % oos(d, ["own", "lenders"], C3, 5)[:2], "lenders on top of profits R2 %+.3f t %.2f" % oos(d, ["own", "profits"], C3, 5)[:2])
    print("   against a plain average, not own growth: own %+.3f;" % oos(d, [], ["own"], 5)[0], "lenders %+.3f t %.2f;" % oos(d, [], ["lenders"], 5)[:2], "profits %+.3f t %.2f" % oos(d, [], ["profits"], 5)[:2])
    print("4. What it leans on")
    for k in (3, 6, 8, 12, 16):
        line(f"Newey-West with {k} lags", d, k)
    P_ = lambda s: pd.Period(s, freq="Q")
    line("without quarters whose year touches 2008-09", d[(d.index < P_("2007Q1")) | (d.index > P_("2009Q4"))])
    line("1973 to 1994", d[d.index < P_("1995Q1")]); line("1995 on", d[d.index >= P_("1995Q1")]); line("2010 on", d[d.index >= P_("2010Q1")])
    gone = pd.period_range("2007Q1", "2009Q4", freq="Q")
    for nm in ("lenders", "profits"):
        print(f"   out of sample, forecasts made 2007-09 left out: {nm} R2 %+.3f t %.2f n %d" % oos(d, ["own"], ["own", nm], 5, drop=gone))
    for s in ("1985Q1", "2000Q1", "2005Q1", "2010Q1"):
        print(f"   out of sample from {s}: lenders %+.3f t %.2f;" % oos(d, ["own"], ["own", "lenders"], 5, P_(s))[:2], "profits %+.3f t %.2f" % oos(d, ["own"], ["own", "profits"], 5, P_(s))[:2])
    print("5. Placebo: slide each series round the calendar by 8 quarters or more and refit")
    n = len(x)
    for nm in ("lenders", "profits"):
        v, T, R = x[nm].to_numpy(), [], []
        for k in range(8, n - 7):
            z = x.assign(**{nm: np.roll(v, k)})
            T.append(w.fit(z, C3).t[nm]); R.append(w.out_of_sample(z, ["own"], ["own", nm]))
        T, r2, cw = np.array(T), np.array([r["r2_out"] for r in R]), np.array([r["clark_west_t"] for r in R])
        real = ts(d)[0][nm]; o = oos(d, ["own"], ["own", nm])
        print(f"   {nm}: |t| > 1.96 in {np.mean(abs(T) > 1.96):.0%} of {len(T)} shifts; as strong as the real {real:.2f} in {np.mean((T <= real) if real < 0 else (T >= real)):.1%}; R2 as high in {np.mean(r2 >= o[0]):.1%}; Clark-West over 1.645 in {np.mean(cw > 1.645):.0%}, as high in {np.mean(cw >= o[1]):.1%}")
    print("6. Order of events: how often would each warning be found in ANY 24-month window?")
    print(w.order(F).to_string(index=False))
    e = pd.read_csv(Path(w.DATA) / "hist_ebp.csv", index_col=0, parse_dates=True).ebp; e.index = e.index.to_period("M")
    le = (e >= e.shift(1).rolling(12).min() + .5)[lambda s: s.index >= pd.Period("1974-01", "M")]
    cp = w.fred("hist_corporate_profits.csv"); q = cp < cp.shift(4); q.index = pd.PeriodIndex(q.index, freq="Q").asfreq("M", how="end")
    q = q[q.index >= pd.Period("1974-01", "M")]
    ms = pd.period_range("1976-01", e.index[-1], freq="M")
    for lab, s in (("lenders", le), ("profits", q)):
        got = [next(((m - i).n for i in s[(s.index >= m - 24) & (s.index <= m)].index if s[i]), None) for m in ms]
        have = [g for g in got if g is not None]
        print(f"   {lab}: on {s.mean():.0%} of the time; found in {len(have) / len(got):.0%} of windows, median {np.median(have):.0f} months before")


if __name__ == "__main__":
    main()
