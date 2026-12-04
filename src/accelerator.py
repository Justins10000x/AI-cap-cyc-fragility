"""
accelerator.py -- what happens to Nvidia if hyperscaler capex merely stops growing?

The accelerator principle: a supplier of capital goods sells into the GROWTH of its customers'
capacity, so its revenue depends on capex continuing to rise, not just staying high. In
2000-01, carriers did not need to cut spending much for Cisco, Lucent and Nortel to collapse.

From filed and reported data:
  1. Ratio: Nvidia revenue / the five hyperscalers' capex (both over 4 quarters). Nvidia's
     fiscal quarters (ending late Jan/Apr/Jul/Oct) are mapped to the calendar quarter they
     mostly cover. Nvidia also sells to others (neoclouds, labs, governments, China), so this
     is a co-movement ratio, not Nvidia's share of the five's spending.
  2. Lead-lag: correlation of year-on-year growth rates at leads and lags (descriptive only;
     overlapping windows, ~30 quarters).
  3. Expansion vs replacement: depreciation run-rate (latest quarter x 4) as a proxy for the
     spending needed just to replace the current fleet; the rest of capex is expansion.
  4. Consistency check: Nvidia's own guidance for fiscal 2028 (~calendar 2027) against the
     capex forecasts for the five in reported/capex_forecasts.csv, at the observed ratio.

Limits: the ratio's stability is an observation over ~3 years, not a law; capex is cash capex
(the forecasts may include finance leases); Nvidia's fiscal 2028 runs Feb 2027-Jan 2028.
"""
from __future__ import annotations
import os
import numpy as np, pandas as pd
import circular_funding as cf
from hyperscalers import CAPEX_TAG, NAMES
from nvda_valuation import quarterly_revenue

DATA = os.environ.get("DATA_DIR", "data")
REPORTED = os.environ.get("REPORTED_DIR", "reported")
STABLE_FROM = "2024Q1"     # the ratio is reported from here (after the 2023 step-up)


def nvda_calendar(rev: pd.Series) -> pd.Series:
    """Nvidia fiscal quarter-ends -> the calendar quarter they mostly cover (end minus ~45 days)."""
    return pd.Series(rev.values, index=pd.PeriodIndex(rev.index - pd.Timedelta(days=45), freq="Q"), name="nvda")


def five_capex(since="2018-01-01") -> pd.Series:
    parts = []
    for co in NAMES:
        f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
        cf.reconcile(f, CAPEX_TAG[co], since=since)
        q = cf.quarterly(f, CAPEX_TAG[co])
        parts.append(pd.Series(q.values, index=pd.PeriodIndex(q.index, freq="Q"), name=co))
    p = pd.concat(parts, axis=1).dropna()           # only quarters with all five
    return p.sum(axis=1).rename("capex")


def five_depreciation() -> pd.Series:
    from depreciation import DEP_TAG
    parts = []
    for co in NAMES:
        f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
        q = cf.quarterly(f, DEP_TAG[co])
        parts.append(pd.Series(q.values, index=pd.PeriodIndex(q.index, freq="Q"), name=co))
    return pd.concat(parts, axis=1).dropna().sum(axis=1).rename("depreciation")


def ratio_panel(nvda: pd.Series, capex: pd.Series) -> pd.DataFrame:
    x = pd.DataFrame({"nvda": nvda, "capex": capex}).dropna()
    x["nvda_4q"], x["capex_4q"] = x.nvda.rolling(4).sum(), x.capex.rolling(4).sum()
    x["ratio"] = x.nvda_4q / x.capex_4q
    x["nvda_yoy"], x["capex_yoy"] = x.nvda.pct_change(4, fill_method=None), x.capex.pct_change(4, fill_method=None)
    return x


def lead_lag(x: pd.DataFrame, lags=range(-4, 5)) -> pd.Series:
    """corr(Nvidia growth at t, capex growth at t+k). Positive k: capex LATER than Nvidia."""
    y = x.dropna(subset=["nvda_yoy", "capex_yoy"])
    return pd.Series({k: y.nvda_yoy.corr(y.capex_yoy.shift(-k)) for k in lags}, name="corr")


def implied(nvda_revenue: float, ratio: float) -> float:
    """Five's capex consistent with a given Nvidia revenue at a given ratio."""
    return nvda_revenue / ratio


def reported_nvda(path=None) -> dict:
    d = pd.read_csv(path or os.path.join(REPORTED, "nvda_reported.csv")).set_index("item")
    return {k: float(v) for k, v in d.value.items()}


