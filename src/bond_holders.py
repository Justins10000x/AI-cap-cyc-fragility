"""
bond_holders.py -- who holds CoreWeave's and Oracle's debt? US mutual funds and ETFs, from the SEC's
Form N-PORT data sets (one zip a quarter, every holding of every registered fund). R021's largest unknown.

    python3 src/bond_holders.py fetch --sec-contact "Name you@example.com" 2026q3 2025q3
                                     # downloads to data/nport/ (about 0.45 GB each; git-ignored; resumes)
    python3 src/bond_holders.py read 2026q3 2025q3     # results/bond_holders*.csv

What it sees: registered funds only. Not insurers, banks, hedge funds, private funds, pensions or foreign funds.

Rules, fixed before any real file was read (experiments/log.csv X044)
  match      the issuer's CUSIP begins 68389X (Oracle) or 21873S (CoreWeave), or its name contains the word;
             Oracle's listed subsidiaries in Japan and India are left out
  kept       debt, loans, commercial paper and asset-backed notes. Shares are left out; derivatives counted apart
  CORRECTED after the first run (22 Dec), once the audit's reader disagreed by $0.9B on Oracle:
             bank notes that pay out on Oracle's share price (category SN) are not Oracle's debt: left out;
             loans to landlords who rent to Oracle ("Vantage Oracle TX") are not either: kept apart as "linked";
             a holding named only in its title ("CoreWeave Financing DDTL V") is matched too
  one report per fund: the latest report date in the quarter's file, then the latest filing (amendments replace)
  value      CURRENCY_VALUE, US dollars at the fund's own mark. Short positions count as negative
  principal  BALANCE where the unit is principal, turned into dollars at the fund's own exchange rate
  price      value over principal, on dollar bonds that aren't convertible
  family     from the registrant's or fund's name; a name not on the list stays as it is
  style      from the fund's name: index, high yield, convertible, other. Rough
  harm       the loss to a fund if CoreWeave's debt recovers 40% of principal, as a share of its net assets
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import io
import os
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile

import pandas as pd

URL = "https://www.sec.gov/files/dera/data/form-n-port-data-sets/{q}_nport.zip"
FOLDER = os.path.join(os.environ.get("DATA_DIR", "data"), "nport")
CUSIP = {"68389X": "orcl", "6840C3": "orcl", "21873S": "crwv"}      # 6840C3 is Oracle's commercial paper
DIRECT = {"orcl": re.compile(r"^\s*oracle\b|\boracle corp", re.I), "crwv": re.compile(r"core\s?weave", re.I)}
NAME = [(re.compile(r"\boracle\b(?!.*(japan|financial services software))", re.I), "orcl"), (re.compile(r"core\s?weave", re.I), "crwv")]
RECOVERY = 0.40
NEED = {"SUBMISSION": ["ACCESSION_NUMBER", "FILING_DATE", "REPORT_DATE"], "REGISTRANT": ["ACCESSION_NUMBER", "CIK", "REGISTRANT_NAME"],
        "FUND_REPORTED_INFO": ["ACCESSION_NUMBER", "SERIES_NAME", "SERIES_ID", "NET_ASSETS"],
        "FUND_REPORTED_HOLDING": ["ACCESSION_NUMBER", "HOLDING_ID", "ISSUER_NAME", "ISSUER_TITLE", "ISSUER_CUSIP", "BALANCE", "UNIT",
                                  "CURRENCY_CODE", "CURRENCY_VALUE", "EXCHANGE_RATE", "PAYOFF_PROFILE", "ASSET_CAT"],
        "DEBT_SECURITY": ["HOLDING_ID", "MATURITY_DATE", "ANNUALIZED_RATE"]}
FAMILIES = [("Vanguard", r"vanguard"), ("BlackRock / iShares", r"blackrock|ishares"), ("PIMCO", r"\bpimco\b|pacific investment management"),
            ("Capital Group / American Funds", r"american funds|capital group|bond fund of america|american balanced|capital income builder|income fund of america|american high.income|intermediate bond fund of america|short.term bond fund of america|corporate bond fund|new world fund"),
            ("Fidelity", r"fidelity|strategic advisers"), ("State Street / SPDR", r"\bspdr\b|state street|\bssga\b"), ("Franklin Templeton", r"franklin|templeton|western asset|putnam"),
            ("JPMorgan", r"jpmorgan|j\.p\. morgan"), ("Dodge & Cox", r"dodge\s*&\s*cox"), ("T. Rowe Price", r"t\.? rowe price"), ("Invesco", r"invesco"),
            ("Schwab", r"schwab"), ("Nuveen / TIAA", r"nuveen|\btiaa\b"), ("PGIM / Prudential", r"\bpgim\b|prudential"), ("Lord Abbett", r"lord,? abbett"),
            ("Loomis Sayles / Natixis", r"loomis|natixis"), ("MetLife / Brighthouse", r"metlife|brighthouse"), ("Goldman Sachs", r"goldman sachs"),
            ("Morgan Stanley / Eaton Vance / Calvert", r"morgan stanley|eaton vance|calvert"), ("Dimensional", r"dimensional|\bdfa\b"), ("Baird", r"\bbaird\b"),
            ("Metropolitan West / TCW", r"metropolitan west|\btcw\b"), ("DoubleLine", r"doubleline"), ("MFS", r"\bmfs\b"), ("Columbia Threadneedle", r"columbia"),
            ("Principal", r"principal (funds|exchange|variable)"), ("Voya", r"\bvoya\b"), ("Northern Trust", r"northern (funds|lights)|flexshares")]
FAMILIES = [(n, re.compile(p, re.I)) for n, p in FAMILIES]
SKIP = ("EC", "EP", "SN")             # shares, common and preferred; notes linked to a share price
csv.field_size_limit(10 ** 8)


# ------------------------------------------------------------------ download
def fetch(quarters, contact: str) -> None:
    os.makedirs(FOLDER, exist_ok=True)
    for q in quarters:
        path, part = os.path.join(FOLDER, f"{q}_nport.zip"), os.path.join(FOLDER, f"{q}_nport.part")
        if not os.path.exists(path):
            for attempt in range(8):
                have = os.path.getsize(part) if os.path.exists(part) else 0
                h = {"User-Agent": contact, "Accept-Encoding": "identity", **({"Range": f"bytes={have}-"} if have else {})}
                try:
                    with urllib.request.urlopen(urllib.request.Request(URL.format(q=q), headers=h), timeout=120) as r:
                        resumed = r.status == 206
                        total = int(r.headers.get("Content-Length") or 0) + (have if resumed else 0)
                        with open(part, "ab" if resumed else "wb") as f:
                            done = have if resumed else 0
                            while chunk := r.read(1 << 20):
                                f.write(chunk); done += len(chunk)
                                print(f"\r  {q}: {done / 1e6:,.0f} of {total / 1e6:,.0f} MB", end="", flush=True)
                    if total and done < total:
                        raise OSError("cut short")
                    break
                except urllib.error.HTTPError as e:
                    if e.code in (400, 401, 403, 404):       # trying again won't help
                        raise SystemExit(f"\n  {q}: the SEC answered {e.code} {e.reason} for {URL.format(q=q)}"
                                         + ("\n  403 usually means it didn't accept the contact, or the network blocks it" if e.code == 403 else ""))
                    print(f"\n  {q}: HTTP {e.code} {e.reason}, retrying"); time.sleep(2 ** attempt)
                except Exception as e:
                    print(f"\n  {q}: {type(e).__name__}: {e}; retrying"); time.sleep(2 ** attempt)
            else:
                raise SystemExit(f"{q}: gave up; run the same command again to resume")
            if zipfile.ZipFile(part).testzip() is not None:
                raise SystemExit(f"{q}: the file is damaged; delete {part} and run again")
            os.replace(part, path); print()
        sha = hashlib.sha256()
        with open(path, "rb") as f:
            while chunk := f.read(1 << 22):
                sha.update(chunk)
        with open(path + ".sha256", "w") as f:
            f.write(sha.hexdigest() + "\n")
        print(f"  {q}: ready, sha256 {sha.hexdigest()[:16]}...")


# ------------------------------------------------------------------ read
def rows(z: zipfile.ZipFile, table: str):
    """Rows of one table as dicts of the columns we need. Fails if the file or a column is missing."""
    hit = [n for n in z.namelist() if os.path.splitext(os.path.basename(n))[0].upper() == table and not n.lower().endswith(".json")]
    if len(hit) != 1:
        raise ValueError(f"{table}: found {hit} in the zip, expected one file")
    with z.open(hit[0]) as raw:
        r = csv.reader(io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)
        head = [c.strip().upper() for c in next(r)]
        missing = [c for c in NEED[table] if c not in head]
        if missing:
            raise ValueError(f"{table}: columns missing {missing}; the layout has changed")
        at = [(c, head.index(c)) for c in NEED[table]]
        last = max(i for _, i in at)
        for x in r:
            if len(x) > last:
                yield {c: x[i].strip() for c, i in at}


def node_of(name: str, cusip: str) -> str | None:
    n = CUSIP.get(cusip[:6].upper())
    if n:
        return n
    return next((k for p, k in NAME if p.search(name)), None)


def date(s: str) -> pd.Timestamp:
    return pd.to_datetime(s, format="mixed", dayfirst=False)


def family(registrant: str, fund: str) -> str:
    for text in (registrant, fund):
        for n, p in FAMILIES:
            if p.search(text):
                return n
    return registrant.title()


def style(fund: str) -> str:
    f = fund.lower()
    return ("convertible" if "convertible" in f else "high yield" if re.search(r"high.(yield|income)|junk|fallen angel", f)
            else "index" if re.search(r"\bindex\b|\betf\b|ishares|spdr|total bond|aggregate", f) else "other")


def number(s: str) -> float:
    return float(s) if s not in ("", "N/A") else float("nan")


def holdings(path: str) -> pd.DataFrame:
    """Every kept position in the two issuers, one report per fund."""
    with zipfile.ZipFile(path) as z:
        sub = {r["ACCESSION_NUMBER"]: r for r in rows(z, "SUBMISSION")}
        reg = {r["ACCESSION_NUMBER"]: r for r in rows(z, "REGISTRANT")}
        best, info = {}, {}
        for r in rows(z, "FUND_REPORTED_INFO"):
            a = r["ACCESSION_NUMBER"]
            if a not in sub:
                continue
            g = reg.get(a, {"CIK": "", "REGISTRANT_NAME": ""})
            sid = r["SERIES_ID"] if r["SERIES_ID"] not in ("", "N/A") else f"{g['CIK']}|{r['SERIES_NAME']}"
            key = (date(sub[a]["REPORT_DATE"]), date(sub[a]["FILING_DATE"]), a)
            info[a] = dict(fund_id=sid, fund=r["SERIES_NAME"] if r["SERIES_NAME"] not in ("", "N/A") else g["REGISTRANT_NAME"],
                           registrant=g["REGISTRANT_NAME"], net_assets=number(r["NET_ASSETS"]), report_date=key[0].date())
            if sid not in best or key > best[sid]:
                best[sid] = key
        chosen = {k[2] for k in best.values()}
        out = []
        for r in rows(z, "FUND_REPORTED_HOLDING"):
            if r["ACCESSION_NUMBER"] not in chosen:
                continue
            n = node_of(r["ISSUER_NAME"], r["ISSUER_CUSIP"]) or ("crwv" if DIRECT["crwv"].search(r["ISSUER_TITLE"]) else None)
            if n is None or r["ASSET_CAT"].upper() in SKIP:
                continue
            direct = r["ISSUER_CUSIP"][:6].upper() in CUSIP or any(DIRECT[n].search(r[c]) for c in ("ISSUER_NAME", "ISSUER_TITLE"))
            sign = -1 if r["PAYOFF_PROFILE"].lower() == "short" else 1
            fx = number(r["EXCHANGE_RATE"])
            face = number(r["BALANCE"]) if r["UNIT"].upper() in ("PA", "PRINCIPAL AMOUNT") else float("nan")
            usd = r["CURRENCY_CODE"].upper() in ("USD", "")
            out.append(dict(info[r["ACCESSION_NUMBER"]], node=n, holding_id=r["HOLDING_ID"], issuer=r["ISSUER_NAME"], title=r["ISSUER_TITLE"],
                            cusip=r["ISSUER_CUSIP"], category=r["ASSET_CAT"].upper(), usd=usd, linked=not direct, value=sign * number(r["CURRENCY_VALUE"]),
                            principal=sign * (face if usd else face / fx if fx == fx and fx > 0 else float("nan"))))
        d = pd.DataFrame(out)
        if d.empty:
            raise ValueError("no matching holding: the names or CUSIPs have changed")
        ids = set(d.holding_id)
        debt = {r["HOLDING_ID"]: r for r in rows(z, "DEBT_SECURITY") if r["HOLDING_ID"] in ids}
    d["maturity"] = [debt.get(i, {}).get("MATURITY_DATE", "") for i in d.holding_id]
    d["coupon"] = [number(debt.get(i, {}).get("ANNUALIZED_RATE", "")) for i in d.holding_id]
    d["family"] = [family(a, b) for a, b in zip(d.registrant, d.fund)]
    d["style"] = d.fund.map(style)
    d["derivative"] = d.category.str.startswith("D") & (d.category != "DBT")
    return d


def outstanding(node: str, quarter: str) -> float:
    """Debt in $B on the last balance sheet at or before the quarter before the file's: holdings are filed about two
    months late, so the 2026q3 file holds reports of May to July 2026. (Changed 22 Dec before any file was read:
    the first version used the latest debt. Audit, session 23.)"""
    import census
    import circular_funding as cf
    ref = pd.Period(quarter.upper(), "Q").start_time.normalize() - pd.Timedelta(days=1)
    f = cf.load_facts(os.path.join(os.environ.get("DATA_DIR", "data"), f"{node}_companyfacts.json"))
    ends = sorted({e for t in ("LongTermNotesAndLoans", "DebtInstrumentCarryingAmount") for e in cf.instant(f, t).index if e <= ref})
    for e in reversed(ends):
        v = census.debt_total(f, e)[0]
        if v == v:
            return v / 1e9
    return float("nan")


def summarise(d: pd.DataFrame, quarter: str) -> tuple:
    """(one row per issuer, holdings by family, funds holding both)."""
    x = d[~d.derivative & ~d.linked]
    S, by = [], []
    funds = x.pivot_table(index=["fund_id", "fund", "family", "style", "net_assets"], columns="node", values=["value", "principal"], aggfunc="sum")
    for n, g in x.groupby("node"):
        f = g.groupby("family").agg(value=("value", "sum"), principal=("principal", "sum"), funds=("fund_id", "nunique")).sort_values("value", ascending=False)
        by.append(f.reset_index().assign(node=n, quarter=quarter))
        p = g[g.usd & g.principal.gt(0) & ~g.title.str.contains(r"conv|cvt", case=False, regex=True)]
        S.append(dict(quarter=quarter, node=n, funds=g.fund_id.nunique(), value_bn=g.value.sum() / 1e9, principal_bn=g.principal.sum() / 1e9,
                      share_of_debt=g.principal.sum() / 1e9 / outstanding(n, quarter), top5_families=f.value.head(5).sum() / f.value.sum(),
                      price_cents=100 * p.value.sum() / p.principal.sum() if len(p) else float("nan"),
                      **{f"share_{s.replace(' ', '_')}": g[g["style"] == s].value.sum() / g.value.sum() for s in ("index", "high yield", "convertible", "other")},
                      first_report=g.report_date.min(), last_report=g.report_date.max(), linked_mn=d[d.linked & (d.node == n)].value.sum() / 1e6, derivative_rows=int(d[d.derivative & (d.node == n)].shape[0])))
    nodes = {"crwv", "orcl"} <= set(x.node)
    both = funds[(funds[("value", "crwv")] > 0) & (funds[("value", "orcl")] > 0)] if nodes else funds.iloc[0:0]
    if len(both):
        v, p = both["value"], both["principal"]
        both = both.reset_index()[["fund_id", "fund", "family", "style", "net_assets"]].droplevel(1, axis=1)
        both["crwv_value"], both["orcl_value"] = v["crwv"].to_numpy(), v["orcl"].to_numpy()
        # the fund's mark less 40 cents on the dollar of principal; no gain is counted where the mark is lower
        both["harm"] = ((v["crwv"] - RECOVERY * p["crwv"].fillna(v["crwv"])).clip(lower=0)).to_numpy() / both.net_assets
        both = both.assign(quarter=quarter).sort_values("orcl_value", ascending=False)
        for s in S:
            col = f"{s['node']}_value"
            s["share_held_by_funds_with_both"] = both[col].sum() / 1e9 / s["value_bn"]
        S[0]["funds_with_both"] = S[1]["funds_with_both"] = len(both)
        S[0]["median_harm"] = S[1]["median_harm"] = both.harm.median()
        S[0]["max_harm"] = S[1]["max_harm"] = both.harm.max()
    return pd.DataFrame(S), pd.concat(by), both


def read(quarters) -> None:
    A, B, C = [], [], []
    for q in quarters:
        path = os.path.join(FOLDER, f"{q}_nport.zip")
        if not os.path.exists(path):
            raise SystemExit(f"{path} isn't there: run the fetch command first")
        d = holdings(path)
        d.to_csv(os.path.join(FOLDER, f"{q}_positions.csv"), index=False)
        s, f, both = summarise(d, q)
        A.append(s); B.append(f.groupby("node").head(25)); C.append(both.head(100))
        print(f"\n{q}"); print(s.T.to_string(header=False))
        for n, g in f.groupby("node"):
            print(f"\n  {n}, largest families ($M):"); print((g.head(12)[["family", "value", "principal", "funds"]].assign(value=lambda t: t.value / 1e6, principal=lambda t: t.principal / 1e6)).round(0).to_string(index=False))
    pd.concat(A).to_csv("results/bond_holders.csv", index=False, float_format="%.4f")
    pd.concat(B).to_csv("results/bond_holders_families.csv", index=False, float_format="%.0f")
    pd.concat(C).to_csv("results/bond_holders_both.csv", index=False, float_format="%.6f")
    print("\nwrote results/bond_holders.csv, bond_holders_families.csv, bond_holders_both.csv")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("fetch", "read"))
    ap.add_argument("quarters", nargs="+")
    ap.add_argument("--sec-contact", help="the SEC asks automated requests to name a contact; it is sent only to sec.gov")
    a = ap.parse_args()
    if any(not re.fullmatch(r"20\d\dq[1-4]", q) for q in a.quarters):
        sys.exit("quarters look like 2026q3")
    if a.command == "fetch":
        if not a.sec_contact:
            sys.exit("--sec-contact is needed")
        if "@" not in a.sec_contact or re.search(r"your@email|you@example|your name", a.sec_contact, re.I):
            sys.exit("put your own name and email in --sec-contact: the SEC refuses requests without a real contact")
        fetch(a.quarters, a.sec_contact)
    else:
        read(a.quarters)


if __name__ == "__main__":
    main()
