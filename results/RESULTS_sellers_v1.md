# Sellers v1: why returns are falling, and what it means for the chip seller (30 November 2026)

The chain so far: capex is the spending, depreciation is what it costs, and returns are what it
earns. This adds the next three links:
1. **Why** the hyperscalers' returns are falling.
2. **What happens to Nvidia** if their capex merely stops growing (the accelerator).
3. **Whether Nvidia's own numbers** show the signs that came before Cisco's 2001 collapse.

![sellers v1](sellers_v1.png)

**Data.**
- SEC XBRL company facts (quarters reconciled to the 10-K totals).
- Nvidia's 10-K and 10-Q text for its commitments.
- Nvidia's October 2026 quarter revenue from its 8-K results release; the 10-Q is delayed.
- Reported figures (Nvidia's guidance and bank forecasts for 2027 capex) in `reported/`, each
  with its source and grade.

Code: `src/dupont.py`, `src/accelerator.py`, `src/seller_quality.py`, figure
`src/make_figure_sellers.py`. Tests: `tests/test_dupont.py` (2), `tests/test_accelerator.py` (3),
`tests/test_seller_quality.py` (1), and 2 new tests in `tests/test_watchlist.py`.

## 1. Why returns are falling: capital outrunning revenue, not margins

Return on capital = operating margin × revenue per dollar of capital. The split is exact in logs.

| | return on capital | operating margin | revenue per $ of capital |
|---|---|---|---|
| **Five combined, Q3 2021 → Q3 2026** | 74% → 41% | 23% → 27% (**+18%**) | 3.19 → 1.51 (**−53%**) |
| Five combined, Q3 2024 → Q3 2026 | 59% → 41% | +9% | −36% |
| Microsoft, since 2021 | 134% → 57% | +12% | −62% |
| Alphabet | 82% → 54% | +10% | −40% |
| Amazon | 23% → 26% | **+112%** | −47% |
| Meta | 98% → 39% | −21% | −49% |
| Oracle | 224% → 25% | −15% | **−87%** |

**Margins went up. The whole decline is capital growing far faster than the revenue it
supports, which is the overbuild signature.** Margins held even as depreciation rose, helped in part by longer
server lives (Meta's 2025 extension alone cut its 2025 depreciation by $2.92B; Depreciation v1).

The exceptions are informative:
- **Amazon's** return held only because its margin doubled (retail recovering), not because its
  capital earns more.
- **Meta and Oracle** are the two where margins also fell.

Caveat: turnover mixes businesses with very different capital needs. A shift toward cloud
lowers revenue per dollar of capital without any overbuild. The data cannot separate the two, although a
62% fall at Microsoft is large for a mix shift alone.

## 2. The accelerator: Nvidia sells into the growth of capex

**Nvidia's revenue has equalled 49–55% of the five hyperscalers' capex (over four quarters) every
quarter since Q1 2024** (mean 0.53). Nvidia also sells to others, so this is co-movement, not
Nvidia's share of the five's spending, but the two have moved in lockstep for three years.
- **Who moves first.** Nvidia's growth has run 3–4 quarters ahead of the five's capex growth
  (correlation 0.55). This is descriptive only: about 30 overlapping quarters, dominated by 2023.
- **How much is expansion.** At the latest quarter's rate, the five spend $922B a year against
  $178B of depreciation. So **81% of their capex is expansion** beyond replacing the current
  fleet. If AI capacity simply stopped growing, the spending needed would be a fraction of
  today's. That is the accelerator: a supplier's revenue depends on growth continuing.

**The consistency check.** Nvidia guided fiscal 2028 (Feb 2027–Jan 2028) revenue up about 75% on
fiscal 2027. Fiscal 2027 is about $424B (three quarters plus the January-quarter guidance
midpoint), so fiscal 2028 is about **$741B**. At the observed ratio, that needs the five to spend
about **$1.40T** in 2027 (range $1.35–1.52T).

| 2027 capex for the five | Nvidia revenue at the observed ratio | short of the guide | ratio the guide needs |
|---|---|---|---|
| Goldman Sachs, $1.2T (above consensus) | $634B ($585–658B) | $107B | 0.62 |
| Wall Street consensus, $1.1T | $581B ($536–603B) | $160B | 0.67 |
| Flat at the latest quarter's rate, $922B | $487B ($449–505B) | $254B | 0.80 |

**Nvidia's guidance needs more 2027 capex from the five than even the most bullish forecast
cited, or a big rise in its revenue from buyers outside the five.** Those buyers are the
neoclouds, AI labs and governments: the part of the market that Nvidia itself finances through
equity stakes, guarantees and cloud-capacity purchases (Circular-funding v1 and Filing-notes v1).
So the guide either assumes record hyperscaler spending or leans on the circular part of demand.

Two caveats:
- The bank forecasts are dated 25 Sep 2026 and may have risen since.
- If they include finance leases, they are on a wider basis than our cash capex, which would make
  the shortfall larger, not smaller.

Goldman's forecast for 2028 is $1.4T, +17% on its 2027 figure. At a stable ratio, Nvidia's
growth would slow from about +90% (last four quarters) to about +75% and then +17%, without any
fall in spending. That is the Cisco 2000–01 shape: the supplier is hurt by deceleration, not
collapse.

## 3. The Cisco-2001 check on Nvidia's own numbers

| | 2024–25 boom range | Jul 2026 | 2022 downturn |
|---|---|---|---|
| Inventory days (inventory ÷ quarterly cost of revenue × 91) | 59–106 | **119** | 93–212 |
| Collection days | 43–54 | **60** (64 in Oct, 8-K) | 52–75 |
| Cash conversion (operating cash flow ÷ net income, 4q) | 0.88–0.99 | **0.70** | 0.98–1.42 |
| Same, excluding investment gains | 0.89–1.00 | **0.80** | 0.97–1.41 |
| Accruals ((net income − cash flow) ÷ assets, 4q) | 0.01–0.10 | **0.27** | −0.05–0.00 |
| Inventory and commitment provisions ÷ revenue | 0.8–5.2% | 0.8% | 1.5–8.5% |

- **Profit is turning into cash more slowly.** In the July quarter, operating cash flow was
  $24.1B against $59.7B of net income. Receivables rose $22B in that quarter, and by another $18B
  to $81B in October (8-K). Accruals are the highest since the series starts in 2012. High accruals are a
  well-documented predictor of weaker future earnings (Sloan, 1996). Even after taking out the
  non-cash investment gains, conversion is 0.80, below every quarter of 2024–25.
- **Inventory is above the boom range but below the 2022 downturn.**
- **Commitments jumped.** Supply and capacity commitments went from $95B (Jan 2026) to $119B
  (Apr) to **$279B** (Jul): $92B for the rest of fiscal 2027, $87B for fiscal 2028 and $88B for
  fiscal 2029. All commitments together were $366B.

**How exposed are the commitments?** At today's 25% cost of revenue, the fiscal-2028 commitments
($87B) are:

| fiscal-2028 revenue case | commitments as a share of cost of goods |
|---|---|
| the guide | 47% |
| Goldman's capex | 55% |
| consensus capex | 60% |
| flat capex | 71% |

They would exceed the whole cost of goods only if revenue fell below **$348B**, 18% below fiscal
2027. Unlike Cisco in 2001, the next year's commitments are covered in every scenario here. **The
exposure is further out:** $88B is committed for fiscal 2029, when the bank forecasts have
hyperscaler capex growth slowing to the teens.

**How the two kinds of measure behave.** Cash conversion and receivables worsen in the late
boom, as sales outrun collections. Inventory days and provisions jump once a downturn starts.
In 2022, cash conversion actually rose above 1 as inventory and receivables turned back into cash.
So the watch list now has both kinds.

## 4. New warning lights (watch list v1.3, before Nvidia's 10-Q)

S1 inventory days above 150. S2 cash conversion excluding investment gains below 0.70. S3 supply
and capacity commitments lower than the previous quarter-end (cutting orders). S4 provisions
above 6% of revenue. All are clear now. The thresholds and stated probabilities are in
[`WATCHLIST.md`](../WATCHLIST.md).

## 5. What this adds to the bubble question

Together with the earlier results:
- **The hyperscalers** are adding capital much faster than revenue (section 1), and the return
  on new capital is near the hurdle (Returns v1).
- **Nvidia's guidance** assumes their capex keeps accelerating, or that the circular part of
  demand fills the gap (section 2).
- **Nvidia's own numbers** show the late-boom signs (cash lagging profit, receivables building),
  not yet the bust signs (inventory, write-downs, order cuts).

The thing to watch is the *rate of change* of hyperscaler capex. Spending does not have to fall
for the company at the centre of the loop to be hurt; it only has to stop accelerating.

## 6. Limits

- **The 0.53 ratio is an observation over three years**, not a law. Nvidia's mix of buyers can
  shift.
- **Nvidia's fiscal year runs a month behind the calendar.** The bank forecasts are secondary
  reports with stated inconsistencies (see `reported/capex_forecasts.csv`).
- **Lead-lag correlations** come from ~30 overlapping quarters, so they are descriptive.
- **Commitments come from the filing text**, and their definition widened between the 10-K and
  the 10-Q.
- **The light thresholds were calibrated on Nvidia's own history**, one downturn (2022) and one
  policy-driven charge (April 2025). That is a small sample.
- Nothing here is investment advice.

## Reproduce

```bash
python src/fetch_data.py --sec-contact "Your Name you@example.com"
python src/dupont.py; python src/accelerator.py; python src/seller_quality.py
python src/make_figure_sellers.py      # -> results/sellers_v1.png
python src/watchlist.py
pytest -q
```

Sources for the reported figures: Nvidia guidance via
[tikr.com](https://www.tikr.com/blog/jensen-who-nvidia-raises-its-outlook-to-grow-approximately-75-without-him-the-stock-still-trades-near-10x);
2027 capex forecasts via [PYMNTS/Bloomberg](https://www.pymnts.com/?p=4233514).
