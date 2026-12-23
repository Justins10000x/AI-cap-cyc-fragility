"""A032 (audit): breaking version 4 of research's January rule (src/capex_season.py, 23 Dec 2026). Read-only. python -B audit/a032_pace_guard.py
The rule averages a LOW fourth quarter with the third but takes a HIGH one as it stands. Alphabet: $132.0B in nine months, $51.35B in the third quarter (SEC)."""
import sys; sys.path.insert(0, "src"); import capex_season as c, pandas as pd
E = pd.DataFrame(columns=["company", "year", "value_usd_bn", "published"]); out = []; P = lambda s: (out.append(s), print(s))
def go(co, cy, q3, q4, plan, keep_q3=True):
    r = [(co, p, v, v, d, k, c.BASIS[co], "x", "t", "t") for p, v, d, k in (("CY2026", cy, "2027-02-04", "actual"), ("Q3-2026", q3, "2026-10-29", "actual"), ("Q4-2026", q4, "2027-02-04", "actual"), ("CY2027", plan, "2027-02-04", "new")) if keep_q3 or p != "Q3-2026"]
    v = c.verdict(c.read(pd.DataFrame(r, columns=["company", "period", "low_usd_bn", "high_usd_bn", "given_on", "change_vs_prior", "basis_code", "basis", "source", "grade"]), E)); return float(v["pace"]), v["reading"]
P("1. One plan, four fourth quarters: Alphabet plans $300B for 2027")
for q in (55, 68, 80, 95):
    p, r = go("Alphabet", 132 + q, 51.35, q, 300); h = 300 / (2 * (51.35 + q)); P(f"   Q4 ${q}B, 2026 ${132+q}B, plan {300/(132+q)-1:+.0%}: pace {p:.2f} '{r}'; on the second half's average {h:.2f}; both-ways rule: '{'peaks' if p < .95 and h < .95 else 'flat' if p <= 1.10 else 'rises'}'")
P("2. The guard depends on a row being there. Amazon, Q4 $44.3B, plan $230B")
for k in (True, False): p, r = go("Amazon", 220, 75.9, 44.3, 230, k); P(f"   third-quarter row {'present' if k else 'missing'}: pace {p:.2f} '{r}'")
P("3. First plans of 2024, 2025 and 2026 on the second half's average: 1.16, 1.20, 1.51 (on the fourth quarter alone: 1.06, 1.08, 1.42). No reading of 'peaks' either way")
open("audit/a032_output.txt", "w").write("\n".join(out) + "\n")
