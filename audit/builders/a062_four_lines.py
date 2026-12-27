"""a062_four_lines.py -- research's src/customer_advances.py against A061's own sums, quarter by quarter and company by company.
    ~/auditenv2/bin/python -B audit/builders/a062_four_lines.py"""
from pathlib import Path
import os, sys
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]; os.chdir(ROOT); sys.path.insert(0, str(ROOT / "src"))
import circular_funding as cf, customer_advances as ca  # noqa: E401,E402
p = ca.lines(pd.read_csv(ca.READ, parse_dates=["quarter"])); Q = sorted(p.quarter.unique())[-4:]; worst = 0.0
nb = {"billed_ahead": [1566.5, 3198.0, 1197.0, 3434.0], "not_yet_paid": [632.8, 758.9, -1186.8, 3761.8]}
for co, f, u in (("CoreWeave", "data/crwv_companyfacts.json", "IncreaseDecreaseInAccountsReceivable"), ("IREN", "data/census_iren_companyfacts.json", "IncreaseDecreaseInAccountsAndOtherReceivables")):
    x = cf.load_facts(f)
    for item, tag in (("billed_ahead", "IncreaseDecreaseInContractWithCustomerLiability"), ("not_yet_paid", u)):
        q = cf.quarterly(x, tag) / 1e6; worst = max(worst, max(abs(q[pd.Timestamp(t)] - float(p[(p.company == co) & (p.quarter == t)][item].iloc[0])) for t in Q))
for item, v in nb.items():
    worst = max(worst, max(abs(a - float(p[(p.company == "Nebius") & (p.quarter == t)][item].iloc[0])) for a, t in zip(v, Q)))
t = p[p.quarter.isin(Q)][["billed_ahead", "not_yet_paid", "net"]].sum()
s = f"largest difference in 24 figures: {worst:.2f}M. Four quarters: billed ahead {t.billed_ahead:,.0f}, not yet paid {t.not_yet_paid:,.0f}, net {t.net:,.0f} (A061: 18,124; 6,819; 11,305)"
print(s); open("audit/builders/a062_output.txt", "w").write(s + "\n")
