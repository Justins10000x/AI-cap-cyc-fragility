"""
A067 (29 Dec 2026): A065 judged Nebius and IREN on one bond each, and missed that Nebius's notes repay MORE than was borrowed. Here are all of their convertibles.

    ~/auditenv2/bin/python -B audit/credit/a067_all_convertibles.py > audit/credit/a067_output.txt

Prices: TradingView's bond pages, read from copies saved 18 December 23:37 UTC (IREN) and 24 December 12:08 UTC (Nebius). The pages give no trade dates, so a price may be older.
Shares: IREN 14.18 on 18 December (Trading 212); Nebius 95.17 on 24 December (Seeking Alpha).
Terms: IREN 10-K June 2026, notes table. Nebius 20-F for 2025 (September 2025 notes repay 115%), releases of 17 March 2026 (both repay 120%) and 19 August 2026 (110% in 2030, 125% in 2034).
Coupons are paid on the original amount. The ten-year Treasury was 4.98% on 18 December and 5.02% on 22 December (data/dgs10.csv); 4.9% is used for these shorter bonds.

1  Yield to repayment with the option worth nothing. This is the LOWEST spread each bond can imply: the option can only add to it.
2  One default rate and one share volatility for all of a company's bonds together (least squares on price), so no volatility is borrowed from CoreWeave as in A065.
"""
from datetime import date
from math import erf, exp, log, sqrt
from scipy.optimize import brentq, minimize
N = lambda x: .5 * (1 + erf(x / sqrt(2))); RF = .049
BONDS = {"IREN": (date(2026, 12, 18), 14.18, [("0% Jul 2031", 48.37, 0, 100, date(2031, 7, 1), 85.63, 1.00), ("0.25% Jun 2032", 48.95, .25, 100, date(2032, 6, 1), 51.40, 1.15), ("1% Jun 2033", 47.10, 1, 100, date(2033, 6, 1), 51.40, 1.15),
                  ("1% Dec 2033", 38.86, 1, 100, date(2033, 12, 1), 73.07, 3.00)]),
         "Nebius": (date(2026, 12, 24), 95.17, [("0.5% Feb 2030", 67.37, .5, 110, date(2030, 2, 15), 313.46, 3.45), ("1% Sep 2030", 90.71, 1, 115, date(2030, 9, 15), 138.75, 1.58), ("1.25% Mar 2031", 77.14, 1.25, 120, date(2031, 3, 15), 183.22, 2.5875),
                    ("2.75% Sep 2032", 89.13, 2.75, 115, date(2032, 9, 15), 138.75, 1.58), ("2.625% Mar 2033", 74.67, 2.625, 120, date(2033, 3, 15), 180.31, 1.75), ("4.5% Feb 2034", 61.75, 4.5, 125, date(2034, 2, 15), 324.65, 2.30)])}
def times(T): return [T - k / 2 for k in range(int(T * 2) + 1) if T - k / 2 > 1e-6]
def yld(price, c, F, T):
    return brentq(lambda y: sum(c / 2 * (1 + y / 2) ** (-2 * x) for x in times(T)) + F * (1 + y / 2) ** (-2 * T) - price, 1e-4, 3)
def value(h, s, R, S, c, F, T, K, r=RF):
    a = r + h; v = sum(c / 2 * exp(-a * x) for x in times(T)) + F * exp(-a * T) + 100 * R * h / a * (1 - exp(-a * T))
    X = F / 100 * K; d = (log(S / X) + (a + s * s / 2) * T) / (s * sqrt(T)); return v + 100 / K * (S * N(d) - X * exp(-a * T) * N(d - s * sqrt(T)))
def as_spread(h, R):                                                             # a 9.5% five-year bond of the same borrower
    a = RF + h; p = sum(4.75 * exp(-a * x) for x in times(5)) + 100 * exp(-5 * a) + 100 * R * h / a * (1 - exp(-5 * a)); return 1e4 * (yld(p, 9.5, 100, 5) - RF)

for co, (day, S, B) in BONDS.items():
    print(f"\n{co}, shares {S}, {day}"); print("   bond               price  repays   shares worth   yield    over Treasuries, option worth nothing     the same if it repaid 100")
    for nm, p, c, F, m, K, size in B:
        T = (m - day).days / 365.25; print(f"   {nm:18} {p:5.2f}   {F:4.0f}      {100 / K * S:5.1f}      {yld(p, c, F, T):6.1%}   {1e4 * (yld(p, c, F, T) - RF):8.0f}bp                              {1e4 * (yld(p, c, 100, T) - RF):8.0f}bp")
    for R in (.1, .2, .3, .4):
        def err(x):
            h, s = exp(x[0]), exp(x[1]); return sum((value(h, s, R, S, c, F, (m - day).days / 365.25, K) - p) ** 2 for _, p, c, F, m, K, _ in B)
        best = min((minimize(err, [log(a), log(b)], method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-7, fatol=1e-9)) for a in (.05, .12, .25) for b in (.2, .5, .9)), key=lambda z: z.fun)
        h, s = exp(best.x[0]), exp(best.x[1]); miss = [round(value(h, s, R, S, c, F, (m - day).days / 365.25, K) - p, 1) for _, p, c, F, m, K, _ in B]
        print(f"   recovery {R:.0%}: default rate {h:.1%} a year, volatility {s:.0%}; an ordinary five-year bond would pay {as_spread(h, R):.0f}bp. Misses, points: {miss}")
    if co == "Nebius":
        print(f"   borrowed on these six {sum(b[-1] for b in B):.2f}bn, to be repaid {sum(b[-1] * b[3] / 100 for b in B):.2f}bn")
