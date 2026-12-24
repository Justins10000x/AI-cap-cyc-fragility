"""
closed_window.py -- if nobody lent or bought shares for a year, how much of its spending could each company pay for itself?

The audit's A030 found that lenders could absorb a failure, so the likelier channel is dearer or missing NEW money (mechanisms c and d
of R021). This measures who depends on it. Rules fixed before the first run (experiments/log.csv X051), six nodes, latest quarter-end:

  own money  = a year's operating cash flow + liquid funds x (1 - kept) - debt due within a year x (1 - rolled) - a year's dividends
  spending   = a year's capital spending at the recent pace. Buybacks stop. Signed leases that start within the year are NOT counted
  covered    = own money / spending, and never below 0
  at risk    = spending - own money, where positive: what must be raised or cut
  raised     = new outside money actually taken in the last four quarters: financing cash flow + dividends + buybacks

  central    operating cash flow of the last four quarters; spending at the latest quarter x 4; 25% of liquid funds kept; nothing rolled over
  grid       cash flow: last four quarters, or last two x 2; spending: latest quarter x 4, or last four; kept 0 / 25 / 50%; rolled 0 / 100%
             (24 variants). The central case and the range are reported together.
  history    the central rule at every quarter-end since September 2024, on the figures first reported

A test of dependence, not a forecast: a complete one-year shutdown for everyone is an extreme. Companies would also cut early, and
selling long-term investments, undrawn credit lines and customers' prepayments beyond the last year's are left out.

    python3 src/closed_window.py      -> results/closed_window.csv, closed_window_grid.csv, closed_window_history.csv
"""
from __future__ import annotations
import itertools
import os

import pandas as pd

import circular_funding as cf
import current_debt
from hyperscalers import CAPEX_TAG, NAMES, OCF_TAG
from runway import BUYBACK, DIV, ST_INV

DATA = os.environ.get("DATA_DIR", "data")
LABEL = dict(NAMES, crwv="CoreWeave")
CAPEX = dict(CAPEX_TAG, crwv="PaymentsToAcquirePropertyPlantAndEquipment")
SHORT = dict(ST_INV, crwv="MarketableSecuritiesCurrent")
DIVS = dict(DIV, crwv=[])
DUE = {"msft": "LongTermDebtCurrent", "googl": "LongTermDebtCurrent", "amzn": "LongTermDebtCurrent", "meta": "LongTermDebtCurrent",
       "orcl": "NotesPayableCurrent"}               # CoreWeave: current_debt.crwv
CENTRAL = dict(ocf="last 4", capex="latest", kept=0.25, rolled=0.0)
GRID = [dict(zip(("ocf", "capex", "kept", "rolled"), v)) for v in itertools.product(("last 4", "last 2"), ("latest", "last 4"), (0.0, 0.25, 0.5), (0.0, 1.0))]


def panel(co: str) -> pd.DataFrame:
    """Quarterly inputs in $B, indexed by quarter-end."""
    f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
    p = pd.DataFrame({"ocf": cf.quarterly(f, OCF_TAG), "capex": cf.quarterly(f, CAPEX[co]), "fin": cf.quarterly(f, "NetCashProvidedByUsedInFinancingActivities"),
                      "buybacks": cf.quarterly(f, BUYBACK)})
    p = p.dropna(subset=["ocf", "capex"])
    p.index = pd.DatetimeIndex(p.index)
    pooled = [x for t in DIVS[co] if t in f for x in f[t]["units"]["USD"]]
    p["dividends"] = cf.quarterly({"_d": {"units": {"USD": pooled}}}, "_d") if pooled else 0.0
    p["liquid"] = cf.instant(f, "CashAndCashEquivalentsAtCarryingValue") + cf.instant(f, SHORT[co]).reindex(p.index).fillna(0.0)
    p["due"] = current_debt.crwv(f, DATA) if co == "crwv" else cf.instant(f, DUE[co])
    return p.sort_index() / 1e9


def fund(p: pd.DataFrame, ocf: str, capex: str, kept: float, rolled: float) -> dict | None:
    """One case at the panel's last row. None if an input is missing."""
    four, two, last = p.tail(4), p.tail(2), p.iloc[-1]
    if len(four) < 4 or four[["ocf", "capex"]].isna().any().any() or pd.isna(last.liquid) or pd.isna(last.due):
        return None
    cash = four.ocf.sum() if ocf == "last 4" else 2 * two.ocf.sum()
    spend = 4 * last.capex if capex == "latest" else four.capex.sum()
    own = max(0.0, cash + last.liquid * (1 - kept) - last.due * (1 - rolled) - four.dividends.fillna(0).sum())
    raised = (four.fin + four.dividends.fillna(0) + four.buybacks.fillna(0)).sum(min_count=4)
    return dict(cash_flow=cash, liquid=last.liquid, due=last.due, dividends=four.dividends.fillna(0).sum(), own_money=own, spending=spend,
                covered=own / spend, at_risk=max(0.0, spend - own), raised=raised)


def main() -> None:
    P = {c: panel(c) for c in LABEL}
    now = pd.DataFrame([dict(company=LABEL[c], as_of=p.index[-1].date(), **fund(p, **CENTRAL)) for c, p in P.items()])
    G = pd.DataFrame([dict(company=LABEL[c], **k, **{x: r[x] for x in ("own_money", "spending", "covered", "at_risk")}) for c, p in P.items() for k in GRID for r in [fund(p, **k)]])
    g = G.groupby("company").covered.agg(lowest="min", middle="median", highest="max")
    now = now.merge(g, left_on="company", right_index=True)
    total = now[["cash_flow", "liquid", "due", "dividends", "own_money", "spending", "at_risk", "raised"]].sum()
    now.to_csv("results/closed_window.csv", index=False, float_format="%.3f")
    G.to_csv("results/closed_window_grid.csv", index=False, float_format="%.3f")
    H = []
    for c, p in P.items():
        for d in p.index[p.index >= "2024-09-01"]:
            r = fund(p[:d], **CENTRAL)
            if r:
                H.append(dict(company=LABEL[c], quarter=str(d.to_period("Q")), covered=r["covered"], own_money=r["own_money"], spending=r["spending"], at_risk=r["at_risk"], raised=r["raised"]))
    H = pd.DataFrame(H)
    H.to_csv("results/closed_window_history.csv", index=False, float_format="%.3f")
    print(now.round(2).to_string(index=False))
    print(f"together: spending {total.spending:,.0f}, at risk {total.at_risk:,.0f} ({total.at_risk / total.spending:.0%}); raised in the last year {total.raised:,.0f}")
    print(H.pivot(index="quarter", columns="company", values="covered").round(2).to_string())
    byv = G.groupby(["ocf", "capex", "kept", "rolled"])[["at_risk", "spending"]].sum()
    s = byv.at_risk / byv.spending
    print(f"share of spending at risk over the 24 variants: {s.min():.0%} to {s.max():.0%}, median {s.median():.0%}")


if __name__ == "__main__":
    main()
