"""
market_prices.py -- turns recorded prediction-market prices into a chance for each of our own questions (audit A041, A044).

Reads data/markets/<day>.csv (fetch_data.py --only markets), takes each day's last reading, and adds it to forecasts/market_prices.csv, which is
committed. Rows already there are never changed. forecasts.py scores each forecast against the last price at or before it was stated, or the first
one there is if none came earlier.

A question whose threshold falls between two of the market's lines is read between them on a normal curve; outside them, along the nearest two.
The markets ask "above" and we ask "at least", so a plan of exactly the round figure counts for us and not for them. They count "no figure by
31 March" as No, and we void. Both make the market's true view slightly higher than the figure here.

    python3 src/market_prices.py
"""
from __future__ import annotations
import csv
import glob
import os
import re
from statistics import NormalDist

OUT = os.path.join("forecasts", "market_prices.csv")
LINES = {"META-Q4-CAPEX27-GE180": ("meta-2027-capex-guidance-above", 180), "META-Q4-CAPEX27-GE200": ("meta-2027-capex-guidance-above", 200),
         "AMZN-Q4-CAPEX27-GE270": ("amazon-2027-capex-guidance-above", 270), "AMZN-Q4-CAPEX27-GE300": ("amazon-2027-capex-guidance-above", 300),
         "GOOGL-Q4-CAPEX27-GE300": ("alphabet-2027-capex-guidance-above", 300), "GOOGL-Q4-CAPEX27-GE350": ("alphabet-2027-capex-guidance-above", 350)}
SAME = {"ORCL-JUNK-EITHER-2027H1": ("oracle-downgraded-to-junk-by-moodys-or-sp-by", "June 30, 2027"),
        "CRWV-BANKRUPT-2027": ("coreweave-announces-bankruptcy-by", "December 31, 2027")}


def between(lines: dict, x: float) -> float:
    """chance of more than x from {threshold: chance of more than it}, straight on a normal scale"""
    if x in lines:
        return lines[x]
    N, k = NormalDist(), sorted(lines)
    if len(k) < 2:
        raise ValueError("needs two lines")
    lo = max([a for a in k[:-1] if a <= x], default=k[0])
    hi = k[k.index(lo) + 1]
    z = {a: N.inv_cdf(min(max(lines[a], .001), .999)) for a in (lo, hi)}
    return N.cdf(z[lo] + (z[hi] - z[lo]) * (x - lo) / (hi - lo))


def readings(rows: list) -> list:
    """[(read_utc, qid, probability, source)] from one day's file, last reading only"""
    if not rows:
        return []
    last = max(r["read_utc"] for r in rows)
    rows = [r for r in rows if r["read_utc"] == last and r["yes"]]
    out = []
    for q, (slug, x) in LINES.items():
        m = [(re.search(r"\$([\d.]+)B", r["question"]), r) for r in rows if r["event"] == slug]
        lines = {float(a.group(1)): float(r["yes"]) for a, r in m if a}
        if len(lines) >= 2:
            near = sorted(lines, key=lambda a: abs(a - x))[:2]
            out.append((last, q, round(between(lines, x), 3), f"Polymarket's feed, lines near {x}: " + "; ".join(f"{a:g} at {lines[a]:g}" for a in sorted(near))))
    for q, (slug, text) in SAME.items():
        for r in rows:
            if r["event"] == slug and text in r["question"]:
                out.append((last, q, float(r["yes"]), f"Polymarket's feed, same event: bid {r['bid']}, ask {r['ask']}; ${int(float(r['volume_usd']))} traded"))
    return out


def main() -> None:
    old = list(csv.DictReader(open(OUT, newline=""))) if os.path.exists(OUT) else []
    have = {(r["read_utc"], r["qid"]) for r in old}
    new = [r for f in sorted(glob.glob(os.path.join("data", "markets", "*.csv"))) for r in readings(list(csv.DictReader(open(f, newline="")))) if (r[0], r[1]) not in have]
    with open(OUT, "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if not old:
            w.writerow(["read_utc", "qid", "probability", "source"])
        w.writerows(new)
    for r in new:
        print(f"  {r[0]}  {r[1]:26s} {r[2]:.3f}  {r[3]}")
    print(f"{len(new)} new prices, {len(old)} already there")


if __name__ == "__main__":
    main()
