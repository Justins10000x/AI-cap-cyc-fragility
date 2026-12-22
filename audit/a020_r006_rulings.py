"""A020: evidence for the audit's two R006 rulings (22 Dec 2026). Independent arithmetic for the gross-cost
bridge; the bias of the accounting rate, and whether that bias DRIFTS (A1 scores direction, so drift matters).
No value of A, and no charge level, is printed: only gaps, and the ratio scaled charge / registered charge.
Run from the repo root:  python -B audit/a020_r006_rulings.py"""
import csv, sys, collections
import numpy as np, pandas as pd
sys.path.insert(0, "src")
import circular_funding as cf, returns
NAME = dict(msft="Microsoft", googl="Alphabet", amzn="Amazon", meta="Meta", orcl="Oracle", crwv="CoreWeave")
LIFE = {r["key"]: float(r["life_years_used"]) for r in csv.DictReader(open("reported/useful_lives.csv", encoding="utf-8"))}
ppe = collections.defaultdict(dict)
for r in csv.DictReader(open("reported/ppe_classes.csv", encoding="utf-8")):
    ppe[r["company"], r["date"]][r["item"]] = float(r["value"]) / 1e3
dep = pd.read_csv("results/depreciation_quarterly.csv"); dep = dep.rename(columns={dep.columns[0]: "period"}) if "period" not in dep else dep
dep["period"] = pd.to_datetime(dep.period)
K = {}
for c in NAME:
    k = returns.capital(cf.load_facts(f"data/{c}_companyfacts.json"), c); k.index = pd.to_datetime(k.index); K[c] = k / 1e9
def near(s, t):
    i = np.argmin(abs((s.index - t).days)); assert abs((s.index[i] - t).days) <= 10, (t, s.index[i]); return float(s.iloc[i])

print("1. Bridge, each node on ONE window (last filed classes; mean of the two filed ends a year or so apart)")
print(f"   {'':10}{'window':>25} {'on net':>8} {'on gross':>9} {'net/gross':>10}")
T = np.zeros(3); absw = 0
for c, n in NAME.items():
    ds = sorted(pd.Timestamp(d) for (co, d), v in ppe.items() if co == n and "servers_network_gross" in v)
    end = ds[-1]; start = min(ds[:-1], key=lambda d: abs((end - d).days - 365))
    q = dep[(dep.company == n) & (dep.period <= end + pd.Timedelta(days=10)) & (dep.period > start + pd.Timedelta(days=10))]
    yrs = (end - start).days / 365.25; rep = q.depreciation.sum() / 1e9 / yrs
    if len(q) != round(yrs * 4): print("   quarters?", n, len(q), yrs)
    g = net = s = 0
    for d in (start, end):
        v = ppe[n, d.strftime("%Y-%m-%d")]; cip = v.get("construction_in_progress", 0)
        gi = v["ppe_gross_total"] - cip; g += gi / 2; s += v["servers_network_gross"] / gi / 2; net += (near(K[c], d) - cip) / 2
    rate = s / LIFE[c] + (1 - s) / 20
    print(f"   {n:10}{start.date()!s:>13}..{end.date()} {net*rate/rep-1:>+8.1%} {g*rate/rep-1:>+9.1%} {net/g:>10.3f}")
    T += (net * rate, g * rate, rep); absw += abs(g * rate - rep)
print(f"   {'all six':10}{'':>25} {T[0]/T[2]-1:>+8.1%} {T[1]/T[2]-1:>+9.1%}    mean absolute node gap on gross {absw/T[2]:.1%}")

