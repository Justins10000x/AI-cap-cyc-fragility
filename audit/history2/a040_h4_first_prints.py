"""
a040_h4_first_prints.py -- H4 with profits as first published. Rules in a040_plan.md, written first.

    python3 -B audit/history2/a040_h4_first_prints.py
"""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "audit/history2")]
import history as h  # noqa: E402
import history_spell_test as st  # noqa: E402
from a039_h4 import score  # noqa: E402

h.DATA = str(ROOT / "data")
h.FILES["ipe"] = st.RIGHT
N = 4000


def main() -> None:
    o = json.load(open(ROOT / "data/alfred_cp.json"))
    o = pd.DataFrame(o.get("observations", o) if isinstance(o, dict) else o)
    o = o[o.value != "."]
    q = pd.PeriodIndex(o.date, freq="Q")
    f = pd.DataFrame(dict(first=o.value.astype(float).values, out=pd.to_datetime(o.realtime_start).values), index=q).sort_index()
    assert f.index.is_unique and (np.diff(f.index.asi8) == 1).all()
    f["g"] = f["first"] / f["first"].shift(4) - 1
    lag = [(a - p.end_time).days for p, a in zip(f.index, f.out)]
    print(f"0. {len(f)} quarters, {f.index[0]} to {f.index[-1]}; released {int(np.median(lag))} days after the quarter's end (range {min(lag)} to {max(lag)})")
    now = h.load("profits"); now.index = pd.PeriodIndex(now.index, freq="Q"); gn = now / now.shift(4) - 1
    z = pd.DataFrame(dict(a=f.g, b=gn)).dropna().loc["1985Q1":]
    print(f"   first print and today's figure disagree on whether profits are down in {np.mean((z.a < 0) != (z.b < 0)):.0%} of {len(z)} quarters since 1985: down only at first {((z.a < 0) & (z.b >= 0)).sum()}, down only in today's {((z.a >= 0) & (z.b < 0)).sum()}, both {((z.a < 0) & (z.b < 0)).sum()}")
    d = {k: h.load(k) for k in h.FILES}
    ipe = d["ipe"].copy(); ipe.index = pd.PeriodIndex(ipe.index, freq="Q"); up = (ipe > ipe.shift(4)).where(ipe.shift(4).notna())
    ev = [e for e in h.capex_events(d["ipe"]) if e >= pd.Timestamp(h.START)]
    idx = pd.date_range(h.START, "2026-11-30", freq="ME")
    down, gate = np.zeros(len(idx)), np.zeros(len(idx))
    for i, t in enumerate(idx):
        k = f[(f.out <= t) & f.g.notna()].index[-1]
        down[i], gate[i] = f.g[k] < 0, bool(up.get(k, False))
    down, gate = down.astype(int), gate.astype(int); v = down * gate; L = len(v)
    per = idx.to_period("M"); pos = lambda e: (e.to_period("M") - per[0]).n
    s = pd.Series(v.astype(float), index=idx); r = h.score(s, ev)
    print(f"1. First prints: warned {r['hits']} of {r['n_events']} (leads {r['leads']}); missed {r['missed_events'] or 'none'}; false {r['false_alarms']} of {r['episodes']} ({r['false_dates']}); open {r['open_episodes'] or 'none'}; on {v.mean():.0%}")
    old = h.score(h.signals(d)["earnings_squeeze"], ev)
    print(f"   Today's figures: warned {old['hits']} of {old['n_events']} (leads {old['leads']}); false {old['false_alarms']} of {old['episodes']} ({old['false_dates']}); open {old['open_episodes'] or 'none'}")
    rng = np.random.default_rng(40); lights = [st.random_light(down, rng) * gate for _ in range(N)]
    def p(events):
        a = np.array([pos(t) for t in events]); b = np.array([pos(t) for t in events if h.mshift(idx[0], 24) <= t <= idx[-1]])
        s0 = score(v, a, b); n = np.array([score(x, a, b) for x in lights])
        return s0, (np.sum(n >= s0 - 1e-12) + 1) / (N + 1), n
    s0, pv, null = p(ev)
    print(f"2. Score {s0:+.2f}, p {pv:.4f}")
    worst = 0
    for e in ev:
        a, b, _ = p([x for x in ev if x != e]); worst = max(worst, b)
        print(f"   without {e:%Y-%m}: score {a:+.2f}, p {b:.4f}")
    print(f"3. Rule: p <= 0.05 {pv <= .05}; every leave-one-out <= 0.10 {worst <= .10} (worst {worst:.4f}) -> H4 {'STANDS' if pv <= .05 and worst <= .10 else 'stays a description'}")
    if r["open_episodes"]:
        k = len(r["open_episodes"].split(";")); alt = r["hits"] / r["n_events"] - (r["false_alarms"] + k) / (r["episodes"] + k)
        print(f"4. If the open trip(s), {r['open_episodes']}, prove false: score {alt:+.2f}, p about {np.mean(null >= alt - 1e-12):.4f}")
    x = d["ipe"]; print(f"   For June 2025's trip to come right, investment must fall below a year earlier by mid-2027: from {x.iloc[-1]:.0f} now to under {x.iloc[-2]:.0f} by the second quarter, {x.iloc[-2] / x.iloc[-1] - 1:+.0%}")
    print("5. Latest first prints of profits, growth on the year: " + ", ".join(f"{i} {g:+.1%}" for i, g in f.g.tail(8).items()))


if __name__ == "__main__":
    main()
