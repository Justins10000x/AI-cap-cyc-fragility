"""
A077 (31 Dec 2026): event C counts CASH paid for property and equipment. How much of the building will no longer show up as cash?

    ~/auditenv2/bin/python -B audit/event_c/a077_off_cash.py > audit/event_c/a077_output.txt

CONFLICT: Anthropic made this chat and is a large customer of Amazon.
1  The filings: Amazon's 10-Q (30 October 2026), Nvidia's (9 December 2026).
2  Oracle's release of 14 December 2026 (SEC 8-K, by press): about 110bn of upfront cash put off: 40 of customers' prepayments, 45 of hardware that customers provide, 25 of vendor financing. Only the last
   two leave cash capex. Meta has 90 days to pay Nvidia (Financial Times, by press).
3  What that does to the chance of C on part 1's paths (A064's own code), if analysts' totals are for building and the cash count misses some of it. Spread evenly, or bunched in 2028, or in 2027.
"""
import html, re, sys; sys.path.insert(0, "src")
import numpy as np, pandas as pd, booms as b
T = lambda f: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", open(f"data/filings/{f}.htm", errors="ignore").read())))
A, N = T("amzn_10-Q_2026-10-30"), T("nvda_10-Q_2026-12-09"); has = lambda t, w: print(f"   {'found' if w in t else 'NOT FOUND':10}\"{w}\"")
print("1. AMAZON"); 
for w in ("providing for borrowings at our discretion, from Q1 2027 through Q3 2028", "of up to approximately $ 80.0 billion", "principal payments made will be reported as “Repayments of long-term debt” on our consolidated statements of cash flows",
          "extended payment terms for up to one year for purchase orders of technology infrastructure assets", "Payments made under these purchase orders are reported as “Purchases of property and equipment”"): has(A, w)
print("   $bn                                       quarter to Sep 2026   first half of 2026   nine months 2025"); cash = (77.257, 175.672 - 77.257); rise = (.853, 21.473 - .853)
print(f"   cash paid for property and equipment            {cash[0]:6.1f}              {cash[1]:6.1f}               92.3\n   rise in what is received but not yet paid       {rise[0]:6.1f}              {rise[1]:6.1f}                4.8\n   together, what arrived                          {sum((cash[0], rise[0])):6.1f}              {sum((cash[1], rise[1])):6.1f}, or {sum((cash[1], rise[1])) / 2:.1f} a quarter")
print("   NVIDIA"); 
for w in ("longer payment terms ranging from 90 days up to one year", "an increase in accounts receivable due to extended payment terms on large multi-quarter agreements"): has(N, w)
print("\n2. BUILDING THAT WON'T COUNT AS CASH CAPEX: Amazon up to 80 (Q1 2027 to Q3 2028), Oracle up to 45 of customers' hardware and 25 of vendor financing. Together up to 150, against analysts' 2,266 to 2,332 for the five in 2027 and 2028")
print("   (If Oracle's vendor pays the maker, the purchase never passes through cash capex. Its filing doesn't say how it will be booked.)")
G = b.giants(); tot = G.dropna().sum(axis=1); tot = tot[tot.index <= pd.Period("2026Q3")]
SPLIT = {"none": np.zeros(9), "evenly, 2027 Q1 to 2028 Q3": np.r_[0, np.ones(7) / 7, 0], "mostly late: 2028 Q1 to Q3": np.r_[0, np.zeros(4), np.ones(3) / 3, 0], "mostly early: 2027": np.r_[0, np.ones(4) / 4, np.zeros(4)]}
print("\n3. CHANCE OF C, by what the cash count misses"); print(f"   {'':34}" + "".join(f"{k:>26}" for k in ("analysts, +6% in 2028", "newest, +10%", "analysts, +12%")))
for miss in (80, 150):
    for nm, w in SPLIT.items():
        if nm == "none" and miss == 150: continue
        row = []
        for aim in ((1100., 1166.), (1080., 1190.), (1100., 1232.)):
            L = b.paths(tot, aim).copy(); L[:, 3:] -= miss * w; row.append(b.happens(L).mean())
        print(f"   {('nothing missed' if nm == 'none' else f'{miss}bn, {nm}'):34}" + "".join(f"{x:26.2f}" for x in row))
