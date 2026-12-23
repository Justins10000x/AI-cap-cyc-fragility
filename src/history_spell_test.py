"""
history_spell_test.py -- is history.py's significance test honest? A second opinion on audit A038 (experiments/log.csv X058).

history.py slides each light's real on/off history by 24 months or more and never by less. Near slides are the ones most likely to score as
well as the real light, so its small p values are too small. The audit fixed that by calibrating the slides. This does it another way: it
builds N lights with random timing from the real light's own spells (how long it stayed on and off, drawn with replacement, from a random
start) and counts how many score at least as well. Written and run after the audit's result was read, so it is a check, not a blind test.

    python3 src/history_spell_test.py     -> results/history_spell_test.csv   (about half a minute)
"""
from __future__ import annotations
import numpy as np
import pandas as pd

import history as h
from psy_v3 import benjamini_hochberg

RIGHT, N, CODES = "hist_invest_ipe.csv", 4000, {"orders_core": "H1", "credit": "H2", "capex_decel": "H3", "earnings_squeeze": "H4"}


def spells(v: np.ndarray) -> tuple:
    """(lengths of the on spells, lengths of the off spells)"""
    edge = np.flatnonzero(np.diff(np.r_[-1, v, -1]))
    runs, state = np.diff(edge), v[edge[:-1]]
    return runs[state == 1], runs[state == 0]


def random_light(v: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    on, off = spells(v)
    if not len(on) or not len(off):
        return v.copy()
    out, state = [], int(rng.random() < v.mean())
    while len(out) < len(v) + 60:
        out += [state] * int(rng.choice(on if state else off))
        state = 1 - state
    k = rng.integers(0, 60)
    return np.array(out[k:k + len(v)])


def table(n: int = N, seed: int = 7) -> pd.DataFrame:
    old = h.FILES["ipe"]
    h.FILES["ipe"] = RIGHT
    try:
        d = {k: h.load(k) for k in h.FILES}
        cut = lambda x: [e for e in x if e >= pd.Timestamp(h.START)]
        ev = {"capex": cut(h.capex_events(d["ipe"])), "supplier": cut(h.supplier_events(d["semis"])), "equity": cut(h.equity_events(d["nasdaq"]))}
        S = h.signals(d)
    finally:
        h.FILES["ipe"] = old
    rng, rows = np.random.default_rng(seed), []
    for s in S.columns:
        x = S[s].dropna()
        per, v = x.index.to_period("M"), (x.values.astype(float) == 1).astype(int)
        lights = [random_light(v, rng) for _ in range(n)]
        for e, dates in ev.items():
            pos = lambda t: (t.to_period("M") - per[0]).n
            ep = np.array([pos(t) for t in dates])
            ei = np.array([pos(t) for t in dates if h.mshift(x.index.min(), h.LEAD_WINDOW) <= t <= x.index.max()])
            real = h._fast_skill(v, ep, ei)[0]
            sk = np.array([h._fast_skill(q, ep, ei)[0] for q in lights])
            sk = np.where(np.isnan(sk), -np.inf, sk)
            rows.append(dict(signal=s, light=CODES.get(s, ""), event=e, skill=real, p_published=h.null_test(S[s], dates)["p_skill"], p_spells=(np.sum(sk >= real - 1e-12) + 1) / (n + 1)))
    t = pd.DataFrame(rows)
    for a in ("published", "spells"):
        b = benjamini_hochberg(dict(enumerate(t[f"p_{a}"].values)))
        t[f"q_{a}"] = [b[i][1] for i in range(len(t))]
    return t


def main() -> None:
    t = table()
    t.to_csv("results/history_spell_test.csv", index=False, float_format="%.4f")
    print(t.round(3).to_string(index=False))
    print(f"pairs with q at or below 0.10: published {(t.q_published <= .1).sum()}, random spells {(t.q_spells <= .1).sum()} of {len(t)}")
    print("best q by light, random spells: " + ", ".join(f"{c} {t[t.light == c].q_spells.min():.3f}" for c in CODES.values()))


if __name__ == "__main__":
    main()
