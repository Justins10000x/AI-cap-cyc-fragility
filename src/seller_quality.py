"""
seller_quality.py -- the Cisco-2001 check on the seller side of the loop (Nvidia).

Cisco's collapse in 2001 showed first in its inventory and supplier commitments, then in a large
write-down. The classic earnings-quality signs, from Nvidia's SEC filings:

  inventory days     inventory / quarterly cost of revenue x 91
  collection days    receivables / quarterly revenue x 91        (also watch-list light T7)
  cash conversion    operating cash flow / net income, 4 quarters; also EXCLUDING gains on
                     investments (after tax at the 4-quarter effective rate), which are non-cash
  accruals           (net income - operating cash flow), 4 quarters / average total assets (Sloan 1996)
  provisions         inventory and excess purchase-commitment provisions / quarterly revenue
  commitments        supply and capacity commitments (filing text; reported/watchlist_readings.csv)

Reference points: Nvidia's own 2022 downturn (inventory days peaked at 212, collection days at 75)
and 2024-25, when the boom was well under way.

Limits: Nvidia stopped tagging total purchase obligations after July 2025, so commitments come
from the filing text, and their definition widened (the 10-K says "inventory purchase and
long-term supply and capacity obligations"); the October 2026 quarter's 10-Q is not yet filed.
"""
from __future__ import annotations
import os
import numpy as np, pandas as pd
import circular_funding as cf
from nvda_valuation import quarterly_revenue

DATA = os.environ.get("DATA_DIR", "data")
PRETAX = "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"
# the write-down tag's derived quarters miss the FY2026 10-K total by $36M (0.9%); tolerance $50M
REC_TOL = {"InventoryWriteDown": 50e6}


def panel(rev: pd.Series, f: dict) -> pd.DataFrame:
    q = lambda t: cf.quarterly(f, t)
    i = lambda t: cf.instant(f, t)
    d = pd.DataFrame({"revenue": rev, "cost_of_revenue": q("CostOfRevenue"), "net_income": q("NetIncomeLoss"),
                      "ocf": q("NetCashProvidedByUsedInOperatingActivities"), "inv_gains": q("GainLossOnInvestments"),
                      "pretax": q(PRETAX), "tax": q("IncomeTaxExpenseBenefit"), "provisions": q("InventoryWriteDown"),
                      "inventory": i("InventoryNet"), "receivables": i("AccountsReceivableNetCurrent"),
                      "assets": i("Assets")}).sort_index()
    d = d[d.revenue.notna()]
    d["inventory_days"] = d.inventory / d.cost_of_revenue * 91
    d["collection_days"] = d.receivables / d.revenue * 91
    s4 = lambda c: d[c].rolling(4).sum()
    taxrate = (s4("tax") / s4("pretax")).clip(0, .35)
    d["cash_conversion"] = s4("ocf") / s4("net_income")
    d["net_income_ex_gains"] = d.net_income - d.inv_gains.fillna(0) * (1 - taxrate)
    d["cash_conversion_ex_gains"] = s4("ocf") / s4("net_income_ex_gains")
    d["accruals"] = (s4("net_income") - s4("ocf")) / d.assets.rolling(5).mean()
    d["provisions_pct_revenue"] = d.provisions / d.revenue
    return d


def nvda_panel() -> pd.DataFrame:
    f = cf.load_facts(os.path.join(DATA, "nvda_companyfacts.json"))
    for t in ("CostOfRevenue", "NetIncomeLoss", "NetCashProvidedByUsedInOperatingActivities",
              "GainLossOnInvestments", "InventoryWriteDown"):
        cf.reconcile(f, t, tol=REC_TOL.get(t, 1e6), since="2023-01-01")
    rev = quarterly_revenue(os.path.join(DATA, "nvda_revenue.json")).set_index("period_end").value
    return panel(rev, f)


if __name__ == "__main__":
    d = nvda_panel()
    os.makedirs("results", exist_ok=True)
    d.to_csv("results/seller_quality_nvda.csv")
    cols = ["inventory_days", "collection_days", "cash_conversion", "cash_conversion_ex_gains", "accruals",
            "provisions_pct_revenue"]
    pd.set_option("display.width", 220)
    show = d[["revenue", "inventory", "receivables"]].div(1e9).round(1).join(d[cols].round(2))
    print("Nvidia earnings quality, by fiscal quarter ($B; days; ratios)")
    print(show[show.index >= "2022-01-01"].to_string())
    ref = lambda a, b: d[(d.index >= a) & (d.index <= b)]
    print("\nreference ranges:")
    for name, (a, b) in {"2022 downturn (Jul 2022 - Apr 2023)": ("2022-07-01", "2023-05-01"),
                         "2024-25 boom (Apr 2024 - Jul 2025)": ("2024-04-01", "2025-07-31")}.items():
        r = ref(a, b)
        print(f"  {name}: inventory days {r.inventory_days.min():.0f}-{r.inventory_days.max():.0f}, "
              f"collection days {r.collection_days.min():.0f}-{r.collection_days.max():.0f}, "
              f"cash conversion ex gains {r.cash_conversion_ex_gains.min():.2f}-{r.cash_conversion_ex_gains.max():.2f}, "
              f"provisions {r.provisions_pct_revenue.min():.1%}-{r.provisions_pct_revenue.max():.1%}")

    # how large are next fiscal year's supply commitments against the cost of goods implied by
    # each revenue scenario (accelerator.py), at the latest quarter's cost-of-revenue share?
    rep = pd.read_csv(os.path.join(os.environ.get("REPORTED_DIR", "reported"), "nvda_reported.csv")).set_index("item").value.astype(float)
    sc_path = "results/accelerator_scenarios.csv"
    if os.path.exists(sc_path):
        cost_share = d.cost_of_revenue.iloc[-1] / d.revenue.iloc[-1]
        sc = pd.read_csv(sc_path)
        fy28 = rep["supply_commitments_fy2028"] * 1e9
        guide = sc.nvda_at_ratio.iloc[0] + sc.gap_to_guide.iloc[0]
        print(f"\nfiscal-2028 supply commitments {fy28/1e9:.0f}B vs cost of goods at {cost_share:.0%} of revenue:")
        for name, rv in [("guide", guide)] + list(zip(sc.forecast, sc.nvda_at_ratio)):
            print(f"  {name}: revenue {rv/1e9:,.0f}B -> cost of goods {cost_share*rv/1e9:,.0f}B; commitments = {fy28/(cost_share*rv):.0%} of it")
        print(f"  commitments alone exceed cost of goods if fiscal-2028 revenue < {fy28/cost_share/1e9:,.0f}B")

    # S2 bar for the next quarter: operating cash flow needed to stay at or above 0.70, if net
    # income excluding investment gains equals the latest quarter's
    o, n = d.ocf.dropna().tail(4), d.net_income_ex_gains.dropna().tail(4)
    bar = 0.70 * (n.iloc[1:].sum() + n.iloc[-1]) - o.iloc[1:].sum()
    print(f"\nS2 next quarter: trips if operating cash flow < {bar/1e9:.1f}B "
          f"(latest quarter {o.iloc[-1]/1e9:.1f}B), if net income ex gains repeats {n.iloc[-1]/1e9:.1f}B")
