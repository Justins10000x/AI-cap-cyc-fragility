"""
landlord_debt.py -- who finances the landlords? Data-centre owners' debt held by US mutual funds and ETFs, by who pays the
rent, from the same SEC files as bond_holders.py. Issuers are in reported/landlord_issues.csv.

EXPLORATORY (experiments/log.csv X046, X048). Second version, 23 Dec 2026: the first matched names only and missed a third of the
debt, Oracle's largest landlord included (audit A029). Now the first six characters of the CUSIP decide, then the name. The
list was written while looking at the 2026q3 file, so an earlier quarter reads low and every total is a floor.
Left out: shares, derivatives, hyperscalers' own bonds, GPU clouds' and miners' own debt.

    python3 src/landlord_debt.py 2026q3 2025q3     -> results/landlord_debt.csv
"""
from __future__ import annotations
import os
import re
import sys
import zipfile

import pandas as pd

import bond_holders as b

ISSUES = os.path.join("reported", "landlord_issues.csv")


def issues(path: str = ISSUES) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"cusip6": str}, keep_default_na=False, na_values={"issue_usd_bn": [""], "coupon_pct": [""], "drawn_share": [""]})


def matcher(t: pd.DataFrame):
    by_cusip = {c: i for c, i in zip(t.cusip6, t.issuer) if c}
    by_name = [(i, re.compile(p, re.I)) for i, p in zip(t.issuer, t.pattern)]
    return lambda name, cusip: by_cusip.get(cusip[:6].upper()) or next((i for i, p in by_name if p.search(name)), None)


def scan(path: str, t: pd.DataFrame) -> pd.DataFrame:
    who, out, best = matcher(t), [], {}
    with zipfile.ZipFile(path) as z:
        sub = {r["ACCESSION_NUMBER"]: r for r in b.rows(z, "SUBMISSION")}
        for r in b.rows(z, "FUND_REPORTED_INFO"):
            a = r["ACCESSION_NUMBER"]
            if a in sub:
                sid = r["SERIES_ID"] if r["SERIES_ID"] not in ("", "N/A") else f"{a}|{r['SERIES_NAME']}"
                best[sid] = max(best.get(sid, (pd.Timestamp.min, pd.Timestamp.min, "")), (b.date(sub[a]["REPORT_DATE"]), b.date(sub[a]["FILING_DATE"]), a))
        chosen = {v[2]: k for k, v in best.items()}
        for r in b.rows(z, "FUND_REPORTED_HOLDING"):
            cat = r["ASSET_CAT"].upper()
            if r["ACCESSION_NUMBER"] not in chosen or cat in b.SKIP or (cat.startswith("D") and cat != "DBT") or r["PAYOFF_PROFILE"].lower() == "short":
                continue
            i = who(r["ISSUER_NAME"], r["ISSUER_CUSIP"])
            if i:
                out.append(dict(issuer=i, fund=chosen[r["ACCESSION_NUMBER"]], value=b.number(r["CURRENCY_VALUE"])))
    return pd.DataFrame(out).merge(t[["issuer", "tenant"]], on="issuer")


def main(quarters) -> None:
    t, T = issues(), []
    for q in quarters:
        d = scan(os.path.join(b.FOLDER, f"{q}_nport.zip"), t)
        g = d.groupby(["tenant", "issuer"]).agg(value_mn=("value", lambda v: v.sum() / 1e6), funds=("fund", "nunique")).reset_index()
        T.append(pd.concat([g, pd.DataFrame([dict(tenant="ALL", issuer="TOTAL", value_mn=d.value.sum() / 1e6, funds=d.fund.nunique())])]).assign(quarter=q))
    T = pd.concat(T)
    T.to_csv("results/landlord_debt.csv", index=False, float_format="%.0f")
    print(T.pivot(index=["tenant", "issuer"], columns="quarter", values="value_mn").round(0).to_string(na_rep="-"))
    print(T[T.issuer != "TOTAL"].groupby(["quarter", "tenant"]).value_mn.sum().unstack().round(0).to_string())


if __name__ == "__main__":
    main(sys.argv[1:] or ["2026q3"])
