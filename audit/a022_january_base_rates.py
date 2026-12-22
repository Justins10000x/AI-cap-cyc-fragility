"""Base rates for the audit's January 2027 macro questions (registered 22 Dec 2026). Rule of succession (k+1)/(n+2) over every
reading since January 2012; one sample window for all, chosen before the counts. Read-only.
    python -B audit/a022_january_base_rates.py
SLOOS history: FRED DRTSCILM, DRSDCILM, SUBLPDRCSC, read through a page fetch on 22 Dec 2026 (the shell can't reach FRED)."""
import csv
def col(path, i):
    return [(r[0], float(r[i])) for r in list(csv.reader(open(path)))[1:] if r[i] not in ("", ".")]
def chg(path):
    v = col(path, 1); return [round((b[1] / a[1] - 1) * 100, 1) for a, b in zip(v, v[1:]) if b[0] >= "2012"]
def out(name, xs, f):
    k = sum(map(f, xs)); n = len(xs); print(f"{name:26} {k:3} of {n:3}  base {(k+1)/(n+2):.3f}   last 8: {sum(map(f, xs[-8:]))}"); return k, n
o, q = chg("data/hist_orders_core_capex.csv"), chg("data/hist_invest_info_equipment.csv")
S = "audit/sloos_history_2026-12-22.csv"; a, d, c = ([v for _, v in col(S, i)] for i in (1, 2, 3))
R = {}
for n, xs, f in (("DG-1226-CORE-UP", o, lambda x: x > 0), ("DG-1226-CORE-GE10", o, lambda x: x >= 1), ("DG-1226-CORE-LE-05", o, lambda x: x <= -.5),
                 ("GDP-Q426-INFO-GE20", q, lambda x: x >= 2), ("GDP-Q426-INFO-GE40", q, lambda x: x >= 4), ("GDP-Q426-INFO-GE60", q, lambda x: x >= 6),
                 ("SLOOS-0127-CI-GE5", a, lambda x: x >= 5), ("SLOOS-0127-CI-GE15", a, lambda x: x >= 15),
                 ("SLOOS-0127-DEMAND-POS", d, lambda x: x > 0), ("SLOOS-0127-CRE-GE15", c, lambda x: x >= 15)):
    R[n] = out(n, xs, f)
