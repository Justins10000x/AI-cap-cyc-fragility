"""a057_y11_cases.py -- light Y11's code (src/watchlist.py, plan_cuts and y11) on made-up plan changes, each with the answer I expect from the ruling written beside it first.
    ~/auditenv2/bin/python -B audit/lights/a057_y11_cases.py"""
from pathlib import Path
import os
import sys
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]; os.chdir(ROOT); sys.path.insert(0, str(ROOT / "src"))
import watchlist as w  # noqa: E402

base = pd.read_csv("reported/neocloud_plans.csv")
def add(*rows):
    return pd.concat([base, pd.DataFrame([dict(company=c, period=p, low_usd_bn=a, high_usd_bn=b, given_on=d, cause_research=r, cause_audit=u) for c, p, a, b, d, r, u in rows])], ignore_index=True)
I, N, C = ("IREN", "FY2027 (to Jun 2027)"), ("Nebius", "CY2027"), ("CoreWeave", "CY2027"); m = "money"
CASES = [
    ("nothing new", [], "no event yet"),
    ("IREN repeats 20", [(*I, 20, 20, "2027-02-04", m, m)], "no event yet"),
    ("IREN 20 to 17.9, money", [(*I, 17.9, 17.9, "2027-02-04", m, m)], "neither"),
    ("IREN 20 to exactly 18", [(*I, 18, 18, "2027-02-04", m, m)], "neither"),
    ("IREN 20 to 18.1: 9.5%", [(*I, 18.1, 18.1, "2027-02-04", m, m)], "no event yet"),
    ("IREN and Nebius, same quarter, both money", [(*I, 17, 17, "2027-02-04", m, m), (*N, 35, 40, "2027-02-11", m, m)], "STRESS"),
    ("the same, but I read Nebius as late sites", [(*I, 17, 17, "2027-02-04", m, m), (*N, 35, 40, "2027-02-11", m, "site")], "neither"),
    ("IREN February, CoreWeave August: two quarters apart", [(*I, 17, 17, "2027-02-04", m, m), (*C, 40, 44, "2027-02-25", "", ""), (*C, 30, 34, "2027-08-10", m, m)], "neither"),
    ("Nebius in two small steps, 42.5 to 40 to 38, with IREN in May", [(*N, 40, 40, "2027-02-11", m, m), (*N, 38, 38, "2027-05-13", m, m), (*I, 17, 17, "2027-05-06", m, m)], "STRESS"),
    ("CoreWeave's first 2027 plan is low", [(*C, 25, 25, "2027-02-25", m, m), (*I, 17, 17, "2027-02-04", m, m)], "neither"),
    ("Nebius withdraws its plan, IREN cuts", [(*N, None, None, "2027-02-11", m, m), (*I, 17, 17, "2027-02-04", m, m)], "STRESS"),
    ("both cut in September, after the window", [(*I, 17, 17, "2027-09-02", m, m), (*N, 35, 35, "2027-09-03", m, m)], "no event yet"),
    ("IREN cuts twice alone", [(*I, 17, 17, "2027-02-04", m, m), (*I, 14, 14, "2027-05-06", m, m)], "neither"),
]
out = []
for name, rows, want in CASES:
    got = w.y11(add(*rows) if rows else base)[0]; out.append(f"   {'ok   ' if got == want else 'WRONG'} {name}: {got}" + ("" if got == want else f", expected {want}")); print(out[-1])
out.append(f"   {sum('ok   ' in x for x in out)} of {len(CASES)} as expected"); print(out[-1]); open("audit/lights/a057_output.txt", "w").write("\n".join(out) + "\n")
