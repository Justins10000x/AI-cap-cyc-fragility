"""
question_base_rates.py -- base rates behind research's own questions registered on 22 Dec 2026:
TSMC's December 2026 revenue (release tsmc-dec2026) and the ten mid-horizon questions (MHR-*, R026).

Every rate is a rule of succession, (k+1)/(n+2), over the window named beside it. Windows for macro and
Nvidia revenue start in January 2012, the audit's convention (audit/a022_january_base_rates.py). They use
revised data where the source revises, while the questions resolve on first prints.

TSMC has two candidate base rates, and they disagree:
  by month     how often the third month of a quarter beat the second by the ratio the question needs
  by guidance  how often a quarter ended at or above the place in the guided range that the question implies
The baseline registered is the second. It is the harder one to beat: TSMC manages to its guidance, and
anyone can read it. It depends on the quarter's average exchange rate (FX below, to 22 Dec 2026).

Run: python src/question_base_rates.py   -> results/question_base_rates.csv
"""
from __future__ import annotations
import os
import pandas as pd
import circular_funding as cf

DATA = os.environ.get("DATA_DIR", "data")
FX = {"2026-10": 32.222367, "2026-11": 32.896472, "2026-12": 33.015059}   # x-rates.com monthly averages, read 22 Dec
SINCE = "2012-01-01"


def succession(hits) -> tuple[int, int, float]:
    """(k, n, (k+1)/(n+2)) for a sequence of true/false outcomes."""
    hits = [bool(x) for x in hits]
    return sum(hits), len(hits), (sum(hits) + 1) / (len(hits) + 2)


def position(usd_bn: float, low: float, high: float) -> float:
    """Where a quarter's revenue falls in the guided range: 0 at the bottom, 1 at the top."""
    return (usd_bn - low) / (high - low)


def tsmc(thresholds, monthly: pd.Series, guide: pd.DataFrame, fx: float) -> pd.DataFrame:
    """Both base rates for 'December 2026 revenue is at least X' (NT$ million)."""
    done = guide.dropna(subset=["actual_usd_bn"])
    pos = [position(r.actual_usd_bn, r.guide_low_usd_bn, r.guide_high_usd_bn) for r in done.itertuples()]
    now = guide.loc["2026Q4"]
    last, before = monthly["2026-11"], monthly["2026-10"] + monthly["2026-11"]
    ratios = [monthly[f"{y}-{3*k:02d}"] / monthly[f"{y}-{3*k-1:02d}"]
              for y in range(2020, 2027) for k in (1, 2, 3, 4) if f"{y}-{3*k:02d}" in monthly.index]
    rows = []
    for name, x, strict in thresholds:
        usd = (before + x) / fx / 1000
        need = position(usd, now.guide_low_usd_bn, now.guide_high_usd_bn)
        by_m = succession(r > x / last if strict else r >= x / last for r in ratios)
        # the published guidance figures are rounded to 0.1 or 0.01, so allow a thousandth
        by_g = succession(p >= need - 1e-3 for p in pos)
        rows.append({"qid": name, "threshold": x, "quarter_usd_bn": round(usd, 2), "place_in_range": round(need, 2),
                     "k": by_g[0], "n": by_g[1], "base_rate": round(by_g[2], 3),
                     "other_k": by_m[0], "other_n": by_m[1], "other_rate": round(by_m[2], 3)})
    return pd.DataFrame(rows)


def drawdown_windows(close: pd.Series, days: int, fall: float) -> list[bool]:
    """For every start: does the close fall `fall` below its running high within `days` sessions?"""
    v = close.to_numpy(float)
    out = []
    for i in range(len(v) - days + 1):
        w = pd.Series(v[i:i + days])
        out.append(bool((w <= (1 - fall) * w.cummax()).any()))
    return out


