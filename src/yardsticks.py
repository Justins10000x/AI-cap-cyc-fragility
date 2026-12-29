"""
yardsticks.py -- who depends on new money? The same seven companies on three measures of spending.

closed_window.py (X051) multiplies the latest quarter by four. Capital spending is lumpy, and in the latest quarter Oracle and Amazon had their heaviest ever. SpaceX was then judged on its plan (X069) and
they weren't. This puts all seven on the same footing (experiments/log.csv X072, 29 December 2026). Own money is unchanged from closed_window.py and spacex.py.

  latest       the latest quarter x 4 (as registered)
  next         the next quarter that the company's own plan implies x 4: (plan - spent so far) / quarters left, cash part only
  year_ahead   analysts' 2027, or the company's own yearly plan where that is all there is

A description. The plans were known when this was written; nothing is tested.

    python3 src/yardsticks.py      -> results/yardsticks.csv
"""
from __future__ import annotations
import os

import pandas as pd

import closed_window as cw
import spacex as sx

PLANS = os.path.join(os.environ.get("REPORTED_DIR", "reported"), "next_quarter_plans.csv")


def implied(r) -> float:
    """$bn the plan leaves for each quarter that is left"""
    return (r.plan - r.spent_so_far) / r.quarters_left * r.cash_share


def table(own: dict, latest: dict, plans: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in plans.itertuples():
        s = {"latest": 4 * latest[r.company], "next": 4 * implied(r), "year_ahead": r.year_ahead}
        rows.append(dict(company=r.company, own_money=own[r.company], last_quarter=latest[r.company], next_quarter=implied(r),
                         **{f"covered_{k}": own[r.company] / v for k, v in s.items()}, **{f"short_{k}": max(0.0, v - own[r.company]) for k, v in s.items()}, **{f"spending_{k}": v for k, v in s.items()}))
    return pd.DataFrame(rows)


def main() -> None:
    P = {n: cw.panel(c) for c, n in cw.LABEL.items()}; P["SpaceX"] = sx.panel(sx.read())
    t = table({n: cw.fund(p, **cw.CENTRAL)["own_money"] for n, p in P.items()}, {n: p.capex.iloc[-1] for n, p in P.items()}, pd.read_csv(PLANS))
    t.to_csv("results/yardsticks.csv", index=False, float_format="%.2f")
    print(t.drop(columns=[c for c in t if c.startswith("spending")]).round(2).to_string(index=False))
    for k in ("latest", "next", "year_ahead"):
        six = t[t.company != "SpaceX"]
        print(f"{k:11} the six: {six[f'short_{k}'].sum():.0f} of {six[f'spending_{k}'].sum():.0f} ({six[f'short_{k}'].sum() / six[f'spending_{k}'].sum():.0%}); with SpaceX {t[f'short_{k}'].sum():.0f} of {t[f'spending_{k}'].sum():.0f} ({t[f'short_{k}'].sum() / t[f'spending_{k}'].sum():.0%})")


if __name__ == "__main__":
    main()
