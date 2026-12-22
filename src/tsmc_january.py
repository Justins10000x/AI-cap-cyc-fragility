"""
tsmc_january.py -- base rates for research's questions on TSMC's fourth-quarter results (release tsmc-q4-2026, 14 Jan 2027).
Classes named before the data was collected (experiments/log.csv X050), on reported/tsmc_january_guides.csv, 2019 to 2026.

  capex   January plan's midpoint over the year before's spending, against the threshold over 62 (this year's $60-64B budget)
  Q1      first-quarter guide's midpoint over the fourth quarter's actual
  growth  growth guide over the year before's growth (only where that was positive), against 35 over this year's guided 44
  under   the year's spending below the low end of that January's plan (added after the data was seen)

    python3 src/tsmc_january.py     -> results/tsmc_january_base_rates.csv
"""
from __future__ import annotations
import pandas as pd

from question_base_rates import succession

CAPEX_2026, GROWTH_2026 = 62.0, 44.0


def rates(g: pd.DataFrame) -> pd.DataFrame:
    g = g.sort_values("year")
    cap = (g.capex_low + g.capex_high) / 2 / g.prior_capex
    q1 = (g.q1_low + g.q1_high) / 2 / g.q4_actual
    up = g[(g.prior_growth > 0) & (g.year >= 2020)]            # as named in X050
    gr = up.growth_guide / up.prior_growth
    spent = g.prior_capex.shift(-1).dropna()                        # a year's spending is the next row's prior_capex
    rows = [("TSMC-Q4-CAPEX27-GE80", cap >= 80 / CAPEX_2026), ("TSMC-Q4-CAPEX27-GE70", cap >= 70 / CAPEX_2026),
            ("TSMC-Q4-Q1GUIDE-UP", q1 >= 1.0), ("TSMC-Q4-Q1GUIDE-GE5", q1 >= 1.05),
            ("TSMC-Q4-GROWTH27-GE35", gr >= 35 / GROWTH_2026), ("TSMC-Q4-CAPEX26-LT60", spent < g.capex_low.loc[spent.index])]
    return pd.DataFrame([dict(zip(("qid", "k", "n", "base_rate"), (q, *succession(h)))) for q, h in rows])


def main() -> None:
    r = rates(pd.read_csv("reported/tsmc_january_guides.csv"))
    r.to_csv("results/tsmc_january_base_rates.csv", index=False, float_format="%.3f")
    print(r.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
