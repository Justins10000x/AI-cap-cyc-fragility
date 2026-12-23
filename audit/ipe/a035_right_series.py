"""
a035_right_series.py -- X054 and X055 on information-processing equipment, and how far to trust them.
Data: FRED's Y034 table page read on 23 Dec 2026 (stored copy of 21 Dec), typed into y034_fred_page_2026-12-21.csv; compare with the founder's download.
T1's scripts are run unchanged through DATA_DIR, so nothing in data/ or results/ is touched.

    DATA_DIR=<copy of data/hist_* plus hist_invest_ipe.csv> python3 -B audit/ipe/a035_right_series.py
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "audit/who_first")]
import history as h  # noqa: E402
import who_moves_first as w  # noqa: E402
import a035_check as a  # noqa: E402

h.FILES["ipe"] = "hist_invest_ipe.csv"


def main() -> None:
    ipe = h.load("ipe")
    g = ipe.pct_change(4, fill_method=None)
    S = h.signals({k: h.load(k) for k in h.FILES})
    ev = [e for e in h.capex_events(ipe) if e >= pd.Timestamp(h.START)]
    print("1. How deep was each downturn? Lowest growth on the year in the two years from its start")
    gm = h.to_monthly_q(g)
    deep = {e: gm[(gm.index >= e) & (gm.index <= h.mshift(e, 24))].min() for e in ev}
    print("   " + ", ".join(f"{e:%Y-%m} {x:+.1%}" for e, x in deep.items()))
    for cut in (0, -.01, -.03, -.05):
        big = [e for e in ev if deep[e] <= cut]
        for s, c in (("capex_decel", "H3"), ("earnings_squeeze", "H4")):
            r, n = h.score(S[s], big), h.null_test(S[s], big)
            print(f"   {c}, downturns of {cut:.0%} or worse: warned {r['hits']} of {r['n_events']}; false alarms {r['false_alarms']} of {r['episodes']}; skill {n['skill']:.2f}, p {n['p_skill']:.3f}")
    d = w.frame("hist_invest_ipe.csv")
    print("2. X055 on the right series"); a.line("as registered", d); a.line("lenders one quarter older, as profits are", d.assign(lenders=d.lenders.shift(1)))
    a.line("without quarters whose year touches 2008-09", d[(d.index < pd.Period("2007Q1")) | (d.index > pd.Period("2009Q4"))])
    a.line("1973 to 1994", d[d.index < pd.Period("1995Q1")]); a.line("1995 on", d[d.index >= pd.Period("1995Q1")])
    for nm in ("lenders", "profits"):
        print(f"   out of sample, {nm}: R2 %+.3f t %.2f; against a plain average %+.3f" % (*a.oos(d, ["own"], ["own", nm], 5)[:2], a.oos(d, [], [nm], 5)[0]))
    print("3. What would switch each light on with the fourth-quarter figure, given today's third quarter")
    for lab, f in (("all equipment", "hist_invest_info_equipment.csv"), ("information processing", "hist_invest_ipe.csv")):
        s = w.fred(f); k = s.pct_change(4); need = k.iloc[-8:].max() / 2
        print(f"   H3 on {lab}: growth on the year below {need:.1%}, so a fall of {1 - s.iloc[-4] * (1 + need) / s.iloc[-1]:.1%} or more in the quarter; quarters since 1986 with a fall that big: {int((s['1986':].pct_change() <= s.iloc[-4] * (1 + need) / s.iloc[-1] - 1).sum())}")


if __name__ == "__main__":
    main()
