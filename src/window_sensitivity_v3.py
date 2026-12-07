"""window_sensitivity_v3.py -- v3's NVDA episode dating under different family-wise windows.

RESULTS_v3.md cites results/window_sensitivity_nvda.csv, which no script produced (audit A008); it
was most likely computed on v3's Stooq prices, which are in no snapshot. This script rebuilds it on a snapshot with
v3's own setup and writes results/window_sensitivity_nvda_snapshot.csv, leaving the original as
the record:
  - NVDA weekly closes, 22 Jan 2009 to 18 Sep 2026
  - wild-bootstrap null (B = 499, seed 101)
  - family-wise critical values over a trailing window of 26, 52, 104 or 156 weeks
  - PSY minimum duration
A span runs from the first to the last flagged week.

    python src/window_sensitivity_v3.py       (~1-2 minutes)
"""
import os

import numpy as np
import pandas as pd

from fast_psy import bsadf_fast, _min_obs_from_r0
from psy_v3 import wild_null_bsadf, familywise_cv, date_episodes, min_duration

DATA = os.environ.get("DATA_DIR", "data")
START, END, B, SEED = "2009-01-22", "2026-09-18", 499, 101
WINDOWS = (26, 52, 104, 156)


def spans(px: pd.Series, eps) -> str:
    return "; ".join(f"{px.index[o].date()}→{px.index[last].date()}"
                     for o, last, term in eps)


if __name__ == "__main__":
    px = (pd.read_csv(os.path.join(DATA, "nvda_us_d.csv"), parse_dates=["Date"]).set_index("Date")
            .sort_index()["Close"].loc[START:END].resample("W-FRI").last().dropna())
    y = np.log(px.values)
    T = len(y)
    bs = bsadf_fast(y, _min_obs_from_r0(T))
    wnull = wild_null_bsadf(y, B, seed=SEED)
    rows = []
    for w in WINDOWS:
        eps, flag = date_episodes(bs, familywise_cv(wnull, w), min_duration(T))
        rows.append(dict(window_weeks=w, episodes=len(eps), spans=spans(px, eps), live_now=bool(flag[-1])))
        print(f"window {w:>3} weeks: {len(eps)} episodes  {rows[-1]['spans']}")
    pd.DataFrame(rows).to_csv("results/window_sensitivity_nvda_snapshot.csv", index=False)
    print(f"T = {T}; wrote results/window_sensitivity_nvda_snapshot.csv")
