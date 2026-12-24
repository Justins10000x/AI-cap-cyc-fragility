"""
a052_floor.py -- is the market's figure for event K too high because every price on Polymarket has a floor in it? (research, 24 Dec). Prices: data/markets/2026-12-24.csv, 06:26Z.

The floor: money in a "No" share earns nothing until the market closes, so "No" sells for less than its worth and "Yes" looks dearer. If that is all it is, a price p over T years means a chance of
1 - (1 - p) / (1 - a)^T, where a is what a surely-safe name costs for one year. So the correction is smaller at higher prices, and grows with time. It is not a flat five points.
K's CoreWeave half (HYPOTHESES.md): a missed payment past its grace period, a distressed exchange or a bankruptcy, at CoreWeave or a subsidiary. That is wider than the bankruptcy market A045 used,
and narrower than the default market, which adds covenant breaches, default ratings and vehicles it backs, from $10M.

    ~/auditenv2/bin/python -B audit/markets/a052_floor.py
"""
from pathlib import Path
import csv
import itertools
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "audit/markets"))
from a041_prediction_markets import either  # noqa: E402


def main():
    out = []; say = lambda s="": (out.append(s), print(s))
    rows = [r for r in csv.DictReader(open(ROOT / "data/markets/2026-12-24.csv")) if r["read_utc"] == max(x["read_utc"] for x in csv.DictReader(open(ROOT / "data/markets/2026-12-24.csv")))]
    mid = lambda r: (float(r["bid"]) + float(r["ask"])) / 2
    D = {r["question"].split("Will ")[1].split(" default")[0]: r for r in rows if "default" in r["event"]}; B = {int(r["question"][-5:-1]): r for r in rows if "CoreWeave announce" in r["question"]}
    say(f"read {rows[0]['read_utc']}")
    safe = ("Microsoft", "Meta", "Alphabet", "Databricks", "D. E. Shaw", "Jane Street", "SpaceX", "NVIDIA")
    say("1. Names that almost surely won't default, one year out: " + ", ".join(f"{n} {mid(D[n]):.3f}" for n in safe)); f = [mid(D[n]) for n in safe]
    say(f"   middle {np.median(f):.3f}, from {min(f):.3f} to {max(f):.3f}. (Microsoft, Meta, Alphabet, NVIDIA, Oracle and SpaceX count only failures of $500M or more; the rest, CoreWeave too, from $10M)")
    fix = lambda p, a, T: 1 - (1 - p) / (1 - a) ** T
    T = {2027: 1.02, 2028: 2.02, 2029: 3.02}; p = {y: mid(B[y]) for y in B}; d = mid(D["CoreWeave"])
    say(f"2. CoreWeave: bankruptcy by end-2027 {p[2027]:.3f}, 2028 {p[2028]:.3f}, 2029 {p[2029]:.3f}; any default by end-2027 {d:.3f}")
    for a in (.034, .042, .054):
        c = {y: fix(p[y], a, T[y]) for y in p}; e = fix(d, a, 1.02)
        say(f"   floor {a:.3f} a year: bankruptcy {c[2027]:.3f}, {c[2028]:.3f}, {c[2029]:.3f}{'  <- falls from 2028 to 2029, which is impossible, so this floor is too big' if c[2029] < c[2028] - .001 else ''}; default by end-2027 {e:.3f}, {e / c[2027]:.1f} times bankruptcy")
    say(f"   the largest floor that keeps 2029 at or above 2028: {1 - (1 - p[2029]) / (1 - p[2028]):.3f} a year. Taking off a flat 5 points would give {p[2028] - .05:.3f} for 2028 and {d - .05:.3f} for default by 2027")
    say("3. Event K by the end of 2028, Oracle at two agencies 0.08 to 0.20, linked 0.3 to 0.7")
    def K(cs, mores): return np.array([either(c * m, o, r) for c, m, o, r in itertools.product(cs, mores, (.08, .13, .20), (.3, .5, .7))])
    c28 = [fix(p[2028], a, 2.02) for a in (.034, .042)]
    for lab, cs, ms in (("A045's own mix, on today's prices, no more than 1.25 times bankruptcy", (p[2028], c28[0], c28[1]), (1.0, 1.25)), ("floor taken off, default no more than 1.25 times bankruptcy", c28, (1.0, 1.25)), ("floor taken off, default 1.25 to 1.75 times bankruptcy", c28, (1.25, 1.5, 1.75))):
        k = K(cs, ms); say(f"   {lab}: middle {np.median(k):.2f}, middle half {np.quantile(k, .25):.2f} to {np.quantile(k, .75):.2f}")
    say(f"   by contrast: names with little debt and thin trading also price high: Safe Superintelligence {mid(D['Safe Superintelligence']):.3f}, Mistral AI {mid(D['Mistral AI']):.3f}, Thinking Machines {mid(D['Thinking Machines']):.3f}. So part of CoreWeave's price may be noise that no floor removes")
    open(ROOT / "audit/markets/a052_output.txt", "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
