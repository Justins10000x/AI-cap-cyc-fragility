"""
a060_half_weight.py -- the agreed half-weight line in src/lr_update.py, and research's X065. Made-up readings only; my own sealed table, and invented ones. Nothing here shows what my table says.
1  "central, half weight" against my own rebuild: prior x (likelihood, capped at 4:1 first) to the power 0.5, blocks seen before sealing left out.
2  X065's simulator (src/rehearsal.py) run on MY table and prior: does it give A059's figures? I can't open research's table, so this checks the code, not its numbers.
3  Is the result about these two tables only? 300 invented tables of the same shape and the same directions (stress never favours F1), from weak to strong evidence.
   My first draft drew directions at random. There half weight never won, because linked blocks that point different ways cancel out. So the repair is for tables like ours, where they all point the same way.
4  The measured credit link, 0.46: redone with my own code, for other lengths, and with a range (blocks of 40 days redrawn).

    ~/auditenv2/bin/python -B audit/rehearsal/a060_half_weight.py
"""
from pathlib import Path
import csv
import os
import sys
import numpy as np
import pandas as pd
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[2]; os.chdir(ROOT); sys.path[:0] = [str(ROOT / "src"), str(ROOT / "audit/rehearsal")]
import lr_update as lu  # noqa: E402
import rehearsal as rh  # noqa: E402
from a059_february import TABLE, mine  # noqa: E402

out = []; say = lambda s="": (out.append(s), print(s))


def part1():
    rows = {(r["block"], r["variant"], r["state"]): (float(r["F1"]), float(r["F2"]), float(r["F3"])) for r in csv.DictReader(open(TABLE))}
    tab, rng = lu.read_tables(str(TABLE)), np.random.default_rng(60); blocks = sorted({b for b, _, _ in rows}); worst = moved = 0.0; capped = 0
    for _ in range(2000):
        s = {b: rng.choice([x for (k, v, x) in rows if k == b and v == "central"] + ["no_reading"]) for b in blocks}; seen = {"B5"} if rng.random() < .5 else set(); pol = {"B3"} if rng.random() < .3 else set()
        for p in lu.PRIORS.values():
            r = lu.run(tab, s, p, seen, pol); use = {k: x for k, x in s.items() if k not in seen}
            worst = max(worst, np.abs(mine(rows, use, p, weight=.5) - np.array(r["central, half weight"])).max()); moved = max(moved, np.abs(mine(rows, use, p) - np.array(r["central"])).max())
    r = lu.run(tab, {b: "no_reading" for b in blocks}, lu.PRIORS["audit"]); same = np.allclose(r["central, half weight"], lu.PRIORS["audit"])
    t = {("B1", v): {"stress": (.01, .5, .9), "neither": (.99, .5, .1)} for v in lu.VARIANTS}; q = lu.run(t, {"B1": "stress"}, (1 / 3, 1 / 3, 1 / 3))["central, half weight"]
    say(f"1. 2,000 random sets of states, three priors: largest difference, half-weight line {worst:.0e}, headline {moved:.0e}. No readings gives back the prior: {same}")
    say(f"   the 4:1 cap comes before the square root: a 90:1 light moves the odds {q[2] / q[0]:.2f} to 1 (2 if capped first, 9.5 if not)")


def grid(tables, prior, n, seed):
    d = {}
    for name, a, c in rh.CASES:
        F, L = rh.worlds(tables, prior, a, c, n, np.random.default_rng(seed)); e = sum(L.values())
        d[name] = {w: rh.score(F, x * e, prior) for w, x in (("headline", 1.0), ("half", .5), ("none", 0.0))}
    return d


