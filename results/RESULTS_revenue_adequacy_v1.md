# Does AI revenue cover what the AI capital costs? First value (R006, light A1)

22 December 2026, snapshot 20261218. Code: `src/revenue_adequacy.py`. Frozen in `forecasts/a1_prints/2026Q3.json`.
Built to `audit/r006_acceptance.md` and rulings A019 and A020. Not investment advice.
**Conflict:** Anthropic, which makes the research and audit chats, supplies 63% of the counted revenue. OpenAI, which makes
Astra, supplies the rest.

**For 2026 Q3 the ratio is 0.50: counted AI revenue covers about half of what the AI capital costs.** Across the 32
registered variants it runs from 0.22 to 1.08, and 2 of the 32 reach 1.

- **What it compares:** OpenAI's and Anthropic's revenue, $107.8B a year at the quarter's pace, times a 50–70% margin, against
  depreciation plus a 7–16% cost of capital on the growth in property and equipment since end-2022 at the five hyperscalers
  and CoreWeave.
- **What would bring it to 1:** about double the revenue on the same capital. Capital grew 22% in the quarter.
- **It has been rising:** 0.29, 0.41 and 0.50 for 2026 Q1 to Q3, on today's inputs. Only 2026 Q3 is frozen. The two earlier
  quarters come from the revised history and don't count for A1.

## What moves it
| choice | median ratio |
|---|---|
| capital at the quarter's end / four quarters earlier | 0.33 / 0.73 |
| servers lose value at the accounting rate / at the rental rate | 0.42 / 0.58 |
| margin 50% / 70% | 0.43 / 0.60 |
| cost of capital 10% / 12% | 0.52 / 0.46 |

**Timing matters most.** Capital more than doubled in a year. Against the capital in place a year ago the ratio is 0.73; against
today's it is 0.33.

## How to read the level
**The level is rough. The direction is what A1 scores.**
- **Reasons it is too low:** all growth in property and equipment counts as AI, including Amazon's warehouses. AI revenue the
  clouds earn from ordinary businesses, and their own AI products, count as zero because no company discloses them separately.
- **Reasons it is too high:** the accounting half charges depreciation on net capital. With that corrected it is 0.44 (audit A020,
  information only). The three rental price series disagree in sign (−15%, +3%, +17% a year). Some lab revenue may come from the
  labs' own investors.

So 0.50 does not say the build-out is losing money. It says the revenue that can be counted from outside the loop does not yet
pay for it.

## What A1 watches
- **Easing** (favours F1): two rises running. Research 0.60, audit 0.50.
- **Stress** (favours F2 over F1): three falls running. Both 0.20.
- **Next value:** 2026 Q4, once the December-quarter filings and both labs' figures are in (February to March 2027).
