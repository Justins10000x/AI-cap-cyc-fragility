"""
wide_credit.py -- base rates for the wider credit questions (audit A065): by the end of 2028, does any of five other AI builders miss a payment, swap its debt in distress, or go bankrupt?

S&P's average share of rated companies that defaulted within two years, 1981 to 2024, all over the world (2024 Annual Global Corporate Default And Rating Transition Study, table 26, read 29 Dec 2026).
S&P counts missed payments, distressed exchanges and bankruptcies, as the question does. The five can fall together, so the chance of at least one is taken with a link between them.

  SpaceX        BBB   (S&P BBB+, by press)
  TeraWulf      BB-   (S&P, affirmed August 2026)
  the others    B+    Applied Digital, Cipher, Core Scientific: no parent rating found. Fitch has their campus notes at BB- (audit A068), and a parent ranks below them. Shown with BB- and B too

Nebius and IREN are asked about alone, at B-: their convertible bonds already price them like companies above 1,000bp (audit A065, A067), and HYPOTHESES.md keeps such a name out of a group.

    python3 src/wide_credit.py
"""
from __future__ import annotations

import numpy as np
from scipy.stats import norm

TWO_YEARS = {"BBB": .0033, "BB": .0138, "BB-": .0271, "B+": .0497, "B": .0636, "B-": .1120, "CCC/C": .3592}
KNOWN, UNRATED = {"SpaceX": "BBB", "TeraWulf": "BB-"}, ("Applied Digital", "Cipher", "Core Scientific")


def any_of(p: list, link: float) -> float:
    """Chance that at least one happens, when one shared shock explains `link` of what moves each"""
    z, w = np.polynomial.hermite_e.hermegauss(80); w = w / w.sum()
    none = np.ones_like(z)
    for x in p:
        none = none * (1 - norm.cdf((norm.ppf(x) - np.sqrt(link) * z) / np.sqrt(1 - link)))
    return float(1 - (w * none).sum())


def group(rating: str = "B+", link: float = 0.5) -> float:
    return any_of([TWO_YEARS[r] for r in KNOWN.values()] + [TWO_YEARS[rating]] * len(UNRATED), link)


if __name__ == "__main__":
    print("chance that at least one of the five fails within two years, by the rating given to the three unrated ones and the link")
    for r in ("BB-", "B+", "B"):
        print(f"  {r:3}", "  ".join(f"link {k}: {group(r, k):.3f}" for k in (0.0, 0.3, 0.5, 0.7)))
    print(f"Nebius or IREN alone, B-: {TWO_YEARS['B-']:.3f}")