def part2():
    tab = {k: v for k, v in lu.read_tables(str(TABLE)).items() if k[0] != "B5"}; g = grid(tab, lu.PRIORS["audit"], 60000, 61)
    say("2. Research's simulator on my table and prior (A059's figures in brackets)")
    for (name, r), a in zip(g.items(), ((.702, .735, .856, .87, .87), (.813, .772, .860, .89, .79), (.892, .798, .857, .90, .75))):
        say(f"   {name:36s} penalty: headline {r['headline']['penalty']:.3f} ({a[0]}), half {r['half']['penalty']:.3f} ({a[1]}), none {r['none']['penalty']:.3f} ({a[2]}); headline says {r['headline']['says']:.0%} ({a[3]:.0%}), right {r['headline']['right']:.0%} ({a[4]:.0%})")


def part3():
    rng = np.random.default_rng(63); win = {n: [] for n, _, _ in rh.CASES}; names = [f"B{i}" for i in range(1, 18) if i not in (5, 8)]
    for k in range(300):
        size = rng.uniform(.3, 1.1); t = {}
        for b in names:
            # stress favours F2 and F3 over F1 (credit blocks: F3 most), easing the reverse, as the map's directions require
            base = rng.dirichlet((2, 5, 3)); up = np.abs(rng.normal(0, size, 3)) * ((0, .5, 1) if b in rh.CREDIT else (0, 1, 1)); m = base[:, None] * np.exp(np.outer((1, 0, -1), up)); m /= m.sum(axis=0)
            t[(b, "central")] = {s: tuple(m[i]) for i, s in enumerate(("stress", "neither", "easing"))}
        for n, r in grid(t, lu.PRIORS["audit"], 4000, k).items():
            win[n].append((r["half"]["penalty"] < r["headline"]["penalty"], r["headline"]["says"] - r["headline"]["right"], r["half"]["says"] - r["half"]["right"]))
    say("3. 300 invented tables")
    for n, w in win.items():
        w = np.array(w, float); say(f"   {n:36s} half weight has the lower penalty in {w[:, 0].mean():4.0%}; when 80% sure, the headline claims {np.nanmedian(w[:, 1]):+.0%} too much and half weight {np.nanmedian(w[:, 2]):+.0%} (middle table)")


def part4():
    px = lambda t: pd.read_csv(f"data/{t}_us_d.csv", index_col=0, parse_dates=True).Close
    hy = pd.to_numeric(pd.read_csv("data/hy_spread.csv", index_col=0, parse_dates=True).iloc[:, 0], errors="coerce"); L = pd.concat([np.log(px(t)) for t in rh.LENDERS], axis=1).dropna().mean(axis=1)
    d = pd.DataFrame({"junk": np.log(hy), "lenders": -L, "crwv": -np.log(px("crwv")), "orcl": -np.log(px("orcl"))}).loc["2023-01-01":].dropna(subset=["orcl"]); d["junk"] = d.junk.ffill(limit=3)
    def link(x):
        z = norm.ppf((x.rank(axis=0) - .5) / len(x)); c = np.corrcoef(z.T); return c[np.triu_indices(len(c), 1)].mean()
    say("4. The credit link: average pair, up means worse")
    for k in (5, 10, 20, 40, 60):
        x = d.diff(k).dropna(); sp = d.iloc[::-1].iloc[::k].iloc[::-1].diff().dropna(); say(f"   {k:2d}-day changes: {link(x):.2f} over {len(x) // k} separate periods" + ("   <- X065's" if k == 40 else ""))
    x = d.diff(40).dropna(); rng = np.random.default_rng(64); n = len(x); b = [link(pd.concat([x.iloc[i:i + 40] for i in rng.integers(0, n - 40, n // 40)])) for _ in range(2000)]
    m = d.drop(columns="crwv").diff(40).dropna(); say(f"   range from redrawing 40-day blocks: {np.quantile(b, .05):.2f} to {np.quantile(b, .95):.2f} (nine in ten). Without CoreWeave, back to {m.index[0]:%b %Y}: {link(m):.2f}")


if __name__ == "__main__":
    part1(); part2(); part3(); part4()
    open(ROOT / "audit/rehearsal/a060_output.txt", "w").write("\n".join(out) + "\n")
