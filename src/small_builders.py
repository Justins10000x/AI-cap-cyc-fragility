"""
small_builders.py -- if new money stopped for a year, how far could the smaller data-centre builders get on their own?

closed_window.py asked this of the six big spenders. The companies whose lenders have already hesitated are smaller: they build for the giants,
CoreWeave and the labs, mostly on borrowed money. Rules fixed before the first run (experiments/log.csv X061).

  who        Applied Digital, Cipher, Core Scientific, IREN, TeraWulf: every candidate in reported/census_nodes.csv that builds for AI tenants and
             files quarterly with the SEC in its data feed. Nebius is left out: its quarterly figures aren't in the feed.
  control    Digital Realty and Equinix, long-established landlords. If they look just as weak, a low number is what a landlord looks like, not a warning.
  own money  a year's operating cash flow + 75% of free cash + ALL restricted cash - debt due within a year - a year's dividends
             Restricted cash counts in full because most of it is bond money set aside to finish a building. (Leans against the thesis: some of it is a
             reserve for interest.) closed_window.py doesn't count it; the variants show both.
  spending   the latest quarter's capital spending x 4
  covered    own money / spending, never below 0. 12 x covered = months of building already paid for
  grid       cash flow: last four quarters, or last two x 2; spending: latest x 4, or last four; free cash kept 0/25/50%; restricted cash counted or not;
             debt rolled over 0/100% (48 variants)
  due        debt shown as current on the balance sheet; 0 if the balance sheet has no such line (read by hand, reported/small_builders.csv)
  promised   signed commitments to spend, from the filing's own words (same file). own money / promised is shown beside covered
  since      a second reading adds money raised after the balance date and debt from it that falls due within a year (same file)

A test of dependence, not a forecast. Companies would slow down before running out, and tenants may step in.

DEPARTURES, all made while reading the filings and before any ratio was computed:
  1. IREN puts chips on a cash-flow line of their own, which the usual tag misses (2.7bn against 2.1bn). Both count as capital spending.
  2. Digital Realty's figures in the SEC feed stop in March 2026; the next two quarters come from its September filing, split in half.
  3. A third reading adds loans signed but not drawn and prepayments signed but not received, because IREN's own plan leans on them.
  4. Applied Digital and TeraWulf state no total for signed commitments, so they have no "promised" figure.

SECOND VERSION (25 December 2026, X064), after the audit's A051 and Astra's AS020. The rule above is kept as registered; column covered_x061 still shows it.
  - Restricted cash counts only if the filing says it is for building, or expects to release it within a year. The first version's reason ("most of it is bond money set
    aside to finish a building") holds for two-thirds of it. The rest is reserves for debt payments and security for power contracts.
  - IREN's share sale after September (630m) was missed and is in. TeraWulf's December notes are priced but not closed, so they have a column of their own.
  - without_paid_ahead: IREN's and Nebius's cash flow is mostly customers paying before they are served. That money comes with new orders and could stop too.
  - Nebius is added, by hand from its 6-Ks. Astra rebuilt it independently and got the same 0.387 (AS024); two of its quarterly splits are used here.
  - 72 variants: restricted cash for building only, all of it, or none.

    python3 src/small_builders.py      -> results/small_builders.csv, small_builders_grid.csv
"""
from __future__ import annotations
import itertools
import os

import numpy as np
import pandas as pd

import circular_funding as cf

DATA = os.environ.get("DATA_DIR", "data")
READ = os.path.join(os.environ.get("REPORTED_DIR", "reported"), "small_builders.csv")
BUILDERS = {"apld": "Applied Digital", "cifr": "Cipher", "corz": "Core Scientific", "iren": "IREN", "wulf": "TeraWulf"}
ADDED = {"nbis": "Nebius"}                      # not in the SEC feed: every figure is read by hand
CONTROL = {"dlr": "Digital Realty", "eqix": "Equinix"}
PPE = "PaymentsToAcquirePropertyPlantAndEquipment"
CAPEX = dict.fromkeys(BUILDERS, PPE) | {"apld": "PaymentsToAcquireProductiveAssets", "dlr": "PaymentsToDevelopRealEstateAssets", "eqix": "PaymentsToAcquireOtherPropertyPlantAndEquipment"}
DIVS = ("PaymentsOfDividends", "PaymentsOfDividendsPreferredStockAndPreferenceStock")
ALL_CASH = "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"
ALL_CASH_OLD = "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalentsIncludingDisposalGroupAndDiscontinuedOperations"
CENTRAL = dict(ocf="last 4", capex="latest", kept=0.25, restricted="for building", rolled=0.0)
GRID = [dict(zip(CENTRAL, v)) for v in itertools.product(("last 4", "last 2"), ("latest", "last 4"), (0.0, 0.25, 0.5), ("for building", "all", "none"), (0.0, 1.0))]


def read_by_hand(path: str = READ) -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=["date"])


