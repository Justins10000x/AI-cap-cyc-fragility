"""
spacex.py -- SpaceX was missing from this project (audit A063). How does it look on the tests the six big spenders get? $ billion.

CONFLICT, twice over: this chat is Claude, made by Anthropic. Anthropic is SpaceX's largest computing customer, and SpaceX's AI unit competes with Anthropic. Astra should check this.

An ADDED case, not one of the six: C, K and K2 name their companies and stay as registered. The rules are the ones already fixed for the six (closed_window.py X051, cushion.py), so
nothing here was chosen after seeing SpaceX's figures except these five lines, each marked "added":
  plan        spending at the middle of the company's plan for the December quarter (35 to 40), x 4. SpaceX is the only one whose plan is twice its latest quarter
  chips       the same, if the leased chips are part of that spending: their cost comes off, and the 15% paid up front and a year's rent go on. (Until 31 December 2026 this left out the 15% and used
              the press's 47bn; the contract, read by Astra, has up to 51.3bn of equipment and 43.6bn financed at 8.28%.)
  pace        the plan, with cash flow at the September quarter's pace (four times the 9.6) instead of the last four quarters: it has quadrupled in three months
  both        the plan with the leased chips in it AND cash flow at September's pace: the kindest reading (audit A066)
  leaves      cash flow at September's pace, less a third of it (Anthropic was 34.5% of that quarter's sales; what leaves cash flow could be more or less)

Inputs are read by hand from the 10-Q and press (reported/spacex.csv) until `fetch_data.py` has saved SpaceX's own file; `check()` then compares the two.

    python3 src/spacex.py      -> results/spacex.csv
    python3 src/spacex.py odds    a rough sum for SPCX-DEBT-2027H1-GE25 (every range is a judgement)
"""
from __future__ import annotations
import os
import sys

import numpy as np
import pandas as pd

import circular_funding as cf
import closed_window as cw

READ = os.path.join(os.environ.get("REPORTED_DIR", "reported"), "spacex.csv")
RATE, TERM = 0.0828, 5
QUARTERS = ("2025Q4", "2026Q1", "2026Q2", "2026Q3")


def read() -> dict:
    t = pd.read_csv(READ)
    assert not t.duplicated(["item", "period"]).any()
    return {(r["item"], str(r.period)): float(r.usd_bn) for _, r in t.iterrows()}


def panel(v: dict) -> pd.DataFrame:
    """The same columns as closed_window.panel"""
    p = pd.DataFrame({"ocf": [v["operating_cash_flow", q] for q in QUARTERS], "capex": [v["capital_spending", q] for q in QUARTERS]},
                     index=pd.PeriodIndex(QUARTERS, freq="Q").to_timestamp(how="end").normalize())
    last = QUARTERS[-1]
    return p.assign(fin=float("nan"), buybacks=0.0, dividends=0.0, liquid=v["cash_and_securities", last], due=v["due_within_a_year", last])


def rent(debt: float) -> float:
    """A year's level payment that repays the debt over the lease"""
    return debt * RATE / (1 - (1 + RATE) ** -TERM)


def months(own_cash: float, flow: float, spending: float) -> float:
    """How long cash lasts when a quarter's spending exceeds a quarter's cash flow. inf if it doesn't."""
    return float("inf") if spending <= flow else 3 * own_cash / (spending - flow)


def lines(v: dict) -> pd.DataFrame:
    p, last = panel(v), QUARTERS[-1]
    base = cw.fund(p, **cw.CENTRAL)
    own, plan = base["own_money"], 4 * (v["plan_low", "2026Q4"] + v["plan_high", "2026Q4"]) / 2
    chips = plan - v["chips_leased_cost", "2026-11-17"] + v["chips_leased_up_front", "2026-11-17"] + rent(v["chips_leased_debt", "2026-11-20"])
    q = p.iloc[-1]
    free = q.liquid * (1 - cw.CENTRAL["kept"]) - q.due
    rows = [("the rule for the six: September quarter x 4", own, 4 * q.capex, months(free, q.ocf, q.capex)),
            ("added: the plan for the December quarter x 4", own, plan, months(free, q.ocf, plan / 4)),
            ("added: the same, if the leased chips are part of it", own, chips, months(free, q.ocf, chips / 4)),
            ("added: the plan, cash flow at the September pace", free + 4 * q.ocf, plan, months(free, q.ocf, plan / 4)),
            ("added: both, chips in the plan and September's cash flow", free + 4 * q.ocf, chips, months(free, q.ocf, chips / 4)),
            ("added: the plan, and a third of September's cash flow leaves", free + 4 * q.ocf * 2 / 3, plan, months(free, q.ocf * 2 / 3, plan / 4))]
    rows += [(f"analysts' {k} for 2027", own, v[f"analysts_2027_{k}", "2027"], months(free, q.ocf, v[f"analysts_2027_{k}", "2027"] / 4)) for k in ("low", "middle", "high")]
    return pd.DataFrame([dict(line=a, own_money=o, spending=s, covered=o / s, short_by=max(0.0, s - o), months_of_cash=m) for a, o, s, m in rows])


