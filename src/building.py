"""
building.py -- the five giants' building, however it is paid for. A line to stand beside event C (audit A077).

C reads cash paid for property and equipment. From 2027 Amazon can buy up to 80bn of equipment with a supplier's loan, which its filing books as debt, and Oracle has a supplier's loan of up to 15.7bn. So C could
trip while building goes on; and because Amazon can pay up to a year late, cash could also keep flowing after orders have stopped. C, K and K2 are registered and don't change.

RULE, fixed on 31 December 2026, before any quarter that counts for C (2027 Q1 to 2028 Q4) has begun:
  building = cash paid for property and equipment + rise in equipment received but not yet paid for + equipment bought with a supplier's or vendor's loan + new finance leases
  Quarter by quarter, the same five companies, the same calendar as C. Each part as the company's own filing states it. What a company doesn't state is left out for every quarter: Microsoft gives no
  unpaid figure, and Meta gives new finance leases only once a year, so they are left out for Meta.
  Hardware that customers bring themselves isn't in it: the company doesn't own it.
  Wherever C is reported, this line's growth on the year is shown for the same quarter:
    C trips and building is down 20% or more too   -> "C, confirmed by building"
    C trips and building isn't                     -> "C on cash only: building fell by x"
    building is down 20% and C hasn't tripped      -> "a cut that cash doesn't show yet"
  A description. It scores nothing and changes no odds by itself.

Tags: CAPEX_TAG in hyperscalers.py; CapitalExpendituresIncurredButNotYetPaid (a pile: its change is taken) for Alphabet, Meta and Oracle; RightOfUseAssetObtainedInExchangeForFinanceLeaseLiability for new
finance leases. Amazon's quarterly change in unpaid equipment and all supplier loans are read by hand (reported/building_by_hand.csv).

    python3 src/building.py      -> results/building.csv
"""
from __future__ import annotations
import os

import numpy as np
import pandas as pd

import circular_funding as cf
import unpaid_bills as ub
from hyperscalers import NAMES

DATA = os.environ.get("DATA_DIR", "data")
HAND = os.path.join(os.environ.get("REPORTED_DIR", "reported"), "building_by_hand.csv")
LEASE = "RightOfUseAssetObtainedInExchangeForFinanceLeaseLiability"
NO_LEASES = ("meta",)
FIRST = pd.Period("2025Q3")


def verdict(cash: float, building: float, line: float = -0.20) -> str:
    """cash, building: growth on the year"""
    c, b = cash <= line + 1e-12, building <= line + 1e-12
    return "C, confirmed by building" if c and b else f"C on cash only: building {building:+.0%}" if c else "a cut that cash doesn't show yet" if b else "neither"


def parts(co: str, hand: pd.DataFrame) -> pd.DataFrame:
    f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json")); cash = ub.spending(f, co)
    if co == "amzn":
        h = hand[(hand.company == "Amazon") & (hand["item"] == "rise_in_unpaid") & hand.period.str.contains("Q")]
        rise = pd.Series(h.usd_bn.to_numpy(float), index=pd.PeriodIndex(h.period, freq="Q"))
    elif co == "msft":
        rise = pd.Series(0.0, index=cash.index)                     # not stated
    else:
        rise = ub.pile(f, ub.SINCE.get(co, "")).reindex(cash.index).diff()
    if LEASE in f and co not in NO_LEASES:
        q = cf.quarterly(f, LEASE) / 1e9; q.index = pd.PeriodIndex(q.index, freq="Q"); lease = q[~q.index.duplicated()]
    else:
        lease = pd.Series(0.0, index=cash.index)
    h = hand[(hand.company == NAMES[co]) & (hand["item"] == "supplier_loans_for_equipment")]
    loan = pd.Series(h.usd_bn.to_numpy(float), index=pd.PeriodIndex(h.period, freq="Q")).reindex(cash.index).fillna(0.0)
    return pd.DataFrame(dict(cash=cash, unpaid=rise.reindex(cash.index), leases=lease.reindex(cash.index), loans=loan))


def table() -> pd.DataFrame:
    hand, rows = pd.read_csv(HAND), []
    for co, name in NAMES.items():
        p = parts(co, hand); p = p[p.index >= FIRST]
        for q, r in p.iterrows():
            rows.append(dict(quarter=str(q), company=name, **r.to_dict(), building=r.sum(skipna=False)))
    return pd.DataFrame(rows)


def main() -> None:
    t = table(); t.to_csv("results/building.csv", index=False, float_format="%.3f")
    for q in ("2025Q3", "2026Q3"):
        print(q); print(t[t.quarter == q].drop(columns="quarter").round(1).to_string(index=False))
    s = t.groupby("quarter")[["cash", "building"]].agg(lambda x: x.sum() if len(x) == 5 and x.notna().all() else np.nan)
    g = s.loc["2026Q3"] / s.loc["2025Q3"] - 1
    print(s.round(1).to_string()); print(f"2026Q3 on the year: cash {g.cash:+.0%}, building {g.building:+.0%} -> {verdict(g.cash, g.building)}")


if __name__ == "__main__":
    main()
