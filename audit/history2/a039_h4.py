"""
a039_h4.py -- H4 (profits down while IT investment still grows) against IT investment downturns: q 0.05 on T1's random-spell test (X058), 0.16 on the audit's.
Which is right, and how much of H4's score is built in?

1 is T1's test honest in the tail? Random lights are put through it as if real.   2 H4's gate: it can only be on while investment grows, and a downturn is when growth ends.
Random profit histories are put through the same gate, so the built-in part is in the comparison too.   3 the profit half alone, with no gate.
4 the same with deeper downturns only, and with each downturn left out.

    python3 -B audit/history2/a039_h4.py
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import history as h  # noqa: E402
import history_spell_test as st  # noqa: E402

h.DATA = str(ROOT / "data")
h.FILES["ipe"] = st.RIGHT


def score(v, ep, ei):
    s = h._fast_skill(v, ep, ei)[0]
    return -np.inf if np.isnan(s) else s


def main() -> None:
    d = {k: h.load(k) for k in h.FILES}
    ev = [e for e in h.capex_events(d["ipe"]) if e >= pd.Timestamp(h.START)]
    S = h.signals(d); x = S["earnings_squeeze"].dropna(); per = x.index.to_period("M"); v = (x.values == 1).astype(int); L = len(v)
    pos = lambda t: (t.to_period("M") - per[0]).n
    ep = np.array([pos(t) for t in ev]); ei = np.array([pos(t) for t in ev if h.mshift(x.index.min(), 24) <= t <= x.index.max()])
    real = score(v, ep, ei)
    rng = np.random.default_rng(39)
    N = 4000

    print(f"1. T1's test on random lights ({L} months, {len(ei)} downturns): how often is one called significant?")
    bank = [st.random_light(v, rng) for _ in range(N)]
    null = np.sort([score(q, ep, ei) for q in bank])
    p_of = lambda s, z: (np.sum(z >= s - 1e-12) + 1) / (len(z) + 1)
    got = []
    for _ in range(300):
        r = st.random_light(v, rng); sr = score(r, ep, ei)
        z = np.array([score(st.random_light(r, rng), ep, ei) for _ in range(400)])
        got.append(p_of(sr, z))
    got = np.array(got)
    print("   " + "; ".join(f"level {a:.1%}: {np.mean(got <= a):.1%}" for a in (.10, .05, .02, .01, .005)))
    print(f"   H4's own p here: {p_of(real, null):.4f}")

    print("2. With the gate in the comparison: random profit histories, then 'and investment is above a year earlier'")
    up = h.to_monthly_q((d["ipe"] > d["ipe"].shift(4)).where(d["ipe"].shift(4).notna()).astype(float)).reindex(x.index).ffill(limit=2)
    pr = h.to_monthly_q((d["profits"] < d["profits"].shift(4)).where(d["profits"].shift(4).notna()).astype(float)).reindex(x.index).ffill(limit=2)
    g, q = (up.values == 1).astype(int), (pr.values == 1).astype(int)
    print(f"   check: profits half x gate reproduces H4 in {np.mean((g * q) == v):.1%} of months; investment above a year earlier {g.mean():.0%} of the time; profits down {q.mean():.0%}, H4 on {v.mean():.0%}")
    gated = np.array([score(st.random_light(q, rng) * g, ep, ei) for _ in range(N)])
    plain = np.array([score(st.random_light(q, rng), ep, ei) for _ in range(N)])
    print(f"   average score of a random light: with no gate {np.mean(plain[np.isfinite(plain)]):+.2f}, with the gate {np.mean(gated[np.isfinite(gated)]):+.2f}; H4 {real:+.2f}")
    print(f"   H4's p with the gate in the comparison: {p_of(real, gated):.4f}")
    slide = np.array([score(np.roll(q, k) * g, ep, ei) for k in range(L)])
    print(f"   the same by sliding the real profit history through every month: {np.mean(slide >= real - 1e-12):.4f}")

    print("3. The profit half alone, no gate")
    alone = score(q, ep, ei); r = h.score(pr.astype(float), ev)
    print(f"   warned {r['hits']} of {r['n_events']}, false {r['false_alarms']} of {r['episodes']}, score {alone:+.2f}, p {p_of(alone, plain):.4f} by random spells, {np.mean([score(np.roll(q, k), ep, ei) >= alone - 1e-12 for k in range(L)]):.4f} by slides")

    print("4. What it leans on (gate in the comparison)")
    y = h.to_monthly_q(d["ipe"].pct_change(4, fill_method=None))
    deep = {e: y[(y.index >= e) & (y.index <= h.mshift(e, 24))].min() for e in ev}
    sets = {"all": ev, "falls of 1% or more": [e for e in ev if deep[e] <= -.01], "falls of 3% or more": [e for e in ev if deep[e] <= -.03]}
    sets.update({f"without {e:%Y-%m}": [z for z in ev if z != e] for e in ev})
    rows = []
    for k, z in sets.items():
        a = np.array([pos(t) for t in z]); b = np.array([pos(t) for t in z if h.mshift(x.index.min(), 24) <= t <= x.index.max()])
        s0 = score(v, a, b); nz = np.array([score(st.random_light(q, rng) * g, a, b) for _ in range(1500)])
        sl = np.array([score(np.roll(q, j) * g, a, b) for j in range(L)])
        rows.append((k, len(b), round(s0, 2), round(p_of(s0, nz), 4), round(float(np.mean(sl >= s0 - 1e-12)), 4)))
    print(pd.DataFrame(rows, columns=["downturns", "n", "score", "p, random spells", "p, slides"]).to_string(index=False))
    print("5. The q this gives H4 among the 21 pairs, all other p as in X058")
    t = pd.read_csv(ROOT / "results/history_spell_test.csv")
    from psy_v3 import benjamini_hochberg
    for lab, p in (("random spells, no gate (X058)", None), ("random spells, gate", p_of(real, gated)), ("slides, gate", float(np.mean(slide >= real - 1e-12)))):
        z = t.p_spells.copy(); i = t[(t.signal == "earnings_squeeze") & (t.event == "capex")].index[0]
        if p is not None:
            z[i] = p
        bh = benjamini_hochberg(dict(enumerate(z.values)))
        print(f"   {lab}: H4 q {bh[i][1]:.3f}; pairs at 0.10: {sum(bh[j][1] <= .10 for j in range(len(z)))}")


if __name__ == "__main__":
    main()
