"""
CORRECTED 29 December by A067 (a067_all_convertibles.py): Nebius's notes repay 110% to 125% of what was borrowed, which this file missed, and the one priced here falls due in
February 2030, not August. Its spread is about 1,200bp, not 520 to 710. IREN's other notes are over 1,000bp with no model at all.

A065 (28 Dec 2026): are the small builders under the 1,000bp bar in HYPOTHESES.md? Needed for the wider credit question.

    ~/auditenv2/bin/python -B audit/credit/a065_convertible_spreads.py > audit/credit/a065_output.txt

The secured campus bonds of Applied Digital, Cipher, Core Scientific and TeraWulf have quoted spreads. IREN and Nebius have only convertible bonds. A convertible's price holds
an option on the shares, so its quoted spread flatters the borrower. CoreWeave shows by how much: it has both kinds.

Method. One default rate h a year, recovery R of face, shares go to zero at default and otherwise move with volatility s (Black-Scholes with drift r + h).
  bond        = coupons and face, discounted at r + h, plus R on default
  convertible = the same plus an option to swap it for shares at the end. No early call or conversion, which slightly overstates the option.
Volatility is set so that CoreWeave's convertible gives the same h as its ordinary bonds. That volatility, and lower and higher ones, are then used for IREN.
Shown as what a five-year bond of the same borrower with a 9.5% coupon would yield over Treasuries, as the bar is about bonds.

Prices: press copies. artemis.ai/ai/debt, snapshot 14 December (mostly trades of 1 and 2 December): IREN 1.00% convertible 2033 44.76 at a quoted 845bp (the yield only fits the bond due December 2033, 73.07 a share), CoreWeave 2.875% convertible 2033 73.75,
9.25% 2030 84.25, 9.75% 2031 78.97. TokenPost, 10 December: IREN June 2033 45.77; a Nebius convertible at 66.14, bond not named. Terms: IREN 10-K June 2026 (June 2033 converts at 51.40 a share, December 2033 at 73.07); CoreWeave 10-Q September 2026
(97.85). Shares: CoreWeave from data/crwv_us_d.csv; IREN $14.48 on 4 December after falling 11.2%, so 16.31 the day before; Nebius $101.65 on 4 December (In Probabilities newsletter).
"""
from math import erf, exp, log, sqrt
from scipy.optimize import brentq
N = lambda x: .5 * (1 + erf(x / sqrt(2)))
RF = .0497                                                                       # 13.42% less 845bp, the Treasury yield behind the quoted spread

def straight(c, T, h, R, r=RF):
    n = int(round(T * 2)); t = [T - k / 2 for k in range(n)][::-1]; t = [x for x in t if x > 1e-9]
    a = r + h; return sum(c / 2 * 100 * exp(-a * x) for x in t) + 100 * exp(-a * T) + 100 * R * h / a * (1 - exp(-a * T))
def option(S, K, T, h, s, r=RF):                                                 # per 100 of face
    a = r + h; d = (log(S / K) + (a + s * s / 2) * T) / (s * sqrt(T)); return 100 / K * (S * N(d) - K * exp(-a * T) * N(d - s * sqrt(T)))
def yld(price, c, T):
    return brentq(lambda y: sum(c / 2 * 100 * (1 + y / 2) ** (-2 * x) for x in [T - k / 2 for k in range(int(round(T * 2)))] if x > 1e-9) + 100 * (1 + y / 2) ** (-2 * T) - price, .001, 3)
def as_spread(h, R): return float("nan") if h != h else 1e4 * (yld(straight(.095, 5, h, R), .095, 5) - RF)
def solve(f, price): 
    return brentq(lambda h: f(h) - price, 1e-6, 3) if f(1e-6) > price > f(3) else float("nan")

print("1. The quoted spreads rebuilt from the prices, option ignored (check of dates and terms)")
for nm, p, c, T, q in (("IREN 1.00% convertible, if Dec 2033", 44.76, .01, 7.0, 845), ("IREN 1.00% convertible, if June 2033", 44.76, .01, 6.5, 845), ("CoreWeave 2.875% convertible 2033", 73.75, .02875, 6.3, 334), ("CoreWeave 9.25% 2030", 84.25, .0925, 3.5, 1055), ("CoreWeave 9.75% 2031", 78.97, .0975, 4.8, 1148)):
    print(f"   {nm:36} yield {yld(p, c, T):.2%}, over Treasuries {1e4 * (yld(p, c, T) - RF):.0f}bp (quoted {q})")
print("   Same company, same rank: CoreWeave's convertible looks 700 to 800bp safer than its ordinary bonds. That is the option, not safety")

print("\n2. CoreWeave: the volatility at which its convertible and its ordinary bonds agree (shares at 51.03 to 52.11 on 1 and 2 December)")
fit = {}
for R in (0, .1, .2, .3, .4):
    h = .5 * (solve(lambda x: straight(.0925, 3.5, x, R), 84.25) + solve(lambda x: straight(.0975, 4.8, x, R), 78.97)); g = lambda v: straight(.02875, 6.3, h, R) + option(51.6, 97.85, 6.3, h, v) - 73.75
    fit[R] = brentq(g, .02, 3) if g(.02) < 0 < g(3) else None
    print(f"   recovery {R:.0%}: default rate {h:.1%} a year; its bonds as a five-year spread {as_spread(h, R):.0f}bp; " + (f"volatility {fit[R]:.0%}" if fit[R] else f"none fits: the convertible is {g(.02):.0f} points cheaper than its ordinary bonds imply, even with no volatility"))
print("   So the market pays little for the option, and recovery above 20% doesn't fit. Only the rows that fit are used below")

print("\n3. The spread of an ordinary five-year bond that a convertible implies")
print("   bond                      price  shares  recovery   option worth nothing   CoreWeave's fit   volatility 40%   60%   (nan: the option alone would be worth more than the price allows)")
for nm, p, c, S, K, T in (("IREN 1.00% Dec 2033", 44.76, .01, 15.5, 73.07, 7.0), ("IREN 1.00% June 2033", 45.77, .01, 14.0, 51.40, 6.5), ("IREN 1.00% June 2033", 45.77, .01, 16.3, 51.40, 6.5),
                          ("Nebius, if 0.50% 2030", 66.14, .005, 100, 313.46, 3.7), ("Nebius, if 4.50% 2034", 66.14, .045, 100, 324.65, 7.7), ("Nebius, if 2.625% 2033", 66.14, .02625, 100, 180.31, 6.3)):
    print(f"   {nm:24} option ignored, as quoted: {1e4 * (yld(p, c, T) - RF):.0f}bp over Treasuries; shares alone worth {100 / K * S:.0f}")
    for R in (0, .1, .2):
        row = [as_spread(solve(lambda x: straight(c, T, x, R), p), R)] + [as_spread(solve(lambda x: straight(c, T, x, R) + option(S, K, T, x, v), p), R) for v in (fit[R], .4, .6)]
        print(f"   {'':24} {p:6.2f}  {S:5.1f}   {R:4.0%}  " + "".join(f"{x:16.0f}" for x in row))

print("\n4. The others: quoted spreads over Treasuries, bp (all are secured on one campus, not debts of the whole company)")
for a in (("Applied Digital", "381 to 487 (8 Dec)", "tenants CoreWeave, Oracle, Meta"), ("Cipher", "179 to 252", "Amazon, Google behind the rent"), ("Core Scientific", "489 (early Dec)", "CoreWeave"), ("TeraWulf", "218 to 228; new bonds of 16 Dec about 620", "Google behind the rent; Anthropic")):
    print(f"   {a[0]:16} {a[1]:44} {a[2]}")
