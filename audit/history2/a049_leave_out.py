"""
a049_leave_out.py -- two questions left open on H1 and H4, on the full revision record.
1 H4's worst p with one downturn left out: mine 0.090, research 0.104, Astra 0.092. Does the investment gate on the random lights explain it?
2 Astra AS012: when a downturn is left out, the light's warnings of it turn into false alarms. How much does that cost?   50,000 draws.

    python3 -B audit/history2/a049_leave_out.py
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
from a042_check_v2 import obs, orders_vintage, squeeze  # noqa: E402

h.DATA = str(ROOT / "data")
N = 50000


def skill(v, ep, ei, gone=None, lead=0):
    """history.py's score; `gone`: positions of left-out downturns whose warnings are not judged; `lead`: months a warning must come ahead"""
    s = h._starts_idx(v, h.GAP)
    if not len(s):
        return -np.inf
    d = ei[:, None] - s[None, :]; hits = ((d >= lead) & (d <= 24)).any(axis=1).sum()
    near = lambda e: ((e[:, None] - s[None, :] >= -12) & (e[:, None] - s[None, :] <= 24)).any(axis=0)
    a = near(ep); closed = s + 24 <= len(v) - 1; false = ~a & closed; judged = a | closed
    if gone is not None:
        skip = near(gone) & ~a; false &= ~skip; judged &= ~skip
    return -np.inf if not judged.any() else hits / len(ei) - false.sum() / judged.sum()


def main():
    S, ev, d = v2.build(); E = ev["capex"]
    o = orders_vintage(S.index).dropna(); f = squeeze(S.index, d["ipe"], True).dropna(); k = obs("alfred_vintages_cp.json")
    g = dict(zip(pd.PeriodIndex(d["ipe"].index, freq="M"), d["ipe"].values)); prof, gate = [], []
    for t in f.index:
        z = k[(k.a <= str(t.date())) & (k.b >= str(t.date()))]; x = dict(zip(z.q, z.v)); m = max(x)
        prof.append(int(x[m] < x[m - 12])); gate.append(int(g[m] > g[m - 12]))
    prof, gate = np.array(prof), np.array(gate); rng = np.random.default_rng(49)
    sets = {"H1": (o, o.values.astype(int), [st.random_light(o.values.astype(int), rng) for _ in range(N)]),
            "H4, gate on the random lights": (f, prof * gate, [st.random_light(prof, rng) * gate for _ in range(N)]),
            "H4, no gate": (f, prof * gate, [st.random_light(prof * gate, rng) for _ in range(N)])}
    for name, (x, v, li) in sets.items():
        def p(events, gone=None, lead=0):
            a, b = v2.positions(x, events); c = v2.positions(x, gone)[0] if gone else None
            s0 = skill(v, a, b, c, lead); return (np.sum(np.array([skill(u, a, b, c, lead) for u in li]) >= s0 - 1e-12) + 1) / (N + 1)
        print(f"{name}: all downturns p {p(E):.4f}; with a month's notice at least {p(E, lead=1):.4f}")
        for lab, cen, lead in (("as registered", False, 0), ("warnings of the left-out downturn not judged", True, 0), ("that, and a month's notice at least", True, 1)):
            w = {e: p([z for z in E if z != e], [e] if cen else None, lead) for e in E}; worst = max(w, key=w.get)
            print(f"   {lab}: worst {w[worst]:.4f}, without {worst:%Y-%m}")
    on = f.index[f.values == 1]; print("H4 on, since 2020:", ", ".join(f"{t:%Y-%m}" for t in on if t.year >= 2020))


if __name__ == "__main__":
    main()
