"""
a061_paid_ahead.py -- customers paying ahead at CoreWeave, Nebius and IREN: is it worth tracking, and how should it be counted? $ million, by quarter, from the cash-flow statements.
  billed ahead   the rise in deferred revenue (CoreWeave's line includes advances moved to "customer liabilities": checked in part 2)
  not yet paid   the rise in unpaid bills (receivables)
  net            billed ahead less not yet paid: the cash that came in early. This is research's measure and Astra's (AS027)
CoreWeave and IREN: SEC data feed, snapshot 20261223-3. Nebius: cash-flow statements in its 6-Ks (March, June and September 2026) and 2025 annual report, first-figure differences.

    ~/auditenv2/bin/python -B audit/builders/a061_paid_ahead.py
"""
from pathlib import Path
import os
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]; os.chdir(ROOT); sys.path.insert(0, str(ROOT / "src"))
import circular_funding as cf  # noqa: E402

out = []; say = lambda s="": (out.append(s), print(s))
Q = pd.to_datetime(["2025-12-31", "2026-03-31", "2026-06-30", "2026-09-30"])


def main():
    D, R = {}, {}
    for co, p, r in (("CoreWeave", "data/crwv_companyfacts.json", "IncreaseDecreaseInAccountsReceivable"), ("IREN", "data/census_iren_companyfacts.json", "IncreaseDecreaseInAccountsAndOtherReceivables")):
        f = cf.load_facts(p); D[co] = cf.quarterly(f, "IncreaseDecreaseInContractWithCustomerLiability") / 1e6; R[co] = cf.quarterly(f, r) / 1e6
    # Nebius: running totals as printed. Deferred revenue; receivables (a minus is a rise)
    d, r = {"2025 9m": -.7, "2025": 1565.8, "3m": 3198.0, "6m": 4395.0, "9m": 7829.0}, {"2025 9m": -81.8, "2025": -714.6, "3m": -758.9, "6m": 427.9, "9m": -3333.9}
    four = lambda x: [x["2025"] - x["2025 9m"], x["3m"], x["6m"] - x["3m"], x["9m"] - x["6m"]]
    D["Nebius"], R["Nebius"] = pd.Series(four(d), Q), pd.Series([-v for v in four(r)], Q)
    B, U = pd.DataFrame({c: D[c].reindex(Q) for c in D}), pd.DataFrame({c: R[c].reindex(Q) for c in R}); N = B - U
    say("1. The three together, by quarter"); say(f"   {'':12s}" + "".join(f"{q:%b %Y}".rjust(10) for q in Q) + "  the year")
    for lab, x in (("billed ahead", B), ("not yet paid", U), ("net", N)):
        t = x.sum(axis=1); say(f"   {lab:12s}" + "".join(f"{v:10,.0f}" for v in t) + f"{t.sum():10,.0f}")
    for c in N:
        say(f"      net, {c:9s}" + "".join(f"{v:10,.0f}" for v in N[c]).replace("          ", "          ", 1) + f"{N[c].sum():10,.0f}   (largest quarter {N[c].max() / N[c].sum():.0%} of the year)")
    say(f"   Nebius's unpaid bills stood at 4,040 in September against 981 of sales in the quarter. Bills for service can't explain that, so much of it must be advances billed and not yet paid")
    say("2. Does CoreWeave's cash-flow line still count advances that became cancellable? ($M)")
    bal = {"Dec 2025": (1709 + 6476, 137), "Jun 2026": (2686 + 7006, 70), "Sep 2026": (2269 + 7733, 1915)}; b0 = sum(bal["Dec 2025"])
    for k, flow in (("Jun 2026", 1365), ("Sep 2026", 3492)):
        a, c = bal[k]; say(f"   {k}: deferred revenue {a:,} + customer liabilities {c:,}, less December's {b0:,} = {a + c - b0:,}; the cash-flow line says {flow:,}. Without customer liabilities it would be {a - bal['Dec 2025'][0]:,}")
    say(f"   So the line counts both. (June's 70 is all other current liabilities, so at most.) The {bal['Sep 2026'][1]:,} that customers can now cancel is {1915 / 4122:.0%} of free cash (4,122)")
    h = (D["CoreWeave"] - R["CoreWeave"]).dropna().tail(9); say("3. CoreWeave's net, every quarter on file: " + ", ".join(f"{i:%b %y} {v:,.0f}" for i, v in h.items()))
    k = int((h >= 3000).sum()); say(f"   3,000 or more: {k} of {len(h)}; rule of succession {(k + 1) / (len(h) + 2):.3f}")
    open(ROOT / "audit/builders/a061_output.txt", "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
