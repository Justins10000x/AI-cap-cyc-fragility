"""
a036_rates.py -- X040 checked: is a constant 5-point premium fair, and is "mostly interest rates" the right reading?

Rebuilds the five's reading with the audit's own valuation code, then 1 splits today against history into prices and rates, 2 lets only part of a move in
yields reach the discount rate, 3 lets the premium move, 4 uses inflation-adjusted yields, 5 asks how many separate episodes there are.
Outside inputs, read 23 Dec 2026: breakeven_monthly.csv (FRED T10YIEM); year-end implied premia for the S&P 500 (Damodaran, histimpl.html, Jan 2026 update).

    python3 -B audit/expect/a036_rates.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
TAX, G, K, GT = .18, .15, .20, .03
# implied equity risk premium at the end of each year, %, Damodaran
ERP = {2015: 6.12, 2016: 5.69, 2017: 5.08, 2018: 5.96, 2019: 5.20, 2020: 4.72, 2021: 4.24, 2022: 5.94, 2023: 4.60, 2024: 4.33, 2025: 4.23}


def value(n: int, r: float, gt: float = GT) -> float:
    """worth of 1 of after-tax profit that grows 15% for n years, then gt with new capital earning r"""
    v, c = 0.0, 1.0
    for t in range(1, n + 1):
        c *= 1 + G
        v += c * (1 - G / K) / (1 + r) ** t
    return v + c * (1 + gt) / r / (1 + r) ** n          # (1 - gt/r) / (r - gt) = 1/r


def years(multiple: float, r: float, gt: float = GT) -> float:
    p = value(0, r, gt)
    if multiple <= p:
        return 0.0
    for n in range(1, 61):
        c = value(n, r, gt)
        if c >= multiple:
            return n - 1 + (multiple - p) / (c - p)
        p = c
    return float("inf")


def say(label, v, t):
    v = np.asarray(v)
    print(f"   {label:58s} today {t:5.1f}  median {np.median(v):5.1f}  at or above today {int((v >= t).sum()):2d} of {len(v)} ({np.mean(v >= t):.0%})")


def main() -> None:
    h = pd.read_csv(ROOT / "results/expectations_history.csv").query("company == 'the five'").reset_index(drop=True)
    n = pd.read_csv(ROOT / "results/expectations.csv").query("company == 'the five'").iloc[0]
    d = pd.read_csv(ROOT / "data/dgs10.csv")
    y = pd.Series(pd.to_numeric(d.iloc[:, 1], errors="coerce").values, index=pd.to_datetime(d.iloc[:, 0])).dropna() / 100
    at = lambda s, t: float(s[s.index <= pd.Timestamp(t)].iloc[-1])
    Y, y0 = np.array([at(y, t) for t in h.date]), at(y, n.date)
    M, m0 = (h.ev_bn / (h.oi_ttm_bn * (1 - TAX))).to_numpy(), n.ev_bn / (n.oi_ttm_bn * (1 - TAX))
    base, t0 = np.array([years(a, b + .05) for a, b in zip(M, Y)]), years(m0, y0 + .05)
    print(f"0. Rebuilt: yield {y0:.2%} (median {np.median(Y):.2%}, low {Y.min():.2%}); value over after-tax profit {m0:.1f} (median {np.median(M):.1f})")
    say("10-year yield + 5 points", base, t0)
    print("   above today:", ", ".join(h.date[base >= t0]))
    print("1. Prices or rates? Years of 15% growth needed")
    mm, ym = np.median(M), np.median(Y)
    print(f"   usual price, usual rate {years(mm, ym + .05):.1f} | today's price, usual rate {years(m0, ym + .05):.1f} | usual price, today's rate {years(mm, y0 + .05):.1f} | today's price, today's rate {t0:.1f}")
    print(f"   today's price is above {np.mean(M < m0):.0%} of past quarter ends; today's yield is above {np.mean(Y < y0):.0%}")
    print(f"   across the 41 quarters, the reading moves with the yield (correlation {np.corrcoef(base, Y)[0, 1]:+.2f}) more than with the price ({np.corrcoef(base, M)[0, 1]:+.2f})")
    print("2. How much of a move in yields reaches the discount rate? Today at 10.0% in each case; 100% is X040, 0% is one rate for all")
    for b in (0, .25, .4, .5, .6, .75, 1):
        say(f"{b:.0%} passes through", [years(a, y0 + .05 - b * (y0 - q)) for a, q in zip(M, Y)], t0)
    f = lambda b: np.median([years(a, y0 + .05 - b * (y0 - q)) for a, q in zip(M, Y)]) - t0
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    print(f"   today is exactly the median when {lo:.0%} passes through")
    print("3. A premium that moves: Damodaran's for the whole market, joined by straight lines between year-ends and held at the end-2025 figure in 2026")
    e = pd.Series({pd.Timestamp(f"{k}-12-31"): v / 100 for k, v in ERP.items()})
    P = np.array([np.interp(pd.Timestamp(t).toordinal(), [i.toordinal() for i in e.index], e.values) for t in h.date])
    r = Y + P
    say(f"10-year yield + the market's premium (today {y0 + ERP[2025] / 100:.1%})", [years(a, b) for a, b in zip(M, r)], years(m0, y0 + ERP[2025] / 100))
    for p in (.0385, .0451):
        say(f"the same, with today's premium at {p:.2%}", [years(a, b) for a, b in zip(M, r)], years(m0, y0 + p))
    print(f"   the premium's correlation with the yield, year-ends 2016-2025: {np.corrcoef([at(y, k) for k in e.index[1:]], e.values[1:])[0, 1]:+.2f}")
    print("4. Inflation. The same sum with long-run growth and the 15% moving with expected inflation (breakeven), so only the real yield matters")
    i = pd.read_csv(ROOT / "audit/expect/breakeven_monthly.csv", index_col=0, parse_dates=True).iloc[:, 0] / 100
    I, i0 = np.array([at(i, t) for t in h.date]), float(i.iloc[-1])
    print(f"   breakeven {i0:.2%} now, median {np.median(I):.2%}; real yield {y0 - i0:.2%} now, median {np.median(Y - I):.2%}")
    global G
    out = []
    for a, q, inf in list(zip(M, Y, I)) + [(m0, y0, i0)]:
        G = .15 + inf - i0
        out.append(years(a, q + .05, GT + inf - i0))
    G = .15
    say("growth and rate both move with expected inflation", out[:-1], out[-1])
    print("5. How many separate episodes?")
    s = pd.Series(base)
    rho = s.autocorr(1)
    print(f"   one quarter to the next, correlation {rho:.2f}: 41 quarters carry about {41 * (1 - rho) / (1 + rho):.0f} independent readings")
    late = h.date >= "2023-06-30"
    print(f"   from mid-2023: {int((base[late] >= t0).sum())} of {int(late.sum())} at or above today, median {np.median(base[late]):.1f}; before: {int((base[~late] >= t0).sum())} of {int((~late).sum())}, median {np.median(base[~late]):.1f}")
    print(f"   price alone (one rate for all), from mid-2023: {np.mean(M[late] >= m0):.0%} at or above today")
    print("6. What the reading is worth in money: the fall in price that would bring today back to its own median")
    for lab, med, rr in (("X040", np.median(base), y0 + .05), ("half passes through", np.median([years(a, y0 + .05 - .5 * (y0 - q)) for a, q in zip(M, Y)]), y0 + .05)):
        k = int(med); v = value(k, rr) + (med - k) * (value(k + 1, rr) - value(k, rr))
        print(f"   {lab}: {v / m0 - 1:+.0%}")


if __name__ == "__main__":
    main()
