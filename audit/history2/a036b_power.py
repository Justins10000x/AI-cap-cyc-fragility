"""
a036b_power.py -- could a real-time test of the H lights that starts when the first-release files start ever tell us anything?

Written before any first-release value was read for this purpose: only each file's first date is used. The signals are built from REVISED data, the best case,
and cut to the months a real-time version would cover. If the best case can't reach a small p, neither can the real thing.

    python3 -B audit/history2/a036b_power.py
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import history as h  # noqa: E402

h.DATA = str(ROOT / "data")
h.FILES["ipe"] = "hist_invest_ipe.csv"
# first release in the file, and the first month a signal exists: a year of growth, plus the look-back its rule needs
START = {"orders_core": ("NEWORDER", "1997-03", "1998-05"), "orders_tech": ("A34SNO", "2011-07", "2012-09"), "supplier_decel": ("IPG3344S", "2015-03", "2017-04"),
         "capex_decel": ("Y034", "2014-10", "2017-10"), "earnings_squeeze": ("Y034 and CP", "2014-10", "2015-10"),
         "earnings_squeeze, profits real-time only": ("CP", "1972-08", "1986-01")}


def best(L, ev, on_max=.40, runs=(3, 6, 9, 12)):
    """smallest p any signal could get: it warns 6 months before every event, stays on `run` months, never false"""
    out = []
    for run in runs:
        v = np.zeros(L)
        for e in ev:
            v[max(0, e - 6):max(0, e - 6) + run] = 1
        if v.mean() > on_max:
            continue
        s = pd.Series(v, index=pd.date_range("2000-01-31", periods=L, freq="ME"))
        n = h.null_test(s, [s.index[e] for e in ev])
        out.append(n["p_skill"])
    return min(out) if out else np.nan


def main() -> None:
    d = {k: h.load(k) for k in h.FILES}
    ev = [e for e in h.capex_events(d["ipe"]) if e >= pd.Timestamp(h.START)]
    S = h.signals(d)
    print("Downturns on Y034:", ", ".join(f"{e:%Y-%m}" for e in ev))
    for sig, (src, first, on) in START.items():
        s = S[sig.split(",")[0]].dropna()
        s = s[s.index >= pd.Period(on).to_timestamp("M") + pd.offsets.MonthEnd(0)]
        r = h.score(s, ev); n = h.null_test(s, ev)
        lo, hi = s.index.min(), s.index.max()
        inn = [e for e in ev if h.mshift(lo, 24) <= e <= hi]
        pos = [(e.to_period("M") - lo.to_period("M")).n for e in inn]
        print(f"   {sig:42s} {src:11s} from {first}, usable {lo:%Y-%m}: {len(s)} months, {r['n_events']} downturns ({', '.join(f'{e:%Y-%m}' for e in inn)}); revised data get {r['hits']} of {r['n_events']}, "
              f"false {r['false_alarms']} of {r['episodes']}, p {n['p_skill']:.2f}; a perfect signal gets p {best(len(s), pos):.3f}")


if __name__ == "__main__":
    main()