print("\n2. Bias of 1/life on net, on A's own base (the INCREASE since end-2022), at each filed date, r = 11%")
print("   B = [net x r + gross x 1/life] / [net x (r + 1/life)], in service only; A(accounting half) is overstated by B")
for n, c in (("Alphabet", "googl"), ("Meta", "meta"), ("Amazon", "amzn")):
    b0 = ppe[n, "2022-12-31"]; g0 = b0["ppe_gross_total"] - b0["construction_in_progress"]; n0 = near(K[c], pd.Timestamp("2022-12-31")) - b0["construction_in_progress"]
    out = []
    for d in sorted(d for (co, d) in ppe if co == n and d > "2023"):
        v = ppe[n, d]; gi = v["ppe_gross_total"] - v["construction_in_progress"]; s = v["servers_network_gross"] / gi
        dg, dn = gi - g0, near(K[c], pd.Timestamp(d)) - v["construction_in_progress"] - n0
        rate = s / LIFE[c] + (1 - s) / 20; out.append((d, (dn * .11 + dg * rate) / (dn * (.11 + rate)), dg / dn))
    print(f"   {n:9}" + "  ".join(f"{d}: B {b:.3f} (gross/net {x:.2f})" for d, b, x in out))
d0 = [(d, v) for (co, d), v in sorted(ppe.items()) if co == "CoreWeave"]
print("   CoreWeave " + "  ".join(f"{d}: gross/net {(v['ppe_gross_total']-v['construction_in_progress'])/(near(K['crwv'],pd.Timestamp(d))-v['construction_in_progress']):.2f}" for d, v in d0))

print("\n3. How fast would B drift if investment slows? Cohort model: 6-year servers 55%, 20-year rest 45%, r 11%, accounting half only")
def path(gs):
    """gross additions grow g per quarter; returns B each quarter"""
    add = np.cumprod(1 + np.array(gs)); Bs = []
    for t in range(len(add)):
        age = np.arange(t, -1, -1) + 0.5; a = add[:t + 1]; G = N = D = 0
        reg = 0
        for w, L in ((.55, 6), (.45, 20)):
            live = age < 4 * L; gross = (a * w * live).sum(); net = (a * w * np.clip(1 - age / (4 * L), 0, None)).sum()
            D += net * .11 + gross / L; reg += net * (.11 + 1 / L)
        Bs.append(D / reg)
    return Bs
hist = [.13] * 15
for lab, fut in (("additions keep growing 13% a quarter", [.13] * 5), ("additions flat from now", [0] * 5), ("additions fall 10% a quarter", [-.10] * 5)):
    b = path(hist + fut)[14:]
    print(f"   {lab:38} B now {b[0]:.3f} -> " + " ".join(f"{x:.3f}" for x in b[1:]) + f"   (drift {((b[-1]/b[0])**.2-1):+.2%} a quarter)")

print("\n4. The hand-entered property notes (reported/ppe_classes.csv) against SEC company facts, where a tag exists")
TAGS = {"ppe_gross_total": ["PropertyPlantAndEquipmentGross", "PropertyPlantAndEquipmentAndFinanceLeaseRightOfUseAssetBeforeAccumulatedDepreciationAndAmortization"],
        "construction_in_progress": ["ConstructionInProgressGross"], "servers_network_gross": []}
ok = bad = none = 0
for c, n in NAME.items():
    f = cf.load_facts(f"data/{c}_companyfacts.json")
    for (co, d), v in sorted(ppe.items()):
        if co != n: continue
        for item, x in v.items():
            vals = {round(u["val"] / 1e9, 3) for t in TAGS[item] for u in f.get(t, {}).get("units", {}).get("USD", []) if u["end"] == d}
            if not vals: none += 1
            elif any(abs(x - y) < 0.0015 for y in vals): ok += 1
            elif item == 'ppe_gross_total' and any(abs(x - v.get('construction_in_progress', 0) - y) < 0.0015 for y in vals):
                ok += 1; print('   note:', n, d, 'the gross tag excludes construction in progress; entered total less CIP matches it')
            else: bad += 1; print("   DIFFERS", n, d, item, "entered", x, "filed", sorted(vals))
print(f"   {ok} match, {bad} differ, {none} have no tag to compare (read from the filing's table only)")
ex = pd.read_csv("results/revenue_adequacy_reconcile_gross.csv").set_index("company"); e = ex.drop(["all six", "Amazon"])
print(f"   research's gross table: all six {ex.gap['all six']:+.1%}; without Amazon {e.straight_on_gross_bn.sum()/e.reported_dep_bn.sum()-1:+.1%}")