def grid(v: dict) -> pd.Series:
    p = panel(v)
    return pd.Series([cw.fund(p, **k)["covered"] for k in cw.GRID])


def check(v: dict, path: str) -> pd.DataFrame:
    """Hand-read figures against SpaceX's own data file, once it has been downloaded"""
    f = cf.load_facts(path)
    x = pd.DataFrame({"operating_cash_flow": cf.quarterly(f, cw.OCF_TAG), "capital_spending": cf.quarterly(f, "PaymentsToAcquirePropertyPlantAndEquipment")}) / 1e9
    x.index = pd.PeriodIndex(x.index, freq="Q").astype(str)
    rows = [dict(item=i, quarter=q, by_hand=v[i, q], filed=x[i].get(q, float("nan"))) for i in x for q in QUARTERS]
    return pd.DataFrame(rows).assign(gap=lambda t: t.by_hand - t.filed)


def odds(v: dict, n: int = 400_000, seed: int = 0, bar: float = 25.0) -> dict:
    """Does SpaceX need, and choose, $25B or more of new debt in the first half of 2027? Fixed before the first run; no range was changed after it."""
    r = np.random.default_rng(seed)
    q4 = r.uniform(v["plan_low", "2026Q4"], v["plan_high", "2026Q4"], n)
    cash = v["cash_and_securities", "2026Q3"] - q4 + r.uniform(8, 13, n)                                            # at the end of 2026
    year = r.triangular(v["analysts_2027_low", "2027"] * .75, v["analysts_2027_middle", "2027"], 336, n)            # it may also slow down
    half = year * r.uniform(.40, .50, n) - 47.0 * (r.random(n) < .5) + 10.69 / 4      # the press's 47bn and 42.7bn at 8%, as read on the day it was stated
    end = cash - half + r.uniform(18, 32, n)                                                                       # cash at the end of June with nothing raised
    need = np.maximum(0, r.uniform(20, 45, n) - end)                                                               # what it wants to keep on hand
    raised = need * r.uniform(1.0, 1.5, n)                                                                        # companies raise ahead of need
    debt = raised * r.choice([1.0, 0.5, 0.0], n, p=[.70, .20, .10])                                               # the rest is shares, or customers paying ahead
    return dict(chance=float((debt >= bar).mean()), cash_end_june_if_nothing_raised=float(np.median(end)), middle=float(np.median(debt)), low=float(np.quantile(debt, .1)), high=float(np.quantile(debt, .9)))


def main() -> None:
    if sys.argv[1:] == ["odds"]:
        print({k: round(x, 2) for k, x in odds(read()).items()})
        return
    v = read(); p, t, g = panel(v), lines(v), grid(v)
    t.round({"covered": 2}).round({c: 1 for c in ("own_money", "spending", "short_by", "months_of_cash")}).to_csv("results/spacex.csv", index=False)      # as the dashboard shows it
    print(t.round(2).to_string(index=False))
    print(f"covered over the 24 variants of the rule: {g.min():.2f} to {g.max():.2f}, median {g.median():.2f}")
    print(f"cushion (cash flow over spending): {p.ocf.sum() / p.capex.sum():.2f} over the year, {p.ocf.sum() / (4 * p.capex.iloc[-1]):.2f} at the latest pace")
    now = pd.read_csv("results/closed_window.csv")
    risk, spend = now.at_risk.sum(), now.spending.sum()
    for lab, i in (("at the September pace", 0), ("at the plan", 1)):
        print(f"the six and SpaceX {lab}: {risk + t.short_by[i]:.0f} of {spend + t.spending[i]:.0f} depends on new money ({(risk + t.short_by[i]) / (spend + t.spending[i]):.0%}); the six alone {risk / spend:.0%}")
    latest = {n: cw.panel(c).capex.iloc[-1] for c, n in cw.LABEL.items()}
    print("latest quarter's spending: " + ", ".join(f"{n} {x:.0f}" for n, x in sorted(latest.items(), key=lambda k: -k[1])) + f"; SpaceX {p.capex.iloc[-1]:.0f}, plan {v['plan_low', '2026Q4']:.0f} to {v['plan_high', '2026Q4']:.0f}")
    f = os.path.join(cw.DATA, "spcx_companyfacts.json")
    print(check(v, f).round(3).to_string(index=False) if os.path.exists(f) else "SpaceX's own data file isn't here yet: figures are by hand")


if __name__ == "__main__":
    main()