if __name__ == "__main__":
    rv = reported_nvda()
    rev = quarterly_revenue(os.path.join(DATA, "nvda_revenue.json")).set_index("period_end").value
    last_filed = rev.index.max()
    rev.loc[pd.Timestamp("2026-10-26")] = rv["revenue_q"] * 1e9      # 8-K figure; 10-Q delayed
    x = ratio_panel(nvda_calendar(rev.sort_index()), five_capex())
    x["depreciation"] = five_depreciation()
    os.makedirs("results", exist_ok=True)
    x.to_csv("results/accelerator_panel.csv")
    B = lambda v: f"${v/1e9:,.0f}B"
    pd.set_option("display.width", 200)

    s = x.loc[pd.Period(STABLE_FROM, "Q"):, "ratio"]
    print(f"Nvidia revenue / five hyperscalers' capex (4 quarters each), {STABLE_FROM}-{x.index[-1]}: "
          f"mean {s.mean():.2f}, range {s.min():.2f}-{s.max():.2f}  (latest Nvidia quarter from the 8-K)")
    show = x[["nvda", "capex"]].div(1e9).round(1).join(x[["ratio", "nvda_yoy", "capex_yoy"]].round(2))
    print(show.tail(12).to_string())
    print("\nlead-lag: corr(Nvidia growth now, capex growth k quarters later)")
    print(lead_lag(x).round(2).to_string())

    last = x.iloc[-1]
    run_capex, run_dep = 4 * last.capex, 4 * last.depreciation
    print(f"\nlatest quarter ({x.index[-1]}), annualised: capex {B(run_capex)}, depreciation {B(run_dep)} -> "
          f"{1 - run_dep / run_capex:.0%} of capex is expansion beyond replacing the current fleet (at book value)")

    fy27 = (x.nvda.iloc[-3:].sum() + (rv["revenue_guide_q_low"] + rv["revenue_guide_q_high"]) / 2 * 1e9)
    fy28 = fy27 * (1 + rv["fy2028_growth_guide"])
    print(f"\nNvidia fiscal 2027 (3 quarters + guidance midpoint): {B(fy27)}; fiscal 2028 at +{rv['fy2028_growth_guide']:.0%} guide: {B(fy28)}")
    lo, mid, hi = s.min(), s.mean(), s.max()
    print(f"five's 2027 capex consistent with that guide at the observed ratio: {B(implied(fy28, mid))} "
          f"(range {B(implied(fy28, hi))}-{B(implied(fy28, lo))})")
    fc = pd.read_csv(os.path.join(REPORTED, "capex_forecasts.csv"))
    rows = []
    for r in fc[fc.year == 2027].itertuples():
        cap = r.value_usd_bn * 1e9
        rows.append(dict(forecast=f"{r.who} ({r.given_on})", capex_2027=cap, nvda_at_ratio=mid * cap,
                         nvda_low=lo * cap, nvda_high=hi * cap, ratio_needed_for_guide=fy28 / cap,
                         gap_to_guide=fy28 - mid * cap))
    rows.append(dict(forecast="flat at the latest quarter's run-rate", capex_2027=run_capex, nvda_at_ratio=mid * run_capex,
                     nvda_low=lo * run_capex, nvda_high=hi * run_capex, ratio_needed_for_guide=fy28 / run_capex,
                     gap_to_guide=fy28 - mid * run_capex))
    R = pd.DataFrame(rows)
    R.to_csv("results/accelerator_scenarios.csv", index=False)
    print("\nNvidia fiscal 2028 revenue if the observed ratio holds, by 2027 capex forecast for the five:")
    print(pd.DataFrame({"five's 2027 capex": R.capex_2027.map(B),
                        "Nvidia revenue at ratio": R.nvda_at_ratio.map(B) + " (" + R.nvda_low.map(B) + "-" + R.nvda_high.map(B) + ")",
                        "short of the guide": R.gap_to_guide.map(B),
                        "ratio the guide needs": R.ratio_needed_for_guide.map(lambda v: f"{v:.2f}")},
                       ).set_index(R.forecast).to_string())
    g28 = fc[(fc.year == 2028)].value_usd_bn.iloc[0] / fc[(fc.year == 2027) & (fc.who == "Goldman Sachs")].value_usd_bn.iloc[0] - 1
    print(f"\nGoldman's 2028 forecast is {g28:+.0%} on its 2027 figure: at a stable ratio, Nvidia's growth would slow to about that.")
