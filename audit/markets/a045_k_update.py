"""
a045_k_update.py -- A041's check of event K, redone with Polymarket's own feed (data/markets/2026-12-23.csv, 09:48Z). A041 used a web copy that was out of date:
CoreWeave bankrupt by end-2028 at 0.22; the feed says 0.285 (bid 0.26, ask 0.31). A041 also gave one day's trading ($15K) where the total is $171,568.

    python3 -B audit/markets/a045_k_update.py
"""
from pathlib import Path
import csv
import itertools
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "audit/markets"))
from a041_prediction_markets import either  # noqa: E402


def main():
    feed = {r["question"]: r for r in csv.DictReader(open(ROOT / "data/markets/2026-12-23.csv"))}
    g = lambda y: next(r for q, r in feed.items() if "CoreWeave" in q and str(y) in q)
    for y in (2027, 2028, 2029):
        r = g(y); print(f"   by end-{y}: {float(r['yes']):.3f} (bid {r['bid']}, ask {r['ask']}), ${int(r['volume_usd']):,} traded")
    r = g(2028); mid, T = float(r["yes"]), 2.02
    tied_up = 1 - (1 - mid) * np.exp(.04 * T)              # money in a No share earns nothing for two years, so No is cheap and Yes looks dear
    shade = lambda p, b=1.112: 1 / (1 + np.exp(-b * np.log(p / (1 - p))))
    print(f"   2028 as it stands {mid:.3f}; if No is cheap only because money is tied up for two years at 4%, {tied_up:.3f}; shaded for long shots {shade(mid):.3f} and {shade(tied_up):.3f}")
    res = [(either(c * more, orc, rho)) for c, more, orc, rho in itertools.product((mid, shade(mid), tied_up, shade(tied_up)), (1.0, 1.25), (.08, .13, .20), (.3, .5, .7))]
    res = np.array(res)
    print(f"   event K: middle {np.median(res):.2f}, from {res.min():.2f} to {res.max():.2f} over {len(res)} combinations; middle half {np.quantile(res, .25):.2f} to {np.quantile(res, .75):.2f}")
    print(f"   research's 0.25 is above {np.mean(res < .25):.0%} of them, the audit's 0.30 above {np.mean(res < .30):.0%}")
    print(f"   CoreWeave alone: ours 0.20 and 0.22 for any default, against {shade(tied_up):.2f} to {mid:.2f} for bankruptcy only")


if __name__ == "__main__":
    main()
