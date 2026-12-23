"""
cushion.py -- do the four giants' earnings still pay for the build-out? Cash flow after dividends over capital spending, for Microsoft,
Alphabet, Amazon and Meta together. Proposed by the audit (A033) as the cleaner headline of the closed-window test: cash on hand is left
out, because borrowing fills it and so raises the older score.

  over_year   twelve months' flows over twelve months' spending
  over_pace   twelve months' flows over the latest quarter's spending x 4
  liquid_bn   their cash and short-term investments, part of it borrowed

A description, not a light: it falls because spending rises, and that is true of a healthy build-out too. No stress or easing line.

    python3 src/cushion.py      -> results/cushion.csv
"""
from __future__ import annotations
import pandas as pd

import closed_window as cw

FOUR = ("msft", "googl", "amzn", "meta")


def series(panels: dict, start: str = "2023-10-01") -> pd.DataFrame:
    p = {c: x.set_index(pd.PeriodIndex(x.index, freq="Q")) for c, x in panels.items()}
    add = lambda col: sum(x[col].fillna(0) if col == "dividends" else x[col] for x in p.values())
    flows, capex = add("ocf") - add("dividends"), add("capex")
    t = pd.DataFrame(dict(over_year=flows.rolling(4).sum() / capex.rolling(4).sum(), over_pace=flows.rolling(4).sum() / (4 * capex), liquid_bn=add("liquid")))
    return t[t.index >= pd.Period(start, freq="Q")].dropna()


def main() -> None:
    t = series({c: cw.panel(c) for c in FOUR})
    out = t.iloc[::-1].rename_axis("quarter").reset_index()
    out.to_csv("results/cushion.csv", index=False, float_format="%.2f")
    print(out.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
