"""
A069 (29 Dec 2026): rule (f) of src/booms.py rebuilt in separate code, now that research has run it (results/booms_outside.csv). Data: booms_20261228, FRED part.

    ~/auditenv2/bin/python -B audit/booms/a069_types_check.py > audit/booms/a069_output.txt

1  The count: a type whose last four quarters are 1.5 times those of two years before, nine quarters in a row, none of them 20% below a year earlier. Does one of the next eight fall 20%?
2  Unfinished windows. Research, after seeing the result, counts an unfinished boom if its cut has come and leaves it out if not. That can only push the share up. Kaplan-Meier uses both kinds fairly.
3  How much one start rule matters: 5 to 12 quarters instead of nine; 1.3 to 2 times.
4  Any quarter, boom or not: what a type of investment does anyway.
"""
import csv
rows = [r for r in csv.DictReader(open("data/booms/types.csv"))]
DROP = {"A771RC1Q027SBEA", "B009RC1Q027SBEA", "B010RC1Q027SBEA", "Y001RC1Q027SBEA", "Y033RC1Q027SBEA", "Y034RC1Q027SBEA"}      # totals and the discontinued sum, by hand from BEA table 5.3.5
S = {}
for r in rows:
    if r["id"] in DROP: continue
    q = [(a, float(v)) for a, v in list(csv.reader(open(f"data/booms/types/{r['id']}.csv")))[1:] if v not in ("", ".")]
    lab = lambda d: f"{d[:4]}Q{(int(d[5:7]) + 2) // 3}"; S[r["title"].split("onresidential", 1)[1].strip(": ")] = ([lab(a) for a, _ in q], [v for _, v in q])
print(len(S), "types:", "; ".join(f"{k} from {v[0][0]} to {v[0][-1]}" for k, v in S.items()))
def cases(times=1.5, run=9, ahead=8, cut=.2):
    out = []
    for name, (t, v) in S.items():
        k = 0
        for i in range(len(v)):
            boom = i >= 11 and sum(v[i - 3:i + 1]) >= times * sum(v[i - 11:i - 7]); fell = i >= 4 and v[i] <= (1 - cut) * v[i - 4] + 1e-12
            k = k + 1 if boom and not fell else 0
            if k == run:
                left = min(ahead, len(v) - 1 - i); when = next((j for j in range(1, left + 1) if v[i + j] <= (1 - cut) * v[i + j - 4] + 1e-12), None); out.append((name, t[i], left, when))
    return sorted(out, key=lambda x: x[1])
def shares(c, ahead=8):
    done = [x for x in c if x[2] == ahead]; fin = sum(x[3] is not None for x in done) / len(done) if done else float("nan"); mix = [x for x in c if x[2] == ahead or x[3] is not None]
    s = 1.0
    for j in range(1, ahead + 1):
        risk = [x for x in c if (x[3] or x[2] + 1) >= j and (x[3] is not None or x[2] >= j)]; hit = sum(x[3] == j for x in risk); s *= 1 - hit / len(risk) if risk else 1
    return fin, len(done), sum(x[3] is not None for x in mix) / len(mix) if mix else float("nan"), len(mix), 1 - s, len(c)
print("\n1. EACH BOOM THAT REACHED NINE QUARTERS (type, ninth quarter, quarters seen after it, first 20% fall)")
for x in cases(): print("  ", x)
print("\n2-3. rule                 finished only      research's count now      Kaplan-Meier (all cases)")
for times in (1.3, 1.5, 2.0):
    for run in ((9,) if times != 1.5 else (5, 7, 9, 11, 12)):
        a, n, b, m, k, tot = shares(cases(times, run)); print(f"   {times} times, {run:2} quarters   {a:5.2f} of {n:2}          {b:5.2f} of {m:2}               {k:5.2f} of {tot}")
print("\n4. ANY QUARTER: a 20% fall in one of the next eight")
tot = [(name, sum(any(v[i + j] <= .8 * v[i + j - 4] for j in range(1, 9)) for i in range(12, len(v) - 8)), len(v) - 20) for name, (t, v) in S.items()]
for name, a, n in sorted(tot, key=lambda x: -x[1] / x[2]): print(f"   {name[:62]:62} {a / n:.2f}")
print(f"   all together {sum(a for _, a, _ in tot) / sum(n for *_, n in tot):.3f}")

print("\n5. HOW UNUSUAL IS TODAY'S BOOM IN COMPUTERS? last four quarters against two years before")
t, v = next(x for k, x in S.items() if "Computers" in k); r = {t[i]: sum(v[i - 3:i + 1]) / sum(v[i - 11:i - 7]) for i in range(11, len(v))}
print("   last eight quarters:", {k: round(x, 2) for k, x in list(r.items())[-8:]}); print("   highest by decade:", {d: max((round(x, 2), k) for k, x in r.items() if k[:3] == d) for d in ("196", "197", "198", "199", "200", "201", "202")})

print("\n6. RULES (d) AND (e), SECOND VERSION, ON MADE-UP COMPANIES (the SEC files haven't come, so nothing here was seen)")
import sys; sys.path.insert(0, "src"); import booms as b, pandas as pd, numpy as np
x = pd.DataFrame([dict(cik=1, year=2012, level=2, next=1, after=.88, one=-.5, two=-.12, switch1=False, switch2=True), dict(cik=2, year=2012, level=2, next=2, after=1.76, one=0., two=-.12, switch1=False, switch2=True)])
print("   halved in year one, then an unclear change of tag:", b.judged(x, .1).tolist()[0], "(should be 1: the cut is certain) | only the unclear change:", b.judged(x, .1).tolist()[1])
G = b.giants(); q = G.loc["2026Q3"]; s = q / q.sum(); print(f"   the five in the latest quarter: biggest share {s.max():.0%} ({s.idxmax()}), worth {1 / (s ** 2).sum():.1f} equal companies")
g = np.random.default_rng(1); w = g.pareto(1.1, (20000, 5)) + 1; w /= w.sum(1, keepdims=True); print(f"   random fives from a typical spread of company sizes (Pareto 1.1): the biggest is {np.median(w.max(1)):.0%} of the group, worth {np.median(1 / (w ** 2).sum(1)):.1f} equal companies")
