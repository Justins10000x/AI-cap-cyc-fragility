"""A031 (audit): check of X048, src/landlord_link.py, 23 Dec 2026. Read-only. python -B audit/lenders/a031_x048_check.py
Recomputes research's nine figures without its code, then corrects the inputs.
ComputeCo 2 ($2.15B) is Oracle's: Applied Digital 8-Ks, 4 and 10 March 2026 ('currently leased to Oracle').
Drawn share: Form N-PORT 2026 Q3, funds' funded and 'UNFUNDED' lines of the Vantage loans, face value: Texas 16.2 and 80.1, Wisconsin 10.1 and 48.1 ($M; one manager's funds)."""
import csv; out = []; P = lambda s="": (out.append(s), print(s))
R = list(csv.DictReader(open("reported/landlord_issues.csv", encoding="utf-8"))); X = list(csv.DictReader(open("results/landlord_link.csv")))
size = {r["issuer"]: float(r["issue_usd_bn"]) for r in R if r["issue_usd_bn"]}; t = lambda w: sum(size[r["issuer"]] for r in R if r["tenant"] == w and r["issuer"] in size)
RATE = {"cut to junk": dict(low=.1, central=.15, high=.25), "default": dict(low=.2, central=.4, high=.6)}
P(f"1. Research's nine figures, recomputed: largest gap ${max(abs(t(r['tenant']) * RATE[r['event']][r['case']] - float(r['landlord_loss'])) for r in X):.3f}B")
O, C = 14 + 38 + 18 + 9.6 + 2.15, t("CoreWeave"); P(f"2. With ComputeCo 2 moved to Oracle: its landlords owe ${O:.2f}B, not $79.6B")
for e in RATE: P(f"   Oracle {e}: " + " / ".join(f"${O*v:.1f}B" for v in RATE[e].values()))
d = (16.2 + 10.1) / (16.2 + 80.1 + 10.1 + 48.1); P(f"3. The Vantage loans were {d:.0%} drawn in mid-2026 (Texas {16.2/96.3:.0%}, Wisconsin {10.1/58.2:.0%}). Undrawn money can't be lost")
for lab, v in (("all drawn, as in X048", 38), ("Vantage at the mid-2026 share", 38 * d), ("Vantage half drawn", 19)):
    n = O - 38 + v; P(f"   {lab}: ${n:.1f}B at risk; Oracle default, central ${n*.4:.1f}B; cut, central ${n*.15:.1f}B")
P(f"4. CoreWeave: ComputeCo's $2.35B now rests partly on leases moved to a CoreWeave subsidiary rated A3. Leaving it out of a CoreWeave default: ${C*.4:.1f}B falls to ${(C-2.35)*.4:.1f}B (central)")
P("5. Part of the mark-down has already happened with Oracle still investment grade: Project Jupiter quoted at 89-91 in September, HSBC's sale near 85, ComputeCo 2 yielding 9.2% on 8 Dec")
def price(c, y, yrs): n = round(2 * yrs); d = 1 + y / 200; return sum(c / 2 / d ** k for k in range(1, n + 1)) + 100 / d ** n
P(f"   ComputeCo 2 at 9.2% with 4.25 years left is about {price(6.75, 9.2, 4.25):.0f} cents, against 98 at issue")
open("audit/lenders/a031_output.txt", "w").write("\n".join(out) + "\n")