def mid_horizon() -> pd.DataFrame:
    rows = []

    def add(qid, what, hits):
        k, n, r = succession(hits)
        rows.append({"qid": qid, "what": what, "k": k, "n": n, "base_rate": round(r, 3)})

    nv = pd.read_csv(f"{DATA}/nvda_us_d.csv", index_col=0, parse_dates=True)["Close"].iloc[:-1]   # last row is intraday
    add("MHR-NVDA-DD25-2027H1", "every 129-session window since Jan 1999 (overlapping)", drawdown_windows(nv, 129, 0.25))
    add("  same, windows since 2012", "check only", drawdown_windows(nv[SINCE:], 129, 0.25))
    vol = nv.pct_change().rolling(63).std() * 252 ** 0.5
    recent, start = nv[SINCE:], vol[SINCE:].to_numpy()
    hits = drawdown_windows(recent, 129, 0.25)
    add("  same, since 2012, starting with 63-day volatility of 55% or more", "check only",
        [x for x, v in zip(hits, start) if v >= 0.55])
    print(f"Nvidia 63-day volatility now {vol.iloc[-1]:.0%}")

    rev = cf.quarterly(cf.load_facts(f"{DATA}/nvda_companyfacts.json"), "Revenues")
    g = (rev / rev.shift(1) - 1).dropna()
    gap = pd.Series(rev.index, index=rev.index).diff().dt.days
    g = g[(gap[g.index].between(80, 100)) & (g.index >= SINCE)]
    add("MHR-NVDA-Q1FY28-GE10", f"Nvidia revenue up 10% or more on the quarter, {g.index[0]:%b %Y} to {g.index[-1]:%b %Y}", g >= 0.10)

    h = pd.read_csv("results/hyperscalers.csv")
    p = h.pivot_table(index="quarter", columns="company", values="capex")[["Microsoft", "Alphabet", "Amazon", "Meta"]]
    b = p.dropna().sum(axis=1)
    add("MHR-BIG4-CAPEX-Q1-UP", "big-four cash capex up on the quarter, since 2022 Q2", (b / b.shift(1) - 1).dropna() > 0)
    q1 = (b / b.shift(1) - 1).dropna()
    add("  same, first quarters only", "check only", q1[q1.index.str.endswith("Q1")] > 0)
    add("MHR-BIG4-CAPEX-Q1-YOY75", "big-four cash capex up 75% or more on the year, since 2023 Q1", (b / b.shift(4) - 1).dropna() >= 0.75)

    t = pd.read_csv("reported/tsmc_monthly_revenue.csv", index_col="month")["revenue_ntd_m"]
    yy = (t / t.shift(12) - 1).dropna()
    add("MHR-TSMC-LT30-2027H1", "any month below +30% on the year in every six-month window since Jan 2021 (overlapping)",
        [bool((yy.iloc[i:i + 6] < 0.30).any()) for i in range(len(yy) - 5)])
    hot = [bool((yy.iloc[i + 1:i + 7] < 0.30).any()) for i in range(len(yy) - 6) if yy.iloc[i] >= 0.50]
    add("  same, after a month at +50% or more", "check only", hot)

    c = pd.read_csv(f"{DATA}/hist_orders_core_capex.csv", index_col=0, parse_dates=True).iloc[:, 0]
    s = c.rolling(3).sum()
    y = (s / s.shift(12) - 1).dropna()
    add("MHR-CORE-GE15-APR27", "core orders, three months on the same months a year earlier, up 15% or more, since Jan 2012", y[SINCE:] >= 0.15)

    f = cf.load_facts(f"{DATA}/orcl_companyfacts.json")
    fcf = (cf.quarterly(f, "NetCashProvidedByUsedInOperatingActivities")
           - cf.quarterly(f, "PaymentsToAcquirePropertyPlantAndEquipment")).dropna() / 1e9
    fcf = fcf["2023-06-01":]
    print("Oracle free cash flow, $B:", fcf.round(1).to_dict())
    add("MHR-ORCL-FCF-LE5-Q3FY27", f"Oracle quarterly free cash flow at -$5B or worse, {fcf.index[0]:%b %Y} to {fcf.index[-1]:%b %Y}", fcf <= -5)
    return pd.DataFrame(rows)


def main() -> None:
    monthly = pd.read_csv("reported/tsmc_monthly_revenue.csv", index_col="month")["revenue_ntd_m"]
    guide = pd.read_csv("reported/tsmc_guidance.csv", index_col="quarter")
    fx = sum(FX.values()) / 3
    a = tsmc([("TSMC-1226-UP", 561907, True), ("TSMC-1226-RECORD", 586890, True),
              ("TSMC-1226-GE620", 620000, False), ("TSMC-1226-GE650", 650000, False)], monthly, guide, fx)
    b = mid_horizon()
    print(f"\nTSMC, at an average of NT${fx:.2f} per US dollar in the quarter"); print(a.to_string(index=False))
    print("\nmid-horizon"); print(b.to_string(index=False))
    out = pd.concat([a.assign(what="quarters since 2024 Q1 at or above this place in the guided range"), b])
    out = out[["qid", "what", "k", "n", "base_rate", "threshold", "quarter_usd_bn", "place_in_range", "other_k", "other_n", "other_rate"]]
    out.to_csv("results/question_base_rates.csv", index=False)


if __name__ == "__main__":
    main()
