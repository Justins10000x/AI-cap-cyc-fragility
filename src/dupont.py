"""
dupont.py -- why is the return on physical capital falling? Margin or capital piling up?

  return on capital = operating margin x capital turnover
                    = (operating income / revenue) x (revenue / average capital)

All over the last 4 quarters; capital as in returns.py (net PP&E incl. finance leases).
Because the identity is multiplicative, the change in log return splits exactly into the
change in log margin plus the change in log turnover. Shares are reported for the five
hyperscalers combined and for each company, between a start quarter and the latest.

Reading: a fall driven by TURNOVER (revenue per dollar of capital) with margins holding is the
overbuild signature -- capital is growing faster than the revenue it supports. A fall driven by
MARGIN is pricing or cost pressure.

Limits: turnover mixes businesses with very different capital needs (ads and software vs
cloud); a mix shift toward cloud lowers turnover without any overbuild. Revenue is total
company revenue, not AI revenue.
"""
from __future__ import annotations
import os
import numpy as np, pandas as pd
import circular_funding as cf
import returns as rt

DATA = os.environ.get("DATA_DIR", "data")
REV_TAGS = ("RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues")


def revenue(f: dict) -> pd.Series:
    """Quarterly revenue, pooling the two standard tags (companies switch between them)."""
    a, b = (cf.quarterly(f, t) for t in REV_TAGS)
    return a.combine_first(b).sort_index()


def panel(oi: pd.Series, rev: pd.Series, k: pd.Series) -> pd.DataFrame:
    d = pd.DataFrame({"op_income_q": oi, "revenue_q": rev, "capital": k}).sort_index()
    d = d[d.op_income_q.notna() & d.revenue_q.notna()]
    d["op_income_4q"] = d.op_income_q.rolling(4).sum()
    d["revenue_4q"] = d.revenue_q.rolling(4).sum()
    d["capital_avg"] = d.capital.rolling(5).mean()
    d["margin"] = d.op_income_4q / d.revenue_4q
    d["turnover"] = d.revenue_4q / d.capital_avg
    d["return_on_capital"] = d.margin * d.turnover
    return d


def split(start: pd.Series, end: pd.Series) -> dict:
    """Exact log split of the change in return on capital between two rows."""
    dm = np.log(end.margin / start.margin)
    dt = np.log(end.turnover / start.turnover)
    tot = dm + dt
    return dict(roc_start=start.return_on_capital, roc_end=end.return_on_capital,
                margin_start=start.margin, margin_end=end.margin,
                turnover_start=start.turnover, turnover_end=end.turnover,
                log_change=tot, from_margin=dm, from_turnover=dt,
                turnover_share=dt / tot if tot != 0 else np.nan)


def company(co: str) -> pd.DataFrame:
    f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
    rev = revenue(f)
    for t in REV_TAGS:
        cf.reconcile(f, t, since="2017-07-01")
    p = panel(cf.quarterly(f, "OperatingIncomeLoss"), rev, rt.capital(f, co))
    p["company"] = rt.LABEL[co]
    p["quarter"] = rt.calendar_quarter(p.index)
    return p


def combined(panels: pd.DataFrame) -> pd.DataFrame:
    h = panels[panels.company.isin([rt.LABEL[c] for c in rt.FIVE])].dropna(subset=["op_income_4q", "revenue_4q", "capital"])
    g = h.groupby("quarter")
    t = g[["op_income_4q", "revenue_4q", "capital"]].sum()
    t = t[g.company.nunique() == 5].copy()
    t["capital_avg"] = t.capital.rolling(5).mean()
    t["margin"] = t.op_income_4q / t.revenue_4q
    t["turnover"] = t.revenue_4q / t.capital_avg
    t["return_on_capital"] = t.margin * t.turnover
    return t


STARTS = ("2021Q3", "2024Q3")   # pre-boom peak of return on capital; two years ago

if __name__ == "__main__":
    panels = pd.concat([company(c) for c in rt.FIVE])
    C = combined(panels)
    os.makedirs("results", exist_ok=True)
    C.to_csv("results/dupont_combined.csv")
    P = lambda x: f"{x:.0%}"
    rows = []
    for s in STARTS:
        r = split(C.loc[pd.Period(s, "Q")], C.iloc[-1])
        rows.append(dict(who="five combined", start=s, end=str(C.index[-1]), **r))
    for name, d in panels.groupby("company", sort=False):
        d = d.dropna(subset=["return_on_capital"]).set_index("quarter")
        for s in STARTS:
            rows.append(dict(who=name, start=s, end=str(d.index[-1]),
                             **split(d.loc[pd.Period(s, "Q")], d.iloc[-1])))
    R = pd.DataFrame(rows)
    R.to_csv("results/dupont_split.csv", index=False)
    pd.set_option("display.width", 220)
    print("return on capital = operating margin x revenue per $ of capital (last 4 quarters)\n")
    out = pd.DataFrame({
        "who": R.who, "from": R.start, "to": R.end,
        "return": R.roc_start.map(P) + " -> " + R.roc_end.map(P),
        "margin": R.margin_start.map(P) + " -> " + R.margin_end.map(P),
        "revenue per $ capital": R.turnover_start.map(lambda x: f"{x:.2f}") + " -> " + R.turnover_end.map(lambda x: f"{x:.2f}"),
        "margin change": (np.exp(R.from_margin) - 1).map(lambda x: f"{x:+.0%}"),
        "turnover change": (np.exp(R.from_turnover) - 1).map(lambda x: f"{x:+.0%}")})
    print(out.to_string(index=False))
