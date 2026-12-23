"""
window_forward.py -- how large can 2027 spending get before each company needs outside money? The closed-window test (X051) turned
forward, for the day the 2027 plans are given. Rules fixed before the first run (experiments/log.csv X052).

  own money 2027 = operating cash flow x (1 + growth) + liquid funds x 0.75 - debt due within a year - dividends - new rent
                   operating cash flow and dividends of the last four quarters, balances at the latest quarter-end
  growth           none / half / all of each company's own growth over the last year (four quarters on the four before). Half is central.
                   A fall counts in full in every case
  new rent         signed leases that haven't started (reported/hidden_obligations.csv): undiscounted total / term is a year's rent.
                   Starts are spread evenly from now to twice the average wait, so rent paid within the year = rent x 1/(2 x wait) x 1/2,
                   and never more than half the first year's rent. The full yearly rent, once all have started, is shown beside it
  ceiling          the 2027 spending that own money just covers: above it, new money is needed
  steady           the same without the cash pile: operating cash flow - dividends. Above it, the company is running down cash or borrowing
  against          the latest quarter x 4, and analysts' 2027 figures (reported/capex_estimates.csv, the newest set covering all four).
                   Analysts' figures for Microsoft and Meta may include finance leases, so they overstate cash spending

    python3 src/window_forward.py      -> results/window_forward.csv
"""
from __future__ import annotations
import pandas as pd

import closed_window as cw

GROWTH = {"none": 0.0, "half": 0.5, "all": 1.0}
KEPT = 0.25
FOUR = ("Microsoft", "Alphabet", "Amazon", "Meta")


def new_rent(total: float, term: float, wait: float) -> tuple:
    """(rent paid within a year, yearly rent once everything has started)"""
    full = total / term
    return full * min(1.0, 1 / (2 * wait)) / 2, full


def ahead(p: pd.DataFrame, rent: float, share: float) -> dict:
    four, before = p.tail(4), p.iloc[-8:-4]
    ocf, g = four.ocf.sum(), four.ocf.sum() / before.ocf.sum() - 1
    div = four.dividends.fillna(0).sum()
    flow = ocf * (1 + (g if g < 0 else g * share))
    return dict(ocf_last_year=ocf, growth_last_year=g, ocf_2027=flow, ceiling=flow + p.liquid.iloc[-1] * (1 - KEPT) - p.due.iloc[-1] - div - rent,
                steady=flow - div - rent, spent_last_year=four.capex.sum(), latest_x4=4 * p.capex.iloc[-1])


def analysts() -> pd.Series:
    e = pd.read_csv("reported/capex_estimates.csv")
    e = e[(e.year == 2027) & e.company.isin(FOUR)]
    sets = [(d, x) for (d, _), x in e.groupby(["published", "forecaster"]) if set(x.company) == set(FOUR)]
    return max(sets, key=lambda t: t[0])[1].set_index("company").value_usd_bn


def main() -> None:
    h = pd.read_csv("reported/hidden_obligations.csv")
    h = h[h["item"] == "leases_not_commenced"].set_index("node")
    a, rows = analysts(), []
    for c, name in cw.LABEL.items():
        r, full = new_rent(h.usd_bn[c], h.terms_years[c], h.start_years[c])
        p = cw.panel(c)
        for k, s in GROWTH.items():
            rows.append(dict(company=name, growth_case=k, **ahead(p, r, s), rent_2027=r, rent_when_all_started=full, analysts_2027=a.get(name, float("nan"))))
    t = pd.DataFrame(rows)
    f = t[t.company.isin(FOUR)].groupby("growth_case", sort=False).sum(numeric_only=True).reset_index().assign(company="the four")
    f["growth_last_year"] = float("nan")
    t = pd.concat([t, f])
    t["ceiling_over_last_year"] = t.ceiling / t.spent_last_year - 1
    t["ceiling_over_latest_x4"] = t.ceiling / t.latest_x4 - 1
    t.to_csv("results/window_forward.csv", index=False, float_format="%.3f")
    print(t.drop(columns=["ocf_last_year"]).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
