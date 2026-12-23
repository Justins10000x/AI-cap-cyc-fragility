# Lenders or profits: which says more about investment a year ahead? (X055, 23 Dec 2026)

`src/who_moves_first.py`. Not advice. **This page replaces a version from the same day that said "lenders matter more than profits". The audit checked it (A035) and that was wrong.**

**Neither trigger is shown to lead investment, in either series.**

| | lenders (t) | profits (t) | out of sample, lenders | out of sample, profits | verdict |
|---|---|---|---|---|---|
| **Information-processing equipment** (the main test; the audit's preview from FRED's table page) | −2.1 | −0.3 | **−12.9%** | −2.3% | neither is shown |
| All equipment, 1973 to 2026 | −4.5 | +1.2 | +13.1% | +6.7% | neither is shown |

Out of sample, a positive figure means the forecast error fell.

**What was wrong**
- **The verdict didn't follow its own rule.** "Lenders" needed profits to add nothing out of sample. They add 6.7%.
- **"Lenders first" was mostly "lenders' data comes out first".** The bond premium is known at once, profits a quarter late. Read on the same date, the lead goes:

| all equipment | lenders (t) | profits (t) |
|---|---|---|
| as registered: premium now, profits a quarter late | −4.5 | +1.2 |
| both one quarter back | −1.5 | +2.5 |
| both in the quarter | −3.3 | +2.7 |

- **The table of which warning came first is gone.** Each warning is on about 30% of the time, so it shows up before almost any date.

**What still stands:** for all equipment, dearer credit goes with weaker investment, and a forecaster does get that number sooner. The audit finds the effect fades after 2010.

**What it means for the thesis: less than it seems.** It says broad bond-market stress hasn't been a reliable one-year warning for computer investment. It doesn't show that credit is unimportant in a bust, because the test
covers ordinary years, and it can't see a squeeze on data-centre borrowers alone. No odds change.

**Now:** the premium averaged −0.31 in the third quarter and was −0.07 in November. Lenders aren't pulling back in the broad market.

**Limits:** yearly targets overlap, so there are about 50 independent years. Investment, profits and the premium are today's revised figures. The first row waits for the real download.
