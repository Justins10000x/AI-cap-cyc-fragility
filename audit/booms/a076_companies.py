"""
A076 (31 Dec 2026): rules (d) and (e) of src/booms.py on the SEC files (booms_20261229), rebuilt in separate code. Research's rules were committed first; Astra (AS047) has rebuilt them too.

    ~/auditenv2/bin/python -B audit/booms/a076_companies.py > audit/booms/a076_output.txt

1  The registered lines: companies and random groups of five, a year down 10% (main) and 20%.
2  By boom year, and how many companies stand behind each.
3  ADDED AFTER SEEING 1. History's booms include many that were already over. Ours has plans for another big year: analysts have the five up by about a third in 2027. So: given that the next year grew by 20% or
   more, how often did the year after fall 10%? That is the fairer match for event C today.
4  ADDED. Leave out companies that bought their growth or changed shape: the boom must be no more than five times, and the company at least 1bn two years before.
5  ADDED. The same for the largest: 5bn and 10bn a year or more.
"""
import json, sys
import numpy as np
Y = range(2009, 2026); A, B = "PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"
V, NAME, TAG = {}, {}, {}
for t in (B, A):                                                                  # the first tag overwrites the second where both exist
    for y in Y:
        for r in json.load(open(f"data/booms/{t}_CY{y}.json"))["data"]:
            V.setdefault(r["cik"], {})[y] = r["val"] / 1e9; TAG.setdefault(r["cik"], {})[y] = t; NAME[r["cik"]] = r["entityName"]
print(f"{len(V)} filers")
def doubles():
    seen = {}
    for c, d in V.items():
        for y, v in d.items():
            if v >= .1: seen.setdefault((y, v), []).append(c)
    n = {}
    for ids in seen.values():
        ids = sorted(ids)
        for i, a in enumerate(ids):
            for b in ids[i + 1:]: n[a, b] = n.get((a, b), 0) + 1
    out = set()
    for (a, b), k in sorted(n.items()):
        both = sum(1 for y in V[a] if y in V[b] and V[a][y] >= .1 and V[b][y] >= .1)
        if k >= 2 and 2 * k >= both and a not in out and b not in out: out.add(b if len(V[a]) >= len(V[b]) else a)
    return out
D = doubles(); print(f"left out as double filers: {len(D)}")
def booms(times=2., least=1., most=None, before=0.):
    rows = []
    for c, d in V.items():
        if c in D: continue
        for y in range(2011, 2024):
            if y in d and y - 2 in d and d[y] >= least and d[y - 2] > before and d[y] >= times * d[y - 2] and (most is None or d[y] <= most * d[y - 2]):
                a, b, e = d[y], d.get(y + 1), d.get(y + 2); g1 = b / a - 1 if b is not None else None; g2 = e / b - 1 if b and e is not None else None
                rows.append((c, y, a, b, e, g1, g2, b is not None and TAG[c][y] != TAG[c][y + 1], e is not None and b is not None and TAG[c][y + 1] != TAG[c][y + 2]))
    return rows
def verdict(r, cut):
    _, _, _, _, _, g1, g2, s1, s2 = r; near = lambda g, s: s and g is not None and abs(g + cut) < .06
    if (g1 is not None and g1 <= -cut + 1e-12 and not near(g1, s1)) or (g2 is not None and g2 <= -cut + 1e-12 and not near(g2, s2)): return 1
    if near(g1, s1) or near(g2, s2) or g1 is None or g2 is None: return None
    return 0
def rate(rows, cut):
    x = [(r[0], verdict(r, cut)) for r in rows]; k = [(c, v) for c, v in x if v is not None]
    if not k: return float("nan"), float("nan"), 0, len(x)
    m = np.mean([v for _, v in k]); e = {}
    for c, v in k: e[c] = e.get(c, 0) + v - m
    return m, np.sqrt(sum(v * v for v in e.values())) / len(k), len(k), len(x) - len(k)
def fives(rows, cut, n=40_000, seed=76, test=None):
    by = {}
    for r in rows:
        if r[3] is not None and r[4] is not None: by.setdefault(r[1], []).append(r[2:5])
    by = {y: np.array(v, float) for y, v in by.items() if len(v) >= 10}; ys = list(by); w = np.array([len(by[y]) for y in ys], float); g = np.random.default_rng(seed); hit = tot = 0
    for y in g.choice(len(ys), n, p=w / w.sum()):
        a, b, e = by[ys[y]][g.choice(len(by[ys[y]]), 5, replace=False)].sum(0)
        if test == "grew" :
            if b / a - 1 < .2: continue
            tot += 1; hit += e / b - 1 <= -cut
        else: tot += 1; hit += min(b / a, e / b) - 1 <= -cut
    return hit / tot if tot else float("nan"), tot
