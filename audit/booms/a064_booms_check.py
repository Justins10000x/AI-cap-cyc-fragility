"""
A064 (28 Dec 2026): are part 2's rules in src/booms.py right, before its data is downloaded? Run from the project root.

    ~/auditenv2/bin/python -B audit/booms/a064_booms_check.py > audit/booms/a064_output.txt

1  Part 1 rebuilt in separate code: seasons and yearly swings redrawn, aimed at analysts' totals.
2  Part 2 asks whether a YEAR fell 20%. Event C asks whether a QUARTER did. On the same made-up futures, how often does each happen, and which yearly cut matches C?
3  company_years() takes one tag a company. Which companies we hold does that cut short?
4  boom_years() on made-up companies, including one that stops spending altogether.
5  episodes() on the five themselves: which quarters does it look at?
6  Double counting among FRED's titles.
7  A count for rule (f) that starts where the present boom will stand at the end of 2026.
Nothing here uses the data part 2 will download.
"""
import glob, json, os, sys, tempfile
from datetime import date
sys.path.insert(0, "src")
import numpy as np, pandas as pd
import booms as b

G = b.giants(); T = G.dropna().sum(axis=1); T = T[T.index <= pd.Period("2026Q3")]
AIMS = {"+6% in 2028": (1100., 1166.), "+10% (newest)": (1080., 1190.), "+12% in 2028": (1100., 1232.), "no growth": None}

print("1. PART 1 REBUILT")
lg = np.log(T.to_numpy()); per = list(T.index); g = {per[i]: lg[i] - lg[i - 1] for i in range(1, len(per))}
ys = [y for y in range(2018, 2026) if all(pd.Period(f"{y}Q{k}") in g for k in (1, 2, 3, 4))]
B = np.array([[g[pd.Period(f"{y}Q{k}")] for k in (1, 2, 3, 4)] for y in ys]); print("   yearly patterns:", ys)
start = [float(T[pd.Period(f"2026Q{k}")]) for k in (1, 2, 3)]
def mine(aim, n=200_000, seed=641):
    r = np.random.default_rng(seed); D = np.concatenate([B[r.integers(len(ys), size=n), 3][:, None], B[r.integers(len(ys), size=n)], B[r.integers(len(ys), size=n)]], axis=1) - B.mean()
    def lev(a, k): return start[2] * np.exp(np.cumsum(D + np.r_[[a] * 5, [k] * 4], axis=1))
    a = k = 0.0
    if aim:                                                                      # two bisections
        for which in (0, 1):
            lo, hi = -1.0, 1.0
            for _ in range(50):
                m = (lo + hi) / 2; L = lev(m, 0) if which == 0 else lev(a, m)
                v = L[:, 1:5].sum(1).mean() if which == 0 else L[:, 5:].sum(1).mean()
                lo, hi = (m, hi) if v < aim[which] else (lo, m)
            if which == 0: a = lo
            else: k = lo
    return np.column_stack([np.tile(start, (n, 1)), lev(a, k)])
for nm, aim in AIMS.items():
    L = mine(aim); mineC = (L[:, 4:] / L[:, :-4] - 1 <= -.2).any(1).mean(); theirs = b.happens(b.paths(T, aim if aim else 0.0)).mean()
    print(f"   {nm:15} mine {mineC:.3f}   research {theirs:.3f}")

print("\n2. A YEAR DOWN 20% IS MUCH RARER THAN A QUARTER DOWN 20%")
print("   aim              C      year -20%  year -15%  year -10%  year -5%   | yearly cut that is as common as C | when C happens, 2028 against 2027: median, share flat or up")
for nm, aim in AIMS.items():
    L = mine(aim); C = (L[:, 4:] / L[:, :-4] - 1 <= -.2).any(1); y = [L[:, i:i + 4].sum(1) for i in (0, 4, 8)]; w = np.minimum(y[1] / y[0], y[2] / y[1]) - 1; q = y[2] / y[1] - 1
    print(f"   {nm:15} {C.mean():.3f}   " + "      ".join(f"{(w <= -c).mean():.3f}" for c in (.2, .15, .1, .05)) + f"      | {np.quantile(w, C.mean()):+.3f} | {np.median(q[C]):+.3f}  {(q[C] >= 0).mean():.2f}")
