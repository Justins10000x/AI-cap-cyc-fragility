"""
A070 (29 Dec 2026): the parts of src/booms.py added after A069, tested on made-up companies before the SEC files arrive. None of the real files is here.

    ~/auditenv2/bin/python -B audit/booms/a070_ready_check.py > audit/booms/a070_output.txt

1  doubles(): does it find parents and subsidiaries, and leave strangers alone?
2  groups_range(): when companies are redrawn, one can be drawn twice and land twice in a group of five, which then offsets less. Does that shift the range? 40 invented worlds where the truth is known.
3  judged() and kaplan_meier() against hand-worked answers.
"""
import sys; sys.path.insert(0, "src")
import numpy as np, pandas as pd, booms as b
Y = list(b.YEARS); r = np.random.default_rng(70)

print("1. DOUBLE FILERS")
p = pd.DataFrame(np.nan, index=range(1, 9), columns=Y)
p.loc[1] = 2.0 + np.arange(len(Y)) * .1                                            # parent
p.loc[2] = p.loc[1]; p.loc[2, 2009:2015] = np.nan                                  # files the same accounts from 2016
p.loc[3] = p.loc[1] * .97                                                          # subsidiary whose figure is a little smaller
p.loc[4] = 5.0 + np.arange(len(Y)) * .2; p.loc[5] = p.loc[4]; p.loc[6] = p.loc[4]  # three filers of one set of accounts
p.loc[7, 2012] = 2.3; p.loc[8, 2020] = 1.0                                         # one shared figure only
print("   left out:", b.doubles(p), "(should be 2, 5 and 6; 3 can't be found this way, and 7 must stay)")
big = pd.DataFrame(np.round(r.lognormal(-2, 2, (6000, len(Y))), 3), columns=Y); print(f"   6,000 strangers with figures rounded to the million: {len(b.doubles(big))} left out by chance")

size = r.lognormal(-2, 2, (6000, 1)); real = pd.DataFrame(np.round(size * np.exp(np.cumsum(r.normal(.02, .2, (6000, len(Y))), 1)), 3), columns=Y); d = b.doubles(real)
print(f"   the same when each company keeps its size from year to year: {len(d)} left out, {int((real.loc[d] >= 1).any(axis=1).sum())} of them having reached 1bn")
def pairs(p, least=.1, share=.5):                                                  # the condition proposed: a match in at least half of the years both report
    x = p.stack(); x = x[x >= least]; same = {}
    for _, g in x.groupby([x.index.get_level_values(1), x]):
        ids = sorted(g.index.get_level_values(0))
        for i, a in enumerate(ids):
            for c in ids[i + 1:]: same[a, c] = same.get((a, c), 0) + 1
    n = p.notna(); return [k for k, v in same.items() if v >= 2 and v >= share * (n.loc[k[0]] & n.loc[k[1]]).sum()]
print(f"   with a match in half of the shared years required: strangers {len(pairs(big))} and {len(pairs(real))}; the real doubles above are still found: {pairs(p)}")

print("\n2. THE RANGE FOR GROUPS OF FIVE")
def world(rng, n=120, years=(2012, 2015, 2018, 2021)):
    rows = []
    for c in range(n):
        lean = rng.normal(0, .15)
        for y in rng.choice(years, rng.integers(1, 3), replace=False):
            a = rng.pareto(1.3) + 1; one = np.exp(rng.normal(.02 + lean, .35)); two = np.exp(rng.normal(.02 + lean, .35)); rows.append(dict(cik=c, year=y, level=a, next=a * one, after=a * one * two, one=one - 1, two=two - 1, switch1=False, switch2=False))
    return pd.DataFrame(rows)
truth = np.mean([(b.groups(world(np.random.default_rng(9000 + k), n=2000), n=2000, seed=k) <= -.1).mean() for k in range(12)])
inside, shift, wide = 0, [], []
for k in range(40):
    w = world(np.random.default_rng(k)); point = (b.groups(w, n=4000, seed=k) <= -.1).mean(); lo, hi = b.groups_range(w, .1, draws=60, seed=k)
    inside += lo <= truth <= hi; shift.append((lo + hi) / 2 - point); wide.append(hi - lo)
print(f"   the truth is {truth:.3f}. It falls inside the range in {inside} of 40 worlds (nine in ten would be 36). The middle of the range sits {np.mean(shift):+.3f} from the estimate; the range is {np.mean(wide):.2f} wide")

print("\n3. HAND-WORKED CASES")
x = pd.DataFrame([dict(cik=i, one=o, two=t, switch1=a, switch2=c) for i, (o, t, a, c) in enumerate([(-.5, -.12, False, True), (0, -.12, False, True), (-.12, .1, True, False), (-1, np.nan, False, False), (.1, np.nan, False, False), (.1, .1, False, False)])])
print("   judged at 10%:", b.judged(x, .1).tolist(), "should be [1, nan, nan, 1, nan, 0]")
c = [(8, None), (8, None), (3, None), (8, 2), (5, 4)]; print(f"   Kaplan-Meier: {b.kaplan_meier(c):.4f}, by hand {1 - (4 / 5) * (2 / 3):.4f}")