M = booms()
print("\n1. THE REGISTERED LINES                       year down 10%                 year down 20%")
for nm, r in (("doubled in two years, 1bn or more", M), ("three times (closest to today)", booms(3.)), ("10bn or more", booms(least=10.))):
    a, b = rate(r, .1), rate(r, .2); print(f"   {nm:36} {a[0]:.3f} (error {a[1]:.3f}, {a[2]} cases)   {b[0]:.3f} (error {b[1]:.3f}, {b[2]} cases); not seen or unclear {a[3]}; companies {len({x[0] for x in r})}")
e10, e20 = fives(M, .1), fives(M, .2); print(f"   random fives                         {e10[0]:.3f}                         {e20[0]:.3f}")
print("\n2. BY BOOM YEAR, 10% line:", {y: (round(rate([r for r in M if r[1] == y], .1)[0], 2), rate([r for r in M if r[1] == y], .1)[2]) for y in range(2011, 2024)})
print("\n3. GIVEN THAT THE NEXT YEAR GREW 20% OR MORE, how often did the year after fall?")
for nm, r in (("doubled", M), ("three times", booms(3.)), ("doubled, 5bn or more", booms(least=5.))):
    g = [x for x in r if x[5] is not None and x[6] is not None and x[5] >= .2]
    print(f"   companies, {nm:22} down 10%: {np.mean([x[6] <= -.1 for x in g]):.2f}   down 20%: {np.mean([x[6] <= -.2 for x in g]):.2f}   of {len(g)} cases, {len({x[0] for x in g})} companies")
for cut in (.1, .2): x = fives(M, cut, test="grew"); print(f"   random fives whose total grew 20% or more: down {cut:.0%} in {x[0]:.2f} of {x[1]}")
print("\n4. NO MORE THAN FIVE TIMES, AND 1bn OR MORE TWO YEARS BEFORE"); r = booms(most=5., before=1.); a, b = rate(r, .1), rate(r, .2); print(f"   {a[0]:.3f} and {b[0]:.3f}, {a[2]} cases; random fives {fives(r, .1)[0]:.3f} and {fives(r, .2)[0]:.3f}")
print("\n5. THE LARGEST");
for least in (5., 10.): r = booms(least=least); a, b = rate(r, .1), rate(r, .2); print(f"   {least:.0f}bn or more: {a[0]:.2f} and {b[0]:.2f}, {a[2]} cases:", sorted({f"{NAME[x[0]][:22]} {x[1]}" for x in r})[:40])
print("\n6. HOW SOFT ARE 3 AND 4?")
from collections import Counter
r = booms(most=5., before=1.); c = Counter(x[1] for x in r if x[4] is not None); print("   part 4's fives can only come from years with ten or more such companies:", {y: n for y, n in sorted(c.items()) if n >= 10} or "none", "of", dict(sorted(c.items())))
quiet = [x for x in M if x[1] not in (2014, 2015, 2018)]; print(f"   without the boom years 2014, 2015 (oil) and 2018 (Covid in its window): companies {rate(quiet, .1)[0]:.2f} and {rate(quiet, .2)[0]:.2f}, fives {fives(quiet, .1)[0]:.2f} and {fives(quiet, .2)[0]:.2f}, fives that grew 20% first {fives(quiet, .1, test='grew')[0]:.2f} and {fives(quiet, .2, test='grew')[0]:.2f}")
ids = sorted({x[0] for x in M}); by = {i: [x for x in M if x[0] == i] for i in ids}; g = np.random.default_rng(6); out = {.1: [], .2: []}
for _ in range(200):
    pick = [y for i in g.choice(ids, len(ids)) for y in by[i]]
    for cut in out: out[cut].append(fives(pick, cut, n=1500, seed=int(g.integers(1e9)), test="grew")[0])
print("   fives that grew 20% first, companies redrawn, middle nine in ten:", {f"{k:.0%}": (round(float(np.quantile(v, .05)), 2), round(float(np.quantile(v, .95)), 2)) for k, v in out.items()})
print("   the giants themselves are in the sample:", sorted({(NAME[x[0]][:18], x[1], None if x[5] is None else round(x[5], 2), None if x[6] is None else round(x[6], 2)) for x in M if x[0] in (789019, 1652044, 1288776, 1018724, 1326801, 1341439)}))