print("   can a flat 2028 trip C? chance of C by what 2028 does against 2027 (whole-year totals), and how often each comes up")
bands = [(-9, -.2), (-.2, -.1), (-.1, -.05), (-.05, .05), (.05, 9)]; print("   aim              " + "".join(f"{x:>16}" for x in ("down 20%+", "down 10-20%", "down 5-10%", "within 5%", "up 5%+")))
for nm, aim in AIMS.items():
    L = mine(aim); C = (L[:, 4:] / L[:, :-4] - 1 <= -.2).any(1); q = L[:, 8:].sum(1) / L[:, 4:8].sum(1) - 1
    print(f"   {nm:15}  " + "".join(f"{(f'{C[(q > a) & (q <= z)].mean():.2f} of {((q > a) & (q <= z)).mean():.2f}' if ((q > a) & (q <= z)).any() else '-'):>16}" for a, z in bands))
print("   the giants one at a time, whole history: quarter-in-the-year down 20% against the same calendar year down 20% / 10%")
rows = []
for c in G:
    s = G[c].dropna(); Y = s / s.shift(4) - 1; a = s.groupby(s.index.year).agg(["sum", "count"]); a = a[a["count"] == 4]["sum"]; ya = a.pct_change()
    for t in ya.dropna().index:
        k = Y[[p for p in Y.index if p.year == t]]
        rows.append((c, t, k.min() <= -.2, ya[t] <= -.2, ya[t] <= -.1, ya[t] <= -.05))
R = pd.DataFrame(rows, columns=["c", "y", "quarter20", "year20", "year10", "year5"]); print(f"   company-years {len(R)}: a quarter down 20% in {R.quarter20.sum()}, the year down 20% in {R.year20.sum()}, 10% in {R.year10.sum()}, 5% in {R.year5.sum()}")

