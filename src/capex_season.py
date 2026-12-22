"""
capex_season.py -- reading the big four's 2027 spending plans the day they are given (late Jan to early Feb 2027).

Fifth and last version, 23 December 2026, before any plan. FROZEN: both chats agreed to change nothing more (audit A032). The first set fixed bands on annual growth. Two faults:
a plan that matched analysts exactly read as bad news, and growth on the 2026 total hides what happens DURING 2027, because
spending rose all through 2026. It also took its analyst figures for November's; they were from 5 August.

Inputs, added by hand to reported/capex_guidance.csv, one row per company and period, with the source:
  CY2027   the plan. Only a figure counts: words such as "significantly higher" are not entered
  CY2026   the year's actual once reported (change_vs_prior "actual"); until then the latest guidance stands
  Q4-2026  the fourth quarter's actual, on the same basis
  Q3-2026  the third quarter's actual, on the same basis. A company without it is not read
  Every row carries basis_code. A company counts only if all its rows carry its own code (BASIS). The first versions looked
  for the word "lease" in the text, so "excluding finance leases" passed (Astra AS006).
Analysts: reported/capex_estimates.csv. The median of the estimates published in the FRESH days before a company's plan.
None that fresh: no comparison is made. Add new ones in January, before the first report.

The reading, fixed now
  pace     the plans over four times the fourth quarter, and over twice the second half. BOTH must agree, or it is a flat plan: one
           lumpy quarter decides nothing. Amazon spent $75.9B in the third quarter and guides about $220B for the year, which leaves
           the fourth near $45B: against that alone almost any plan "keeps rising". A very large fourth does the opposite.
             plan below 2026                      spending turns down                 towards F2 or F3
             both under 0.95                      peaks, then falls during 2027       towards F2
             both above 1.10                      keeps rising                        towards F1 for now
             anything else                        a flat plan                         no evidence either way
           A flat plan says little: first plans were beaten by 11 to 23% in each of 2024 to 2026, and February 2025's
           plan had a pace of 1.08 before spending ran at 1.33 (reported/capex_first_plans.csv, printed beside the reading).
  analysts growth against the growth analysts expected of the same companies: within 5 points is "as expected".
           It says how much is news. It never changes the pace reading.
  T1a      any company below its own 2026 is stress for that light, whatever the total says

    python src/capex_season.py        -> results/capex_season.csv
"""
from __future__ import annotations
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPANIES = ("Microsoft", "Alphabet", "Amazon", "Meta")
FRESH, AS_EXPECTED, FALLING, RISING = 90, 0.05, 0.95, 1.10
BASIS = {"Amazon": "cash", "Alphabet": "capex", "Meta": "capex_plus_lease_principal", "Microsoft": "capex_plus_finance_leases"}
COLS = ["company", "given_on", "plan_2027", "base_2026", "base_is", "q4_2026", "half_2026", "same_basis", "growth", "pace", "pace_half",
        "analysts_2027", "analysts_n", "source"]


def analysts(est: pd.DataFrame, company: str, given_on: str) -> tuple:
    """(median 2027 estimate, number) of those published within FRESH days before the plan."""
    d = (pd.Timestamp(given_on) - pd.to_datetime(est.published)).dt.days
    x = est[(est.company == company) & (est.year.astype(int) == 2027) & (d > 0) & (d <= FRESH)].value_usd_bn.astype(float)
    return (float(x.median()), len(x)) if len(x) else (float("nan"), 0)


