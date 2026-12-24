"""
a059_february.py -- a rehearsal of the 7 February update on made-up readings, before any real one is used.

1  Is the arithmetic right? The update is rebuilt here from its written rules and compared with src/lr_update.py on 2,000 random sets of block states.
2  Is it too sure of itself? The update multiplies the blocks as if they were independent, given the future. They aren't: one bad month moves several credit lights at once. Worlds are drawn in which the
   blocks have exactly the chances my sealed table gives them, but move together, and the update's answers are scored against the truth.
   How strongly they move together is my guess, so three strengths are shown. Two repairs are tried: count every block's evidence at a fixed share of its weight; or keep only the three strongest blocks (already in the rule).
Uses only the audit's own sealed table and its own prior. No real reading is used, and nothing here shows what the table says.

    ~/auditenv2/bin/python -B audit/rehearsal/a059_february.py
"""
from pathlib import Path
import csv
import os
import sys
import numpy as np
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[2]; os.chdir(ROOT); sys.path.insert(0, str(ROOT / "src"))
import lr_update as lu  # noqa: E402

TABLE = ROOT.parent / "AI-ccf-sealed" / "lr_tables_audit.csv"
CREDIT = ["B9", "B10", "B11", "B12", "B13", "B14", "B15", "B16"]
OUT_OF_USE = {"B8"}                                           # no reading, by ruling
SEEN = {"B5"}
ORDER = ["stress_more", "stress", "neither", "easing"]        # worst to best
out = []; say = lambda s="": (out.append(s), print(s))


def mine(rows, states, prior, variant="central", weight=1.0):
    w = np.array(prior, float)
    for b, s in states.items():
        if s == "no_reading":
            continue
        l = np.array(rows[b, variant, s]); w = w * np.maximum(l, l.max() / 4) ** weight
    return w / w.sum()


def main():
    rows = {(r["block"], r["variant"], r["state"]): (float(r["F1"]), float(r["F2"]), float(r["F3"])) for r in csv.DictReader(open(TABLE))}
    tab = lu.read_tables(str(TABLE)); prior = lu.PRIORS["audit"]; blocks = sorted({b for b, _, _ in rows}, key=lambda b: int(b[1:])); rng = np.random.default_rng(207)
    st = {b: [s for s in ORDER + ["on_2plus", "on_1", "on_0"] if (b, "central", s) in rows] for b in blocks}
    worst = 0.0
    for _ in range(2000):
        s = {b: rng.choice(st[b] + ["no_reading"]) for b in blocks}; r = lu.run(tab, s, prior, SEEN)
        for v in ("low", "central", "high"):
            worst = max(worst, np.abs(mine(rows, {k: x for k, x in s.items() if k not in SEEN}, prior, v) - np.array(r[v])).max())
    say(f"1. {len(blocks)} blocks, 2,000 random sets of states: largest difference between my rebuild and lr_update.py {worst:.1e}")

    say("2. Worlds drawn from my own table and prior, with the blocks moving together. 60,000 worlds a line. 'Sure' = the update gives some future 80% or more")
    use = [b for b in blocks if b not in OUT_OF_USE | SEEN]; N = 60000; top = [b for b in lu.top_blocks(tab) if b in use]
    L = {b: np.maximum(np.array([rows[b, "central", s] for s in st[b]]), 0) for b in use}
    for b in use:
        L[b] = np.maximum(L[b], L[b].max(axis=1, keepdims=True) / 4)
    cut = {b: norm.ppf(np.clip(np.cumsum(np.array([rows[b, "central", s] for s in st[b]]), axis=0), 0, 1 - 1e-12)) for b in use}
    P = np.log(np.array(prior))
    for lab, allr, crr in (("independent, as the update assumes", 0.0, 0.0), ("a little together (0.1; credit 0.3)", .1, .3), ("together (0.2; credit 0.5)", .2, .5)):
        F = rng.choice(3, N, p=prior); g, c = rng.standard_normal(N), rng.standard_normal(N); lw = {}
        for b in use:
            a2, c2 = allr, (crr - allr if b in CREDIT else 0.0)
            z = np.sqrt(a2) * g + np.sqrt(c2) * c + np.sqrt(1 - a2 - c2) * rng.standard_normal(N)
            lw[b] = np.log(L[b][(z[:, None] > cut[b][:-1, F].T).sum(axis=1)])
        full = sum(lw.values()); res = []
        for name, e in (("as registered", full), ("evidence at 70%", .7 * full), ("evidence at 50%", .5 * full), ("three strongest blocks", sum(lw[b] for b in top)), ("no update", 0 * full)):
            q = np.exp(P + e); q /= q.sum(axis=1, keepdims=True); m = q.max(axis=1); hit = q.argmax(axis=1) == F; sure = m >= .8
            res.append((name, -np.log(q[np.arange(N), F]).mean(), sure.mean(), m[sure].mean() if sure.any() else np.nan, hit[sure].mean() if sure.any() else np.nan))
        say(f"   {lab}")
        for name, ls, share, claim, true in res:
            say(f"      {name:24s} average penalty {ls:.3f}; sure in {share:4.0%} of worlds" + (f", says {claim:.0%}, right {true:.0%}" if share > .005 else ""))
    open(ROOT / "audit/rehearsal/a059_output.txt", "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
