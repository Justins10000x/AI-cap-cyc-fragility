"""
A073 (29 Dec 2026): X071 (src/unpaid_bills.py) finds that equipment received but not yet paid for goes with faster spending a quarter later (Meta, 0.39, chance 4%). Is part of that built in?

    ~/auditenv2/bin/python -B audit/unpaid/a073_built_in.py > audit/unpaid/a073_output.txt

x is the unpaid pile over THIS quarter's spending. y is next quarter's yearly growth less THIS quarter's. This quarter's spending is in both: a quarter that is low by accident raises x and raises y.
So x and y can move together even if the pile says nothing.
1  Research's figure rebuilt.
2  The same test with piles that know nothing: a smooth average of past spending in place of the pile; a constant; and 5,000 invented piles that grow and jump about like Meta's but are drawn apart from
   its spending. How high does the correlation come out?
3  The test with the built-in part removed: the pile over the average spending of the four quarters BEFORE this one; and a partial correlation that holds this quarter's growth fixed.
4  The pile against next quarter's growth over THIS quarter's, seasons taken out by comparing yearly growth of the pile with next quarter's yearly growth, given this quarter's.
"""
import sys; sys.path.insert(0, "src")
import numpy as np, pandas as pd, circular_funding as cf, unpaid_bills as ub
from scipy.stats import spearmanr, rankdata
rs = lambda a, b: float(spearmanr(a, b)[0])
def partial(x, y, z):                                                            # Spearman, z held fixed
    a, b, c = (rankdata(v) for v in (x, y, z)); Z = np.column_stack([np.ones(len(c)), c]); e = lambda v: v - Z @ np.linalg.lstsq(Z, v, rcond=None)[0]; return float(np.corrcoef(e(a), e(b))[0, 1])
def turn(x, y, f=rs, gap=4):
    n = len(x); r = f(x, y); o = [f(np.roll(x, k), y) for k in range(gap, n - gap + 1)]; return r, (1 + sum(v >= r - 1e-12 for v in o)) / (1 + len(o))
for co in ("meta", "orcl"):
    F = cf.load_facts(f"data/{co}_companyfacts.json"); u, c = ub.pile(F, ub.SINCE.get(co, "")), ub.spending(F, co)
    i = pd.period_range(min(u.index[0], c.index[0]), c.index[-1], freq="Q"); u, c = u.reindex(i), c.reindex(i); yoy = np.log(c / c.shift(4)); y = yoy.shift(-1) - yoy
    def score(pile, f=rs): r = pile / c; p = pd.DataFrame(dict(x=r - r.shift(1).rolling(4).mean(), y=y, real=u, prev=u.shift(4))).dropna(subset=["x", "y"]); return p
    p = ub.pairs(ub.pile(F, ub.SINCE.get(co, "")), ub.spending(F, co)); idx = p.index
    print(f"\n{co.upper()}, {len(p)} pairs, {idx[0]} to {idx[-1]}")
    r, ch = turn(p.x.to_numpy(), p.y.to_numpy()); print(f"  1. research's test: {r:.2f}, chance {ch:.3f}")
    for nm, fake in (("a pile that is always the average of the four quarters' spending before", c.shift(1).rolling(4).mean()), ("a pile that never changes", pd.Series(1.0, index=i))):
        q = score(fake).loc[idx]; print(f"  2. {nm}: {rs(q.x, q.y):.2f}")
    lu = np.log(u.loc[u.first_valid_index():].dropna()); st = lu.diff().dropna().to_numpy(); g = np.random.default_rng(73); out = []
    for _ in range(5000):
        f = pd.Series(np.exp(np.cumsum(g.choice(st, len(i)))), index=i); q = score(f).loc[idx]; out.append(rs(q.x, q.y))
    out = np.array(out); print(f"     invented piles with no knowledge: middle {np.median(out):.2f}, nine in ten between {np.quantile(out, .05):.2f} and {np.quantile(out, .95):.2f}; as high as the real one in {(out >= r).mean():.0%}")
    base = u / c.shift(1).rolling(4).mean(); z = pd.DataFrame(dict(x=base - base.shift(1).rolling(4).mean(), y=y, now=yoy, next=yoy.shift(-1), pu=np.log(u / u.shift(4)))).dropna(subset=["x", "y", "now"])
    a, ch2 = turn(z.x.to_numpy(), z.y.to_numpy()); print(f"  3. pile over the four quarters before: {a:.2f}, chance {ch2:.3f} ({len(z)} pairs)")
    print(f"     research's x, this quarter's growth held fixed: {partial(p.x, yoy.shift(-1).loc[idx], yoy.loc[idx]):.2f}")
    w = z.dropna(); print(f"  4. the pile's yearly growth against next quarter's growth, this quarter's held fixed: {partial(w.pu, w.next, w.now):.2f} ({len(w)} pairs)")
