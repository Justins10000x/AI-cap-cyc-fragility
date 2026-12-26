"""
customer_advances.py -- customers paying ahead at CoreWeave, Nebius and IREN, on four lines (proposed by research, counted the audit's way: A061).

  billed ahead     the rise in deferred revenue over the quarter: what they invoiced for service not yet given, less what they used up
  not yet paid     the rise in unpaid bills (receivables)
  net              billed ahead less not yet paid: the cash that came in early
  can be cancelled a balance, not a flow: advances on contracts the customer may cancel. Only CoreWeave shows it ("customer liabilities"). IREN and Nebius don't say, which isn't zero

From the cash-flow statement, not the balance sheet: when CoreWeave moved 1.9bn of advances out of deferred revenue in September, the cash-flow line still counted them.
CoreWeave and IREN from the SEC data feed; Nebius and the cancellable line by hand (reported/customer_advances.csv).
A DESCRIPTION: no threshold, no block, nothing on 7 February.

    python3 src/customer_advances.py          -> results/customer_advances.csv (the three together), customer_advances_by_company.csv
    python3 src/customer_advances.py odds     -> prints the rough sum behind CRWV-PAIDAHEAD-2026Q4-GE3 (forecasts/notes_2026-12-27_paid_ahead.md)
"""
from __future__ import annotations
import os
import sys

import numpy as np
import pandas as pd

import circular_funding as cf

DATA = os.environ.get("DATA_DIR", "data")
READ = os.path.join(os.environ.get("REPORTED_DIR", "reported"), "customer_advances.csv")
FEED = {"CoreWeave": ("crwv_companyfacts.json", "IncreaseDecreaseInAccountsReceivable"), "IREN": ("census_iren_companyfacts.json", "IncreaseDecreaseInAccountsAndOtherReceivables")}
AHEAD = "IncreaseDecreaseInContractWithCustomerLiability"


def lines(hand: pd.DataFrame, feed: dict | None = None) -> pd.DataFrame:
    """One row a company and quarter, $M. Quarters are those every company has."""
    rows = []
    for co, (path, unpaid) in FEED.items():
        f = cf.load_facts(os.path.join(DATA, path)) if feed is None else feed[co]
        a, u = cf.quarterly(f, AHEAD) / 1e6, cf.quarterly(f, unpaid) / 1e6
        rows += [dict(company=co, quarter=pd.Timestamp(d), billed_ahead=a[d], not_yet_paid=u[d]) for d in a.index.intersection(u.index)]
    flows = hand[hand.item != "can_be_cancelled"].pivot(index=["company", "quarter"], columns="item", values="usd_mn").reset_index()
    p = pd.concat([pd.DataFrame(rows), flows], ignore_index=True)
    p["net"] = p.billed_ahead - p.not_yet_paid
    c = hand[hand.item == "can_be_cancelled"][["company", "quarter", "usd_mn", "note"]].rename(columns={"usd_mn": "can_be_cancelled"})
    p = p.merge(c, on=["company", "quarter"], how="left")
    full = p.groupby("quarter").company.nunique()
    return p[p.quarter.isin(full[full == p.company.nunique()].index)].sort_values(["quarter", "company"]).reset_index(drop=True)


def together(p: pd.DataFrame) -> pd.DataFrame:
    """The three added up, $bn, newest first, then the last four quarters"""
    one = lambda v: f"{v / 1e3:.1f}"
    rows = []
    for q, g in sorted(p.groupby("quarter"), reverse=True)[:4]:
        c = g[g.can_be_cancelled.notna()]
        rows.append(dict(quarter=f"{q.year}Q{q.quarter}", **{k: one(g[k].sum()) for k in ("billed_ahead", "not_yet_paid", "net")},
                         can_be_cancelled="not stated" if c.empty else f"{c.can_be_cancelled.sum() / 1e3:.1f}" + (", at most" if c.note.str.startswith("at most").any() else "")))
    last = p[p.quarter.isin(sorted(p.quarter.unique())[-4:])]
    rows.append(dict(quarter="Four quarters", **{k: one(last[k].sum()) for k in ("billed_ahead", "not_yet_paid", "net")}, can_be_cancelled="a balance, not a sum"))
    return pd.DataFrame(rows)


def odds(n: int = 200_000, seed: int = 27) -> dict:
    """Rough: does CoreWeave's net for October to December reach 3bn? Every range is a judgement."""
    r = np.random.default_rng(seed)
    tri = lambda lo, mid, hi: r.triangular(lo, mid, hi, n)
    promised = 9.0 * tri(0.10, 0.50, 0.95) * tri(0.60, 0.95, 1.00) * tri(0.50, 0.95, 1.00)       # arrives by 31 Dec x really arrives x sits on a line the rule counts
    new_customer = 1.5 * (r.random(n) < 0.40)
    before_10_nov = tri(0.0, 0.2, 1.0)
    used_up = tri(0.35, 0.50, 0.80)                                                                 # advances turned into sales; 0.46 in the September quarter
    bills = tri(-1.0, 0.5, 1.8)                                                                     # rise in unpaid bills with sales up about 1.1bn; can fall if September's late ones are paid
    net = promised + new_customer + before_10_nov - used_up - bills
    return dict(chance=float((net >= 3.0).mean()), middle=float(np.median(net)), low=float(np.quantile(net, .1)), high=float(np.quantile(net, .9)))


def main() -> None:
    if sys.argv[1:] == ["odds"]:
        print({k: round(v, 2) for k, v in odds().items()}); return
    p = lines(pd.read_csv(READ, parse_dates=["quarter"]))
    p.drop(columns="note").to_csv("results/customer_advances_by_company.csv", index=False, float_format="%.1f", date_format="%Y-%m-%d")
    t = together(p); t.to_csv("results/customer_advances.csv", index=False)
    print(t.to_string(index=False)); print(p.pivot(index="quarter", columns="company", values="net").round(0).to_string())


if __name__ == "__main__":
    main()
