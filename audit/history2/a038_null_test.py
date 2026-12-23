"""
a038_null_test.py -- is the circular-shift test in src/history.py honest? See a038_plan.md, written first.

    python3 -B audit/history2/a038_null_test.py
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import history as h  # noqa: E402
from psy_v3 import benjamini_hochberg  # noqa: E402

h.DATA = str(ROOT / "data")
START = {"orders_core": "1998-05", "orders_tech": "2012-09", "supplier_decel": "2017-04", "capex_decel": "2017-10", "earnings_squeeze": "2015-10"}


def curve(sig: pd.Series, events: list) -> np.ndarray:
    """skill at every slide 0..L-1; slide 0 is the real signal"""
    s = sig.dropna(); per = s.index.to_period("M")
    pos = lambda e: (e.to_period("M") - per[0]).n
    ep = np.array([pos(e) for e in events])
    ei = np.array([pos(e) for e in events if h.mshift(s.index.min(), h.LEAD_WINDOW) <= e <= s.index.max()])
    v = (s.values.astype(float) == 1).astype(int)
    return np.array([h._fast_skill(np.roll(v, k), ep, ei)[0] for k in range(len(v))])


def published(c: np.ndarray, at: int) -> float:
    """the published p if slide `at` were the real signal (all slides 24 or more away, no random draw)"""
    L = len(c); far = np.roll(c, -at)[24:L - 24]
    return (np.nansum(far >= c[at]) + 1) / (len(far) + 1)


def exact(c: np.ndarray) -> float:
    return float(np.nanmean(np.where(np.isnan(c), -np.inf, c) >= c[0] - 1e-12))


def calibrated(c: np.ndarray) -> float:
    """how often random timing gets a published p at least as small as the real one. Added after the exact version was seen to be too strict (ties in long plateaus)"""
    p = np.array([published(c, k) for k in range(len(c))])
    return float(np.mean(p <= p[0] + 1e-12))


def table(ipe: str) -> pd.DataFrame:
    h.FILES["ipe"] = ipe
    d = {k: h.load(k) for k in h.FILES}
    cut = lambda x: [e for e in x if e >= pd.Timestamp(h.START)]
    ev = {"capex": cut(h.capex_events(d["ipe"])), "supplier": cut(h.supplier_events(d["semis"])), "equity": cut(h.equity_events(d["nasdaq"]))}
    S, rows = h.signals(d), []
    for s in S.columns:
        for e, x in ev.items():
            c = curve(S[s], x)
            size = [published(c, k) for k in range(len(c)) if not np.isnan(c[k])]
            rows.append(dict(signal=s, event=e, months=len(c), skill=c[0], p_published=h.null_test(S[s], x)["p_skill"], p_exact=exact(c), p_calibrated=calibrated(c), false_positive_rate=np.mean(np.array(size) <= .05)))
    t = pd.DataFrame(rows)
    for a in ("published", "exact", "calibrated"):
        b = benjamini_hochberg(dict(enumerate(t[f"p_{a}"].values))); t[f"q_{a}"] = [b[i][1] for i in range(len(t))]
    return t


def tails(ipe: str) -> None:
    """how often each test calls a randomly timed light significant, at several levels; and the smallest p any slide of each light could get"""
    h.FILES["ipe"] = ipe
    d = {k: h.load(k) for k in h.FILES}; cut = lambda x: [e for e in x if e >= pd.Timestamp(h.START)]
    ev = {"capex": cut(h.capex_events(d["ipe"])), "supplier": cut(h.supplier_events(d["semis"])), "equity": cut(h.equity_events(d["nasdaq"]))}
    S = h.signals(d); A, B, floor = [], [], []
    for s in S.columns:
        for x in ev.values():
            c = curve(S[s], x); g = np.where(np.isnan(c), -np.inf, c)
            A += [published(c, k) for k in range(len(c))]
            e = [np.mean(g >= g[k] - 1e-12) for k in range(len(c))]
            B += e; floor.append(min(e))
    A, B = np.array(A), np.array(B)
    print("\nA light with random timing is called significant this often (an honest test: the level itself)")
    for a in (.10, .05, .02, .01, .005, .0025):
        print(f"   level {a:.2%}: published {np.mean(A <= a):.1%}, exact {np.mean(B <= a):.1%}")
    print(f"   the smallest exact p any timing could give: median {np.median(floor):.3f}, from {min(floor):.3f} to {max(floor):.3f}. With 21 pairs, a lone q of 0.10 needs p of {.10 / 21:.4f}")


def main() -> None:
    for lab, f in (("information processing (Y034)", "hist_invest_ipe.csv"), ("all equipment (Y033), as published", "hist_invest_info_equipment.csv")):
        t = table(f)
        print(f"\n{lab}\n" + t.round(3).to_string(index=False))
        print(f"   average false-positive rate at 5%: {t.false_positive_rate.mean():.1%}; pairs with q <= 0.10: published {int((t.q_published <= .10).sum())}, exact {int((t.q_exact <= .10).sum())}, calibrated {int((t.q_calibrated <= .10).sum())} of {len(t)}")
        code = {"orders_core": "H1", "credit": "H2", "capex_decel": "H3", "earnings_squeeze": "H4"}
        print("   best q: " + "; ".join(f"{c} published {t[t.signal == s].q_published.min():.3f}, exact {t[t.signal == s].q_exact.min():.3f}, calibrated {t[t.signal == s].q_calibrated.min():.3f}" for s, c in code.items()))
    tails("hist_invest_ipe.csv")
    h.FILES["ipe"] = "hist_invest_ipe.csv"
    d = {k: h.load(k) for k in h.FILES}; S = h.signals(d); ev = [e for e in h.capex_events(d["ipe"]) if e >= pd.Timestamp(h.START)]
    print("\nReal-time samples (R008), best case with revised data, against downturns on Y034")
    for s, on in START.items():
        x = S[s].dropna(); x = x[x.index >= pd.Period(on).to_timestamp("M")]
        c = curve(x, ev); r = h.score(x, ev)
        L, one = len(c), None
        v = np.zeros(L); p0 = [(e.to_period("M") - x.index[0].to_period("M")).n for e in ev if h.mshift(x.index[0], 24) <= e <= x.index[-1]]
        for q in p0:
            v[q - 12:q - 6] = 1
        ideal = exact(curve(pd.Series(v, index=x.index), ev))
        print(f"   {s:17s} from {on}: {len(p0)} downturns, revised data get {r['hits']}, exact p {exact(c):.2f}; an ideal signal, warning a year ahead of each and never wrongly, gets p {ideal:.2f}")


if __name__ == "__main__":
    main()