def panel(co: str, hand: pd.DataFrame) -> pd.DataFrame:
    """Quarterly inputs in $M, the filings' own figures added where the SEC feed has none (or, for capex, misses a line)"""
    f = {} if co in ADDED else cf.load_facts(os.path.join(DATA, f"census_{co}_companyfacts.json"))
    q = lambda t: cf.quarterly(f, t) / 1e6 if t in f else pd.Series(dtype=float)
    i = lambda t: cf.instant(f, t) / 1e6 if t in f else pd.Series(dtype=float)
    p = pd.DataFrame({"ocf": q("NetCashProvidedByUsedInOperatingActivities"), "capex": q(CAPEX.get(co)), "fin": q("NetCashProvidedByUsedInFinancingActivities"),
                      "dividends": next((s for s in map(q, DIVS) if len(s) and s.index[-1] >= pd.Timestamp("2026-03-01")), pd.Series(dtype=float))})
    mine = hand[hand.company == co]
    for r in mine[mine.item.isin(["ocf", "capex", "fin", "dividends"])].itertuples():
        old = p[r.item].get(r.date, np.nan)
        if old == old and co != "iren":
            raise ValueError(f"{co} {r.item} {r.date.date()}: the feed now has a figure; drop the one read by hand")
        p.loc[r.date, r.item] = r.usd_mn + (old if old == old else 0.0)
    p.index = pd.DatetimeIndex(p.index)
    p = p.sort_index().dropna(subset=["ocf", "capex"])
    p["dividends"] = p.dividends.fillna(0.0)
    cash, total = i("CashAndCashEquivalentsAtCarryingValue"), i(ALL_CASH)
    if not len(total) or total.index[-1] < p.index[-1]:
        total = i(ALL_CASH_OLD)
    one = lambda item: {r.date: r.usd_mn for r in mine[mine.item == item].itertuples()}
    p["cash"] = pd.Series({**cash.to_dict(), **one("cash")}).reindex(p.index)
    if co == "eqix":
        p["cash"] += i("ShortTermInvestments").reindex(p.index).fillna(0.0)
    p["restricted"] = pd.Series({**total.to_dict(), **one("all_cash")}).reindex(p.index) - pd.Series({**cash.to_dict(), **one("cash")}).reindex(p.index)
    p["for_building"], p["due"] = (pd.Series(one(k), dtype=float).reindex(p.index) for k in ("for_building", "due"))
    return p


def fund(p: pd.DataFrame, ocf: str, capex: str, kept: float, restricted: str, rolled: float, extra: float = 0.0) -> dict:
    """One case at the panel's last quarter. extra: money raised since, less debt from it that falls due"""
    four, last = p.tail(4), p.iloc[-1]
    if len(four) < 4 or (four.index[-1] - four.index[0]).days > 300 or last[["cash", "restricted", "for_building", "due"]].isna().any():
        raise ValueError("four quarters in a row and a full balance sheet are needed")
    cash = four.ocf.sum() if ocf == "last 4" else 2 * p.ocf.tail(2).sum()
    spend = 4 * last.capex if capex == "latest" else four.capex.sum()
    counted = {"for building": last.for_building, "all": last.restricted, "none": 0.0}[restricted]
    own = max(0.0, cash + last.cash * (1 - kept) + counted - last.due * (1 - rolled) - four.dividends.sum() + extra)
    return dict(cash_flow=cash, free_cash=last.cash, restricted_cash=last.restricted, for_building=counted, due=last.due, dividends=four.dividends.sum(), own_money=own, spending=spend,
                covered=own / spend, at_risk=max(0.0, spend - own))


def main() -> None:
    hand = read_by_hand()
    since = hand.pivot_table(index="company", columns="item", values="usd_mn", aggfunc="sum")
    get = lambda c, k: float(since.at[c, k]) if k in since and since.at[c, k] == since.at[c, k] else 0.0
    rows, grid = [], []
    for c, name in {**BUILDERS, **ADDED, **CONTROL}.items():
        p = panel(c, hand)
        a = fund(p, **CENTRAL)
        new = get(c, "raised_since") - get(c, "due_since")
        b, d = fund(p, **CENTRAL, extra=new), fund(p, **CENTRAL, extra=new + get(c, "undrawn"))
        deal, ahead = fund(p, **CENTRAL, extra=new + get(c, "priced_not_closed")), fund(p, **CENTRAL, extra=-get(c, "paid_ahead"))
        old = fund(p, **{**CENTRAL, "restricted": "all"})
        promised = get(c, "promised") or np.nan
        rows.append(dict(company=name, group="builder" if c in BUILDERS else "added" if c in ADDED else "control", as_of=p.index[-1].date(), **a, months=12 * a["covered"], promised=promised,
                         covers_promised=a["own_money"] / promised, cash_flow_over_spending=a["cash_flow"] / a["spending"], covered_with_raised_since=b["covered"], covered_with_undrawn_too=d["covered"],
                         covered_if_priced_deals_close=deal["covered"], without_paid_ahead=ahead["covered"], covered_x061=old["covered"],
                         raised_last_year=float(p.fin.tail(4).sum() + p.dividends.tail(4).sum())))
        grid += [dict(company=name, **k, covered=fund(p, **k)["covered"]) for k in GRID]
    R, G = pd.DataFrame(rows), pd.DataFrame(grid)
    R = R.merge(G.groupby("company").covered.agg(lowest="min", middle="median", highest="max"), left_on="company", right_index=True)
    R.to_csv("results/small_builders.csv", index=False, float_format="%.3f")
    G.to_csv("results/small_builders_grid.csv", index=False, float_format="%.3f")
    print(R.set_index("company").drop(columns=["group"]).T.to_string(float_format=lambda x: f"{x:,.2f}"))
    b = R[R.group == "builder"]
    print(f"the five together: spending {b.spending.sum() / 1e3:.1f}bn a year, own money {b.own_money.sum() / 1e3:.1f}bn, at risk {b.at_risk.sum() / 1e3:.1f}bn, raised in the last year {b.raised_last_year.sum() / 1e3:.1f}bn")


if __name__ == "__main__":
    main()
