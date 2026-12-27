"""
A066 (28 Dec 2026): research puts SpaceX's gap at $33B to $70B a year at this quarter's plan (results/RESULTS_spacex_v1.md). Is that the range?

    ~/auditenv2/bin/python -B audit/spacex/a066_range.py > audit/spacex/a066_output.txt

Research changes one thing at a time. Here the same choices are combined. Inputs: reported/spacex.csv, read by research from the 10-Q and press.
CONFLICT: Anthropic made this chat, is SpaceX's largest computing customer, and competes with its AI unit.
"""
import csv, itertools
v = {(r["item"], r["period"]): float(r["usd_bn"]) for r in csv.DictReader(open("reported/spacex.csv"))}
q = [v["operating_cash_flow", k] for k in ("2025Q4", "2026Q1", "2026Q2", "2026Q3")]
free = .75 * v["cash_and_securities", "2026Q3"] - v["due_within_a_year", "2026Q3"]
debt, r, n = v["chips_leased_debt", "2026-11-20"], .08, 5; rent = debt * r / (1 - (1 + r) ** -n)
flow = {"last four quarters": sum(q), "September x 4": 4 * q[3], "September x 4, a third leaves": 4 * q[3] * 2 / 3}
plan = 4 * (v["plan_low", "2026Q4"] + v["plan_high", "2026Q4"]) / 2
print(f"cash to use {free:.1f} (three quarters of cash, less debt due); a year's chip rent {rent:.1f}")
print("spending                          chips           cash flow                        needs from outside, $B")
for (nm, s), chips in itertools.product((("this quarter's plan x 4", plan), ("analysts' middle for 2027", v["analysts_2027_middle", "2027"])), (False, True)):
    for f, x in flow.items():
        sp = s + rent - v["chips_leased_cost", "2026-11-17"] if chips else s
        print(f"{nm:33} {'in the plan' if chips else 'on top':15} {f:32} {max(0, sp - free - x):6.0f}")
m = 3 * free / (plan / 4 - q[3]); print(f"months of cash from 30 September at the plan and September's cash flow: {m:.1f}")