print("\n3. ONE TAG A COMPANY CUTS SOME COMPANIES SHORT")
def by_year(path):
    f = json.load(open(path))["facts"].get("us-gaap", {}); out = {}
    for t in b.TAGS:
        d = {}
        for u in f.get(t, {}).get("units", {}).get("USD", []):
            if "start" in u:
                s, e = date.fromisoformat(u["start"]), date.fromisoformat(u["end"])
                if 335 <= (e - s).days <= 395:
                    y = date.fromordinal((s.toordinal() + e.toordinal()) // 2).year; d[y] = u["val"]          # near enough to SEC's calendar-year frame; the last filing wins
        out[t] = d
    return out
held = {}
for p in sorted(glob.glob("data/*companyfacts.json")):
    d = by_year(p)
    if any(d.values()): held[os.path.basename(p).replace("_companyfacts.json", "").replace("census_", "")] = d
with tempfile.TemporaryDirectory() as tmp:
    for t in b.TAGS:
        for y in b.YEARS:
            json.dump({"data": [dict(cik=c, val=d[t][y]) for c, d in held.items() if y in d[t]]}, open(f"{tmp}/{t}_CY{y}.json", "w"))
    P = b.company_years(tmp)
def fixed(d):                                                                    # each year: the first tag, else the second
    return {y: d[b.TAGS[0]].get(y, d[b.TAGS[1]].get(y)) for y in b.YEARS if y in d[b.TAGS[0]] or y in d[b.TAGS[1]]}
lost = 0
for c, d in held.items():
    f = fixed(d); have = P.loc[c].dropna() if c in P.index else pd.Series(dtype=float); gone = [y for y in f if y not in have.index]
    if gone: lost += 1; print(f"   {c:6} loses {len(gone):2} years ({gone[0]} to {gone[-1]}), up to ${max(f[y] for y in gone)/1e9:.1f}B in one of them")
print(f"   {lost} of {len(held)} companies held are cut short; their last seen year then counts as 'vanished'")
both = [(c, y, d[b.TAGS[1]][y] / d[b.TAGS[0]][y] - 1) for c, d in held.items() for y in b.YEARS if y in d[b.TAGS[0]] and y in d[b.TAGS[1]] and d[b.TAGS[0]][y]]
print("   years when both tags are given, second against first:", [(c, y, round(x, 3)) for c, y, x in both])

print("\n4. MADE-UP COMPANIES THROUGH boom_years()")
p = pd.DataFrame(np.nan, index=["cut", "steady", "stops at zero", "zero in the second year", "vanishes"], columns=list(b.YEARS))
for k, v in {"cut": [1, 1.5, 2, 1.5, 1.5], "steady": [1, 1.5, 2, 2, 2], "stops at zero": [1, 1.5, 2, 0, 0], "zero in the second year": [1, 1.5, 2, 2, 0], "vanishes": [1, 1.5, 2, np.nan, np.nan]}.items(): p.loc[k, [2010, 2011, 2012, 2013, 2014]] = v
print(b.boom_years(p)[["cik", "year", "worst"]].to_string(index=False))

print("\n5. episodes() ON THE FIVE TOGETHER")
four = T.rolling(4).sum(); r = (four / four.shift(8)).dropna()
print("   last four quarters against two years before:", {str(k): round(v, 2) for k, v in r.tail(9).items()})
ep = b.episodes(T, 1.5); first = [t for t, x in ep][-1]
print("   episodes found:", [(str(t), x) for t, x in ep], f"\n   the present boom starts in {first}, so rule (f) looks at {first + 1} to {first + 8}. Event C looks at 2027Q1 to 2028Q4: quarters {(pd.Period('2027Q1') - first).n} to {(pd.Period('2028Q4') - first).n} after the start")

print("\n6. TITLES: FRED NAMES THE SAME BRANCH IN MORE THAN ONE WAY (titles as FRED shows them; the oil one is confirmed here only for yearly data)")
t = ["Private fixed investment: Nonresidential: Structures: Mining exploration, shafts, and wells", "Private fixed investment in structures: Nonresidential: Mining exploration, shafts, and wells: Petroleum and natural gas",
     "Gross Private Domestic Investment: Fixed Investment: Nonresidential: Equipment: Information Processing Equipment", "Private fixed investment: Nonresidential: Information processing equipment and software: Computers and peripheral equipment",
     "Private fixed investment: Nonresidential: Equipment: Industrial equipment"]
def parts(x): return [q.strip().replace(" and software", "") for q in b.after_nonresidential(x).split(":")]
def lowest(titles):                                                              # a title goes if its last part is an earlier part of another's
    return [x for x in titles if not any(parts(x)[-1] in parts(o)[:-1] for o in titles if o != x)]
print("   all are types:", all(b.is_type(x) for x in t)); short = lambda v: [b.after_nonresidential(x) for x in v]
print("   kept now:   ", short(b.lowest_level(t))); print("   kept if a title goes when its last part sits inside another's:", short(lowest(t)))

print("\n7. THE PROPOSED COUNT FOR RULE (f): ONCE A BOOM HAS RUN NINE QUARTERS, DO THE NEXT EIGHT HOLD A CUT?")
def stages(q, boom=1.5, cut=.2, running=9):                                      # quarters whose boom has already run `running` quarters without a cut, as ours will have by 2026 Q4
    q = q.dropna(); four = q.rolling(4).sum(); on = (four / four.shift(8) >= boom).to_numpy(); y = (q / q.shift(4) - 1).to_numpy(); out = []; k = 0
    for i in range(len(q)):
        k = k + 1 if on[i] and not y[i] <= -cut + 1e-12 else 0
        if k == running and i + 8 < len(q): out.append((q.index[i], bool((y[i + 1:i + 9] <= -cut + 1e-12).any())))
    return out
now = (four / four.shift(8) >= 1.5); k = 0
for t_, v in now.items(): k = k + 1 if v else 0
print(f"   the present boom has run {k} quarters by {now.index[-1]}, so {k + 1} by the end of 2026")
s1 = pd.Series([10.] * 8 + [20.] * 4 + [30.] * 4 + [45.] * 4 + [60.] * 4 + [40.] * 8, index=pd.period_range("2000Q1", periods=32, freq="Q"))
print("   made-up boom that grows four years and then falls by a third: research's rule says", b.episodes(s1, 1.5), "| this one says", stages(s1))
