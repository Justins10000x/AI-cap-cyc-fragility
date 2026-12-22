"""
landlord_debt.py -- who finances the landlords? Debt of data-centre owners, GPU clouds and their financing vehicles
held by US mutual funds and ETFs, from the same SEC files as bond_holders.py.

EXPLORATORY (experiments/log.csv X046): issuers are found by name, with a list written while looking at the 2026q3 file.
A vehicle with a neutral name is missed, so the total is a floor. Shares, preferred stock of the labs, and derivatives
are left out. Hyperscalers' own bonds aren't here; CoreWeave's and Oracle's own debt is in bond_holders.py.

    python3 src/landlord_debt.py 2026q3 2025q3     -> results/landlord_debt.csv
"""
from __future__ import annotations
import os
import re
import sys
import zipfile

import pandas as pd

import bond_holders as b

GROUPS = [("Meta's Louisiana campus (Beignet)", r"beignet"), ("QTS", r"\bqts\b"), ("Vantage", r"vantage.*(data|oracle)|retained vantage"), ("Compass", r"compass data"),
          ("Aligned", r"aligned data"), ("Switch", r"\bswitch (abs|ltd|inc)"), ("CyrusOne", r"cyrusone"), ("DataBank", r"databank"), ("Stack", r"stack infra"),
          ("EdgeConneX", r"edgeconnex"), ("Cologix / Sabey", r"cologix|sabey data"), ("Miners turned AI landlords", r"terawulf|cipher (compute|min)|\biren\b|applied digital|galaxy helios"),
          ("Other GPU clouds", r"\bnebius|\bnscale\b|fluidstack|crusoe|lambda (inc|labs)"), ("xAI", r"\bxai\b|x\.ai"),
          ("Other, by the words data centre", r"data\s?cent(er|re)s?\b|datacenter|data cntr")]
GROUPS = [(n, re.compile(p, re.I)) for n, p in GROUPS]


def group(name: str) -> str | None:
    return next((n for n, p in GROUPS if p.search(name)), None)


def scan(path: str) -> pd.DataFrame:
    with zipfile.ZipFile(path) as z:
        sub = {r["ACCESSION_NUMBER"]: r for r in b.rows(z, "SUBMISSION")}
        best = {}
        for r in b.rows(z, "FUND_REPORTED_INFO"):
            a = r["ACCESSION_NUMBER"]
            if a in sub:
                sid = r["SERIES_ID"] if r["SERIES_ID"] not in ("", "N/A") else f"{a}|{r['SERIES_NAME']}"
                best[sid] = max(best.get(sid, (pd.Timestamp.min, pd.Timestamp.min, "")), (b.date(sub[a]["REPORT_DATE"]), b.date(sub[a]["FILING_DATE"]), a))
        chosen = {v[2]: k for k, v in best.items()}
        out = []
        for r in b.rows(z, "FUND_REPORTED_HOLDING"):
            cat = r["ASSET_CAT"].upper()
            if r["ACCESSION_NUMBER"] not in chosen or cat in b.SKIP or (cat.startswith("D") and cat != "DBT") or r["PAYOFF_PROFILE"].lower() == "short":
                continue
            g = group(r["ISSUER_NAME"])
            if g:
                out.append(dict(group=g, fund=chosen[r["ACCESSION_NUMBER"]], value=b.number(r["CURRENCY_VALUE"])))
    return pd.DataFrame(out)


def main(quarters) -> None:
    T = []
    for q in quarters:
        d = scan(os.path.join(b.FOLDER, f"{q}_nport.zip"))
        t = d.groupby("group").agg(value_mn=("value", lambda v: v.sum() / 1e6), funds=("fund", "nunique")).reset_index()
        T.append(pd.concat([t, pd.DataFrame([dict(group="TOTAL", value_mn=d.value.sum() / 1e6, funds=d.fund.nunique())])]).assign(quarter=q))
    T = pd.concat(T)
    T.to_csv("results/landlord_debt.csv", index=False, float_format="%.0f")
    print(T.pivot(index="group", columns="quarter", values="value_mn").sort_values(quarters[0], ascending=False).round(0).to_string())
    print(T[T.group == "TOTAL"].to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1:] or ["2026q3"])
