"""
A068 (29 Dec 2026): base rates for the wider credit questions, before anyone states odds.

    ~/auditenv2/bin/python -B audit/credit/a068_base_rates.py > audit/credit/a068_output.txt

S&P, 2024 Annual Global Corporate Default and Rating Transition Study, table 26 (1981-2024), share defaulted within two years: BBB 0.33%, BB- 2.71%, B+ 4.97%, B 6.36%, B- 11.20%, CCC/C 35.92%.
S&P counts missed payments, distressed exchanges and bankruptcies, as the question does. The class: TeraWulf is BB- itself (S&P, October 2025); the campus notes of Applied Digital, Cipher and
Core Scientific are BB- at Fitch. The parents of those three have no rating that I found, and would rank below their notes, so B+ is shown too. SpaceX is investment grade: BBB used.
Nebius and IREN have no company rating that I found. Their bonds are priced like B- or CCC names (A067).
"""
import numpy as np
from scipy.stats import norm
from scipy.integrate import quad
def either(p, rho):                                                              # chance of at least one, names sharing one factor
    if rho == 0: return 1 - np.prod([1 - x for x in p])
    k = norm.ppf(p); return 1 - quad(lambda z: norm.pdf(z) * np.prod(norm.cdf(-(k - np.sqrt(rho) * z) / np.sqrt(1 - rho))), -8, 8)[0]
P = dict(BBB=.0033, BBm=.0271, Bp=.0497, B=.0636, Bm=.1120, CCC=.3592)
print("chance that at least one defaults within two years                 names apart   linked 0.3   linked 0.5")
for nm, p in (("SpaceX (BBB) and four landlords at BB-", [P["BBB"]] + [P["BBm"]] * 4), ("SpaceX (BBB) and four landlords at B+", [P["BBB"]] + [P["Bp"]] * 4),
              ("Nebius and IREN at B-", [P["Bm"]] * 2), ("Nebius and IREN at CCC/C", [P["CCC"]] * 2)):
    print(f"{nm:64}" + "".join(f"{either(p, r):13.3f}" for r in (0, .3, .5)))
