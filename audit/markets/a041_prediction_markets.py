"""
a041_prediction_markets.py -- our odds against prediction markets, the first outside check on them. Our January forecasts were stated at 08:12Z and 08:15Z on 23 December 2026;
the audit first looked at these markets at 09:37Z, and nothing in the repo mentions them before.

Inputs: prediction_markets.csv, read through web pages on 23 Dec 2026. The markets are thin (hundreds to a few thousand dollars a line).

    python3 -B audit/markets/a041_prediction_markets.py
"""
import csv
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.stats import multivariate_normal, norm

ROOT = Path(__file__).resolve().parents[2]


def ladder(rows, event, venue):
    return sorted((float(r["threshold"]), float(r["yes"])) for r in rows if event in r["event"] and r["venue"] == venue)


def at(lad, x):
    """straight line between neighbouring rungs in normal units; the end pair carried on beyond the ladder"""
    k, p = np.array([a for a, _ in lad]), norm.ppf([b for _, b in lad])
    i = int(np.clip(np.searchsorted(k, x) - 1, 0, len(k) - 2))
    return float(norm.cdf(p[i] + (p[i + 1] - p[i]) * (x - k[i]) / (k[i + 1] - k[i])))


def either(a, b, rho):
    return a + b - float(multivariate_normal.cdf([norm.ppf(a), norm.ppf(b)], mean=[0, 0], cov=[[1, rho], [rho, 1]]))


def main():
    rows = list(csv.DictReader(open(ROOT / "audit/markets/prediction_markets.csv")))
    ours = {}
    for who, p in (("research", "forecasts/register.csv"), ("audit", "audit/register.csv")):
        for r in csv.DictReader(open(ROOT / p, encoding="utf-8")):
            ours[who, r["qid"]] = float(r["probability"])
    print("1. First 2027 spending plans ($B): chance of at least this much")
    gaps = []
    for co, tag, xs in (("Meta", "META", (180, 200)), ("Amazon", "AMZN", (270, 300)), ("Alphabet", "GOOGL", (300, 350))):
        lads = [ladder(rows, f"{co} first", v) for v in ("Polymarket", "Kalshi")]
        lads = [z for z in lads if z]
        med = [brentq(lambda x: at(z, x) - .5, 100, 600) for z in lads]
        for x in xs:
            m = [at(z, x) for z in lads]; q = f"{tag}-Q4-CAPEX27-GE{x}"
            a, b = ours["research", q], ours["audit", q]; gaps.append((a - np.mean(m), b - np.mean(m)))
            print(f"   {co:8s} {x}: market {' / '.join(f'{v:.2f}' for v in m):11s}  research {a:.2f}  audit {b:.2f}")
        print(f"   {'':8s} market's even-odds figure: {' / '.join(f'{v:.0f}' for v in med)}")
    g = np.array(gaps); print(f"   average gap to the market: research {g[:, 0].mean():+.2f}, audit {g[:, 1].mean():+.2f}")
    print("2. Event K by the end of 2028: a default at CoreWeave, or Oracle at junk with two agencies")
    print("   our parts: research 0.20 and 0.10, total 0.25; audit 0.22 and 0.15, total 0.30")
    shade = lambda p, b=1.112: float(norm.cdf(0) if p == .5 else 1 / (1 + np.exp(-b * np.log(p / (1 - p)))))
    res = []
    for bk in (.22, .27):
        for cut in (False, True):
            for more in (1.0, 1.25):
                for orc in (.08, .13, .20):
                    for rho in (.3, .5, .7):
                        c = (shade(bk) if cut else bk) * more
                        res.append(either(c, orc, rho))
    mid = either(shade(.22) * 1.25, .13, .5)
    print(f"   CoreWeave bankruptcy: 0.22 to 0.27. Long shots tend to be overpriced; shading by the slope one large study fits (1.112) gives {shade(.22):.2f} to {shade(.27):.2f}. Default is wider than bankruptcy: up to a quarter more")
    print(f"   Oracle at two agencies: 0.08 to 0.20 (A027). The market gives 0.12 to 0.18 for ONE agency by mid-2027")
    print(f"   together: middle {mid:.2f}, from {min(res):.2f} to {max(res):.2f} over {len(res)} combinations; research's 0.25 is above {np.mean(np.array(res) < .25):.0%} of them, the audit's 0.30 above {np.mean(np.array(res) < .30):.0%}")
    print("3. By date, CoreWeave bankruptcy: 0.10 by end-2027, 0.22 by end-2028, 0.28 by end-2029, so the market puts more of the risk in 2028 than in 2027")


if __name__ == "__main__":
    main()
