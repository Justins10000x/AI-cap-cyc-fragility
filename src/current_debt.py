"""
current_debt.py -- debt due within a year, as the balance sheet shows it (Astra AS013, audit A046).

The tag LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths doesn't mean that in a quarterly report: it holds the NEXT CALENDAR YEAR,
and the rest of this year stands on its own line. At a year-end the two are the same thing. So the current debt on the balance sheet is used. Where
a company shows none, census.py adds the two lines and labels the sum "at most".

CoreWeave tagged current debt as LongTermDebtCurrent until March 2026. Since then its balance sheet has two lines, recourse and non-recourse, under
tags of its own that the SEC's data feed leaves out. They are read from the filing (data/filings/crwv_10-*.htm). Figures already read are kept in
reported/crwv_current_debt.csv, so an older snapshot works too. If the two disagree, the run stops.
"""
from __future__ import annotations
import glob
import os
import re

import pandas as pd

import circular_funding as cf

NEXT, REST = "LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths", "LongTermDebtMaturitiesRepaymentsOfPrincipalRemainderOfFiscalYear"
CRWV_LINES = ("crwv:RecourseDebtCurrent", "crwv:NonRecourseDebtCurrent")


def tagged(raw: str, names) -> dict:
    """{(name, balance date): value} for figures in an SEC filing's page that carry one of these tags and no further breakdown"""
    when = {}
    for m in re.finditer(r'<xbrli:context[^>]*\bid="([^"]+)".*?</xbrli:context>', raw, re.S):
        day = re.search(r"<xbrli:instant>\s*([\d-]+)", m.group(0))
        if day and "dimension=" not in m.group(0):
            when[m.group(1)] = day.group(1)
    out = {}
    for m in re.finditer(r"<ix:nonFraction\b([^>]*)>(.*?)</ix:nonFraction>", raw, re.S):
        at = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        if at.get("name") in names and at.get("contextRef") in when:
            digits = re.sub(r"<[^>]+>|[,\s]", "", m.group(2))
            v = (0.0 if digits in ("—", "-", "") else float(digits)) * 10 ** int(at.get("scale", 0)) * (-1 if at.get("sign") == "-" else 1)
            key = (at["name"], when[at["contextRef"]])
            if out.setdefault(key, v) != v:
                raise ValueError(f"{key} has two values in one filing: {out[key]:,.0f} and {v:,.0f}")
    return out


def crwv(facts: dict, data_dir: str, reported: str = "reported") -> pd.Series:
    """CoreWeave's current debt by balance date, in dollars"""
    s = {d.strftime("%Y-%m-%d"): float(v) for d, v in cf.instant(facts, "LongTermDebtCurrent").items()}
    p = os.path.join(reported, "crwv_current_debt.csv")
    kept = {} if not os.path.exists(p) else {r.balance_date: (r.recourse_usd_mn + r.non_recourse_usd_mn) * 1e6 for r in pd.read_csv(p).itertuples()}
    for f in sorted(glob.glob(os.path.join(data_dir, "filings", "crwv_10-*.htm"))):
        got = tagged(open(f, encoding="utf-8", errors="replace").read(), CRWV_LINES)
        for day in {k[1] for k in got}:
            if all((n, day) in got for n in CRWV_LINES):
                v = sum(got[(n, day)] for n in CRWV_LINES)
                if day in kept and abs(kept[day] - v) > 1e6:
                    raise ValueError(f"CoreWeave's current debt at {day}: {v:,.0f} in {os.path.basename(f)}, {kept[day]:,.0f} in {p}")
                s.setdefault(day, v)
    for day, v in kept.items():
        s.setdefault(day, v)
    out = pd.Series(s, dtype=float)
    out.index = pd.to_datetime(out.index)
    return out.sort_index()

