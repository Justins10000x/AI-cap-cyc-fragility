"""
history_ipe_check.py -- History v1 (4 Dec 2026) meant investment in INFORMATION-PROCESSING equipment and used FRED Y033RC1Q027SBEA,
which is investment in ALL equipment. This reruns it with the right series, Y034RC1Q027SBEA (data/hist_invest_ipe.csv).

Every rule, window, seed and test is history.py's, unchanged. Written before any figure of the right series was seen here (X054).
Only the events called "capex" and the signals A5 and A6 (lights H4 and H3) can move.

    python3 src/history_ipe_check.py     -> results/history_ipe_check.csv
"""
from __future__ import annotations
import os

import pandas as pd

import history as h

RIGHT = "hist_invest_ipe.csv"
SHOW = ["n_events", "hits", "late", "missed", "median_lead", "episodes", "false_alarms", "skill", "p_skill", "q_skill"]


def both(n_null: int = 2000) -> tuple:
    old = h.FILES["ipe"]
    out = {}
    try:
        for name, f in (("as published", old), ("right series", RIGHT)):
            h.FILES["ipe"] = f
            out[name] = h.run(n_null)
    finally:
        h.FILES["ipe"] = old
    return out["as published"], out["right series"]


def main() -> None:
    if not os.path.exists(os.path.join(h.DATA, RIGHT)):
        print(f"{RIGHT} isn't in data/ yet: run src/fetch_data.py")
        return
    (R0, e0, S0), (R1, e1, S1) = both()
    k = ["signal", "event"]
    t = R0[k + SHOW].merge(R1[k + SHOW], on=k, how="outer", suffixes=("_published", "_right"))
    t.to_csv("results/history_ipe_check.csv", index=False, float_format="%.3f")
    for n, e in (("published", e0), ("right", e1)):
        print(f"IT capex downturns, {n}: " + ", ".join(f"{x:%Y-%m}" for x in e["capex"]))
    c = t[(t.event == "capex") | t.signal.isin(["earnings_squeeze", "capex_decel", "any3"])]
    print(c[k + [f"{x}_{y}" for x in ("hits", "n_events", "false_alarms", "episodes", "skill", "q_skill") for y in ("published", "right")]].round(3).to_string(index=False))
    for s, code in (("capex_decel", "H3"), ("earnings_squeeze", "H4")):
        a, b = S0[s].dropna(), S1[s].dropna()
        same = (a.reindex(b.index) == b).mean()
        print(f"{code} now: published {'ON' if a.iloc[-1] else 'off'}, right {'ON' if b.iloc[-1] else 'off'} (as of {b.index[-1]:%Y-%m}); same reading in {same:.0%} of months")
    g = h.load("ipe").pct_change(4, fill_method=None).iloc[-1]
    h.FILES["ipe"], old = RIGHT, h.FILES["ipe"]
    x = h.load("ipe")
    h.FILES["ipe"] = old
    gi = x.pct_change(4, fill_method=None)
    print(f"growth on the year: all equipment {g:+.1%}; information-processing {gi.iloc[-1]:+.1%} (half its 2-year high: {gi.iloc[-9:-1].max() / 2:.1%}); on the quarter {x.iloc[-1] / x.iloc[-2] - 1:+.1%}")


if __name__ == "__main__":
    main()
