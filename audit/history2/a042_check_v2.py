"""
a042_check_v2.py -- src/history_v2.py checked, and the question of which p value "robust" should rest on.

1 the real-time lights rebuilt with separate code, month by month        2 the full revision record (arrived 23 Dec 09:48Z), the pre-registered check, rebuilt the same way
3 the three p values put to the same lights with random timing: which are honest, and which can see a light that works?
4 the floor: what a perfect light could get, by method       5 what "robust" would say under each

    python3 -B audit/history2/a042_check_v2.py
"""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import history as h  # noqa: E402
import history_spell_test as st  # noqa: E402
import history_v2 as v2  # noqa: E402
from psy_v3 import benjamini_hochberg  # noqa: E402

h.DATA = str(ROOT / "data")


def obs(name):
    o = pd.DataFrame(json.load(open(ROOT / f"data/{name}"))["observations"])
    o = o[o.value != "."]
    return pd.DataFrame(dict(q=pd.PeriodIndex(o.date, freq="M"), v=o.value.astype(float), a=o.realtime_start, b=o.realtime_end))


def orders_first(months):
    o = obs("alfred_neworder.json").sort_values("q")
    out = {}
    for t in months:
        k = o[o.a <= str(t.date())]
        d = dict(zip(k.q, k.v))
        if not d:
            out[t] = np.nan; continue
        m = max(d); need = [m - i for i in (0, 1, 2, 12, 13, 14)]
        out[t] = np.nan if any((m - i) not in d for i in range(15)) else float(sum(d[x] for x in need[:3]) < sum(d[x] for x in need[3:]))
    return pd.Series(out)


def orders_vintage(months):
    o = obs("alfred_vintages_neworder.json"); out = {}
    for t in months:
        s = str(t.date()); k = o[(o.a <= s) & (o.b >= s)]
        d = dict(zip(k.q, k.v))
        if not d:
            out[t] = np.nan; continue
        m = max(d)
        out[t] = np.nan if any((m - i) not in d for i in range(15)) else float(sum(d[m - i] for i in range(3)) < sum(d[m - i] for i in range(12, 15)))
    return pd.Series(out)


def squeeze(months, ipe, vintage):
    o = obs("alfred_vintages_cp.json" if vintage else "alfred_cp.json"); g = dict(zip(pd.PeriodIndex(ipe.index, freq="M"), ipe.values)); out = {}
    for t in months:
        s = str(t.date()); k = o[(o.a <= s) & (o.b >= s)] if vintage else o[o.a <= s]
        d = dict(zip(k.q, k.v)); m = max(d)
        ok = (m - 12) in d and m in g and (m - 12) in g
        out[t] = float(d[m] < d[m - 12] and g[m] > g[m - 12]) if ok else np.nan
    return pd.Series(out)


def sk(v, ep, ei):
    x = h._fast_skill(v, ep, ei)[0]
    return -np.inf if np.isnan(x) else x


def main():
    S, ev, d = v2.build()
    mine = {"orders_core_rt": orders_first(S.index), "squeeze_half_rt": squeeze(S.index, d["ipe"], False), "orders_core_vintage": orders_vintage(S.index), "squeeze_vintage": squeeze(S.index, d["ipe"], True)}
    print("1-2. Rebuilt with separate code")
    for k, m in mine.items():
        if k in S:
            t = S[k]; both = t.notna() & m.notna()
            print(f"   {k:20s} months {int(both.sum())}; different {int((t[both] != m[both]).sum())}; one has a reading and the other doesn't {int((t.notna() != m.notna()).sum())}")
        r = h.score(m, ev["capex"])
        print(f"   {'':20s} capex: warned {r['hits']} of {r['n_events']} ({r['leads']}); missed {r['missed_events'] or 'none'}, late {r['late_events'] or 'none'}; false {r['false_alarms']} of {r['episodes']} ({r['false_dates'] or 'none'}); from {m.dropna().index[0]:%Y-%m}")
    f, vq = obs("alfred_neworder.json"), obs("alfred_vintages_neworder.json")
    print(f"   orders: first prints {len(f)} from {f.q.min()}, vintages {len(vq)} values over {vq.a.nunique()} release days from {vq.a.min()}")

    print("3. Honest, and able to see? Lights with random timing, and lights that really do warn. Against capex downturns, 5% level and 0.5% level")
    rng = np.random.default_rng(42); rows = []
    for name in ("orders_core", "earnings_squeeze", "ebp_above_zero", "credit"):
        x = S[name].dropna(); v = (x.values.astype(float) == 1).astype(int); ep, ei = v2.positions(x, ev["capex"]); L = len(v)
        def ps(u, n=300):
            c = np.array([h._fast_skill(np.roll(u, k), ep, ei)[0] for k in range(L)])
            a = v2.calibrated(c)[0]
            z = np.array([sk(st.random_light(u, rng), ep, ei) for _ in range(n)])
            return a, (np.sum(z >= sk(u, ep, ei) - 1e-12) + 1) / (n + 1)
        H0 = np.array([ps(st.random_light(v, rng)) for _ in range(250)])
        def works(miss):
            """on 4 to 14 months before each downturn, for a spell of the light's own; each warning lost with chance `miss`; one false spell"""
            on, _ = st.spells(v); u = np.zeros(L, int)
            for e in ep:
                if e - 14 >= 0 and rng.random() > miss:
                    s = e - int(rng.integers(4, 15)); u[s:s + int(rng.choice(on))] = 1
            s = int(rng.integers(0, L - 12)); u[s:s + int(rng.choice(on))] = 1
            return u
        H1 = np.array([ps(works(.15)) for _ in range(80)])
        rows.append((name, *(np.mean(H0[:, j] <= a) for a in (.05, .02) for j in (0, 1)), *(np.mean(H1[:, j] <= a) for a in (.05, .01) for j in (0, 1))))
    t = pd.DataFrame(rows, columns=["light's rhythm", "false 5% slides", "false 5% spells", "false 2% slides", "false 2% spells", "sees 5% slides", "sees 5% spells", "sees 1% slides", "sees 1% spells"])
    print(t.round(3).to_string(index=False))

    print("4. The floor: smallest p by each method, a light with the same rhythm that warned before every downturn and was never wrong")
    for name in ("orders_core", "earnings_squeeze", "ebp_above_zero", "orders_core_rt"):
        x = S[name].dropna(); v = (x.values.astype(float) == 1).astype(int); ep, ei = v2.positions(x, ev["capex"])
        z = np.array([sk(st.random_light(v, rng), ep, ei) for _ in range(4000)])
        print(f"   {name:18s} random spells reaching a perfect score of 1: {np.mean(z >= 1 - 1e-12):.4f}")
    q = pd.read_csv(ROOT / "results/history_v2_scores.csv").query("group == 'family'")
    print(f"   to get q 0.10 alone among {len(q)} pairs, p must be {.10 / len(q):.4f} or less")
    print("5. Under each method")
    for c in ("p_calibrated", "p_spells"):
        b = benjamini_hochberg(dict(enumerate(q[c].values))); m = [b[i][1] for i in range(len(q))]
        print(f"   {c}: best q {min(m):.3f}; pairs at 0.10 or less: {sum(x <= .10 for x in m)}; lowest p's " + ", ".join(f"{a} {e} {p:.4f}" for a, e, p in q.sort_values(c)[["signal", "event", c]].head(3).values))


if __name__ == "__main__":
    main()
