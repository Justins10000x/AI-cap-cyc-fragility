"""
a043_full_record.py -- H1 and H4 on the full revision record: what a reader could see at each month's end. Rule in a043_ruling.md, written before any p value here.

    python3 -B audit/history2/a043_full_record.py
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "audit/history2")]
import history as h  # noqa: E402
import history_spell_test as st  # noqa: E402
import history_v2 as v2  # noqa: E402
from a042_check_v2 import obs, orders_vintage, sk, squeeze  # noqa: E402
from psy_v3 import benjamini_hochberg  # noqa: E402

h.DATA = str(ROOT / "data")
N = 20000


def main():
    S, ev, d = v2.build()
    o = orders_vintage(S.index).dropna(); full = squeeze(S.index, d["ipe"], True).dropna()
    g = dict(zip(pd.PeriodIndex(d["ipe"].index, freq="M"), d["ipe"].values)); k = obs("alfred_vintages_cp.json")
    prof, gate = [], []
    for t in full.index:
        s = str(t.date()); z = k[(k.a <= s) & (k.b >= s)]; x = dict(zip(z.q, z.v)); m = max(x)
        prof.append(int(x[m] < x[m - 12])); gate.append(int(g[m] > g[m - 12]))
    prof, gate = np.array(prof), np.array(gate)
    assert (prof * gate == full.values).all()
    rng = np.random.default_rng(43)
    vo = o.values.astype(int)
    lo, lp = [st.random_light(vo, rng) for _ in range(N)], [st.random_light(prof, rng) * gate for _ in range(N)]
    def p(x, v, lights, events):
        ep, ei = v2.positions(x, events); s0 = sk(v, ep, ei)
        return s0, (np.sum(np.array([sk(u, ep, ei) for u in lights]) >= s0 - 1e-12) + 1) / (len(lights) + 1)
    new = {}
    for name, x, v, li in (("H1 orders", o, vo, lo), ("H4 profits", full, full.values.astype(int), lp)):
        for e in ev:
            new[name, e] = p(x, v, li, ev[e]); r = h.score(x, ev[e])
            print(f"   {name:10s} {e:8s} warned {r['hits']} of {r['n_events']} ({r['leads']}), false {r['false_alarms']} of {r['episodes']}, on {v.mean():.0%}; score {new[name, e][0]:+.2f}, p {new[name, e][1]:.5f}")
    f = pd.read_csv(ROOT / "results/history_v2_scores.csv").query("group == 'family' and signal != 'orders_core_rt'")
    ps = {(a, b): c for a, b, c in f[["signal", "event", "p_spells"]].values}; ps.update({a: b[1] for a, b in new.items()})
    keys = list(ps); b = benjamini_hochberg(dict(enumerate(ps.values()))); q = {a: b[i][1] for i, a in enumerate(keys)}
    print(f"   family of {len(keys)}: " + "; ".join(f"{a[0]} {a[1]} q {q[a]:.3f}" for a in sorted(q, key=q.get)[:5]))
    for name, x, v, li in (("H1 orders", o, vo, lo), ("H4 profits", full, full.values.astype(int), lp)):
        worst = 0
        for e in ev["capex"]:
            a, c = p(x, v, li[:5000], [z for z in ev["capex"] if z != e]); worst = max(worst, c); print(f"      {name} without {e:%Y-%m}: score {a:+.2f}, p {c:.4f}")
        ok = q[name, "capex"] <= .10 and worst <= .05
        print(f"   {name}: q {q[name, 'capex']:.3f}, worst p with one left out {worst:.4f} -> {'PASSES' if ok else 'does not pass'}")
    print("What each light says now, on the record: " + f"H1 {'ON' if vo[-1] else 'off'}, H4 {'ON' if full.values[-1] else 'off'} at {o.index[-1]:%Y-%m}; H1's last spell on: {o.index[np.flatnonzero(vo)[-1]]:%Y-%m}")
    a, b_ = S.orders_core_rt.dropna(), o.reindex(S.orders_core_rt.dropna().index)
    t = S.orders_core.astype(float).reindex(b_.index)
    print(f"On or off, share of months that differ: first prints against the record {np.mean(a != b_):.0%}; today's figures against the record {np.mean(t[t.notna()] != b_[t.notna()]):.0%}")


if __name__ == "__main__":
    main()
