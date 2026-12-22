"""
capex_season.py -- reading the big four's 2027 spending plans the day they are given (late Jan to early Feb 2027).

Written on 22 December 2026, before any of them. The bands below are fixed now so that the answer can't be
argued into shape afterwards.

Input: rows added to reported/capex_guidance.csv for period CY2027, one per company, with the source. Only a figure
counts. Words such as "significantly higher" are not entered: the watch list can't read a row without numbers.
Microsoft guides its fiscal year, so it counts only if it gives a calendar 2027 figure.

What is computed
  growth     the companies' 2027 midpoints over their 2026 spending on the same basis: the 2026 actual once entered
             (period CY2026, change_vs_prior "actual"), otherwise the latest 2026 guidance midpoint
  consensus  the same companies' 2027 estimates of late November 2026 (CONSENSUS), over the same 2026 base
  reading    from BANDS, on the total growth of the companies that gave a figure
  T1a        any company below its own 2026 is stress for the light, whatever the total says

    python src/capex_season.py        -> results/capex_season.csv
"""
from __future__ import annotations
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPANIES = ("Microsoft", "Alphabet", "Amazon", "Meta")
# io-fund.com, late Nov 2026: 2027 capex estimates, $B (secondary)
CONSENSUS = {"Alphabet": 284.8, "Amazon": 256.5, "Microsoft": 207.6, "Meta": 185.6}
BANDS = [  # upper bound of growth, reading, what it means for the three futures
    (0.00, "spending turns down", "the thesis is happening: towards F2 or F3"),
    (0.15, "stalling", "running out of steam: towards F2"),
    (0.30, "slowing, and below what analysts expect", "weakly towards F2"),
    (0.45, "about as expected", "little news"),
    (9.99, "speeding up", "towards F1 for now, with more to unwind later"),
]
BASIS = {"Amazon": "cash", "Alphabet": "capex", "Meta": "lease", "Microsoft": "lease"}   # word each basis must share


def band(growth: float) -> tuple:
    return next((r, m) for top, r, m in BANDS if growth < top)


def read(g: pd.DataFrame) -> pd.DataFrame:
    """One row per company with a 2027 figure, else none for it."""
    g = g.copy()
    g["mid"] = (pd.to_numeric(g.low_usd_bn) + pd.to_numeric(g.high_usd_bn)) / 2
    if g.mid.isna().any():
        raise ValueError(f"a row without figures: {g[g.mid.isna()].company.tolist()}. Words are not entered")
    if g.duplicated(["company", "period", "given_on"]).any():
        raise ValueError("two rows for one company, period and date")
    rows = []
    for co in COMPANIES:
        x = g[g.company == co].sort_values("given_on")
        new, old = x[x.period == "CY2027"], x[x.period == "CY2026"]
        if new.empty:
            continue
        actual = old[old.change_vs_prior.str.startswith("actual")]
        base = (actual if len(actual) else old).iloc[-1]
        latest = new.iloc[-1]
        same = BASIS[co] in latest.basis.lower() and BASIS[co] in base.basis.lower()
        rows.append(dict(company=co, given_on=latest.given_on, plan_2027=latest.mid, base_2026=base.mid,
                         base_is="actual" if len(actual) else "guidance", same_basis=same, growth=latest.mid / base.mid - 1,
                         consensus_2027=CONSENSUS[co], consensus_growth=CONSENSUS[co] / base.mid - 1, source=latest.source))
    return pd.DataFrame(rows, columns=["company", "given_on", "plan_2027", "base_2026", "base_is", "same_basis", "growth",
                                       "consensus_2027", "consensus_growth", "source"])


def verdict(t: pd.DataFrame) -> dict:
    ok = t[t.same_basis] if len(t) else t
    if ok.empty:
        return dict(companies=0, reading="no 2027 figure yet", meaning="")
    growth = ok.plan_2027.sum() / ok.base_2026.sum() - 1
    r, m = band(growth)
    return dict(companies=len(ok), growth=growth, consensus_growth=ok.consensus_2027.sum() / ok.base_2026.sum() - 1, reading=r, meaning=m,
                t1a=", ".join(ok[ok.growth < 0].company) or "no")


def main() -> None:
    t = read(pd.read_csv(os.path.join(ROOT, "reported", "capex_guidance.csv")))
    v = verdict(t)
    pd.concat([t, pd.DataFrame([dict(company="TOTAL", growth=v.get("growth"), consensus_growth=v.get("consensus_growth"),
                                     source=v["reading"])])]).to_csv(os.path.join(ROOT, "results", "capex_season.csv"), index=False, float_format="%.4f")
    print(t.round(3).to_string(index=False) if len(t) else "no company has given a 2027 figure")
    if v["companies"]:
        print(f"{v['companies']} of 4: 2027 plans {v['growth']:+.0%} on 2026 (analysts in November: {v['consensus_growth']:+.0%}). "
              f"Reading: {v['reading']}. {v['meaning']}. Below their own 2026: {v['t1a']}")
    for x in t[~t.same_basis].itertuples():
        print(f"NOT COUNTED: {x.company}'s 2027 and 2026 figures are on different bases")


if __name__ == "__main__":
    main()
