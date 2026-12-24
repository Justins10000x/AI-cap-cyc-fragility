"""How likely is computer investment to fall, or grow under 15%, on the year in one of the next four quarters? A check on the counters to the
audit's IPE-FALLS-YOY-BY-2027Q3 and IPE-LT15-BY-2027Q3 (forecasts/notes_2026-12-24.md). Next four quarters of growth are drawn at random, each on
its own, from a stretch of history. Real downturns come in runs, so this understates the chance of a fall.

    python3 src/investment_draws.py      (needs data/hist_invest_ipe.csv; prints only)"""
import os

import numpy as np
import pandas as pd

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def draws(level, pool, n=200_000, seed=1):
    """(chance of a fall on the year, chance of growth under 15% as published to one decimal, middle growth in the fourth quarter)"""
    level = np.asarray(level, float)
    x = level[-1] * np.exp(np.cumsum(np.random.default_rng(seed).choice(np.asarray(pool, float), (n, 4)), axis=1))
    y = x / level[-4:] - 1
    return float((y < 0).any(1).mean()), float((np.round(y * 100, 1) < 15).any(1).mean()), float(np.median(y[:, 3]))


def pools(s):
    g = np.log(s).diff().dropna()
    late, last20 = g[g.index >= "2012"], g.tail(20)
    return {"every quarter since 2012": late, "the last 20": last20, "the last 12": g.tail(12),
            "halfway between since 2012 and the last 8": last20 - last20.mean() + (late.mean() + g.tail(8).mean()) / 2}


if __name__ == "__main__":
    s = pd.read_csv(os.path.join(DATA, "hist_invest_ipe.csv"), index_col=0, parse_dates=True).iloc[:, 0].astype(float)
    print(f"{s.index[-1]:%Y-%m}: ${s.iloc[-1]:.0f}B a year, {s.iloc[-1] / s.iloc[-5] - 1:+.1%} on the year")
    for name, p in pools(s).items():
        a, b, m = draws(s, p)
        print(f"  {name:<44} average {p.mean():.1%} a quarter | falls {a:.3f} | under 15% {b:.3f} | middle growth in the 4th quarter {m:.1%}")