def read(g: pd.DataFrame, est: pd.DataFrame) -> pd.DataFrame:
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
        new, old, q4, q3 = (x[x.period == p] for p in ("CY2027", "CY2026", "Q4-2026", "Q3-2026"))
        if new.empty:
            continue
        actual = old[old.change_vs_prior.str.startswith("actual")]
        base, latest = (actual if len(actual) else old).iloc[-1], new.iloc[-1]
        used = [latest.basis_code, base.basis_code] + [r.iloc[-1].basis_code for r in (q4, q3) if len(r)]
        q = float(q4.iloc[-1].mid) if len(q4) else float("nan")
        half = q + float(q3.iloc[-1].mid) if len(q3) and len(q4) else float("nan")
        est_mid, n = analysts(est, co, latest.given_on)
        rows.append(dict(company=co, given_on=latest.given_on, plan_2027=latest.mid, base_2026=base.mid,
                         base_is="actual" if len(actual) else "guidance", q4_2026=q, half_2026=half, same_basis=all(b == BASIS[co] for b in used),
                         growth=latest.mid / base.mid - 1, pace=latest.mid / (4 * q), pace_half=latest.mid / (2 * half), analysts_2027=est_mid, analysts_n=n, source=latest.source))
    return pd.DataFrame(rows, columns=COLS)


def verdict(t: pd.DataFrame) -> dict:
    ok = t[t.same_basis.astype(bool)] if len(t) else t
    if ok.empty:
        return dict(companies=0, reading="no 2027 figure yet", meaning="", against_analysts="")
    growth = ok.plan_2027.sum() / ok.base_2026.sum() - 1
    p = ok.dropna(subset=["q4_2026", "half_2026"])
    of = lambda d: round(p.plan_2027.sum() / d, 9) if len(p) else float("nan")                    # 0.95 and 1.10 exactly are inside
    pace, half = of(4 * p.q4_2026.sum()), of(2 * p.half_2026.sum())
    if growth < 0:
        r = ("spending turns down", "the thesis is happening: towards F2 or F3")
    elif len(p) < len(ok):
        r = ("not read yet", "a company's third or fourth quarter isn't entered")
    elif max(pace, half) < FALLING:
        r = ("peaks, then falls during 2027", "running out of steam: towards F2")
    elif min(pace, half) <= RISING:
        r = ("a flat plan", "no evidence either way: first plans have been beaten by 11 to 23%")
    else:
        r = ("keeps rising", "towards F1 for now, with more to unwind later")
    e = ok.dropna(subset=["analysts_2027"])
    gap = float("nan") if len(e) < len(ok) else (e.plan_2027.sum() - e.analysts_2027.sum()) / e.base_2026.sum()
    news = ("no fresh estimates" if gap != gap else "as expected" if abs(round(gap, 9)) <= AS_EXPECTED else "above analysts" if gap > 0 else "below analysts")
    return dict(companies=len(ok), growth=growth, pace=pace, pace_half=half, gap=gap, reading=r[0], meaning=r[1], against_analysts=news,
                t1a=", ".join(ok[ok.growth < 0].company) or "no")


def main() -> None:
    f = lambda n: os.path.join(ROOT, "reported", n)
    t = read(pd.read_csv(f("capex_guidance.csv")), pd.read_csv(f("capex_estimates.csv")))
    v = verdict(t)
    total = dict(company="TOTAL", growth=v.get("growth"), pace=v.get("pace"), pace_half=v.get("pace_half"), source=f"{v['reading']}; {v['against_analysts']}".strip("; "))
    pd.concat([t, pd.DataFrame([total])]).to_csv(os.path.join(ROOT, "results", "capex_season.csv"), index=False, float_format="%.4f")
    print(t.drop(columns="source").round(3).to_string(index=False) if len(t) else "no company has given a 2027 figure")
    if v["companies"]:
        print(f"{v['companies']} of 4: plans {v['growth']:+.0%} on 2026, {v['pace']:.2f} times the fourth quarter's pace, {v['pace_half']:.2f} times the second half's. "
              f"Reading: {v['reading']} ({v['meaning']}). Against analysts: {v['against_analysts']}. Below their own 2026: {v['t1a']}")
    h = pd.read_csv(f("capex_first_plans.csv"))
    for x in h.itertuples():
        print(f"  first plans for {x.year} ({x.companies}): pace {x.first_plan_usd_bn / 4 / x.fourth_quarter_usd_bn:.2f}, then spent at {x.spent_usd_bn / 4 / x.fourth_quarter_usd_bn:.2f}")
    for x in t[~t.same_basis.astype(bool)].itertuples():
        print(f"NOT COUNTED: {x.company}'s figures are on different bases")


if __name__ == "__main__":
    main()
