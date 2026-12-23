# Multiverse v1: where each headline sits among its own variants (R003)

Data snapshot **20261202**, the snapshot behind every published headline. Distance to default is
also shown on **20261209**. Script: `src/multiverse.py`. The choice sets are the audit chat's
(`audit/r003_choice_sets.md`), written before the harness existed. Nothing here is investment advice.

**Pass condition: met.** At the published choices the harness reproduces every headline exactly:
- return on new capital 14.6% / 36.7%
- Oracle's profit hit 33%; Nvidia's second round $28.6B
- CoreWeave's distance to default 0.91 (0.82 with leases), Oracle's 3.30 (2.99)
- every History v1 hit, false alarm, p and q (at 2,000 shifts, seed 0)

## Summary (`results/multiverse_summary.csv`)

| headline | published | median of the variants | range | published value's percentile | specifications |
|---|---|---|---|---|---|
| Return on new capital, unlagged (E2's measure) | 14.6% | 22.4% | 13.5–36.7% | **13th: near the bottom** | 12 |
| Return on new capital, two years, capital lagged a year (X8's measure) | 36.7% | 22.4% | 13.5–36.7% | **96th: the top** | 12 |
| Oracle's profit hit, % of a year's operating income | 33% | 19% | 5–74% | **83rd** | 162 |
| Nvidia's second-round revenue loss | $28.6B | $15.2B | $3.5–64.3B | **82nd** | 162 |
| CoreWeave distance to default (1 Dec) | 0.91 | 0.70 | 0.53–0.91 | **96th: the least stressed** | 12 |
| Oracle distance to default (1 Dec) | 3.30 | 2.83 | 2.36–3.42 | 88th | 12 |
| H1: core orders vs capex downturns, q | 0.021* | 0.031 | 0.005–0.224 | 44th | 72 |
| H2: Baa spread vs capex downturns, q | 0.021* | 0.007 | 0.005–0.111 | 81st (weaker than most variants) | 72 |
| H3: IT-investment slowdown vs Nasdaq bears, q | 0.058* | 0.181 | 0.005–0.748 | 30th (stronger than most) | 72 |
| H4: profit squeeze vs capex downturns, q | 0.092* | 0.093 | 0.047–0.214 | 47th | 72 |

\* The history rows use 1,000 shifts per specification, so the published specification's q differs
from the 2,000-shift publication (H1 0.010, H2 0.037, H3 0.055, H4 0.090). Percentiles compare like
with like.

## What changes

1. **The return on new capital is "about 13–37%, median 22%", not "about 15%".**
   - The unlagged headline is near the bottom of its range, and the lagged one is at the top.
   - The choice that matters most is when new capital is counted: lagging it 2 or 4 quarters lifts
     the measure 6–18 points.
   - Adding operating-lease assets lowers it 1–3 points.
   - This confirms audit finding A005 with numbers. E2's registered rule is unchanged, but its
     measure is the least favourable of the twelve.
   - **X8 status robustness:** across its measure family (lag 2 or 4 quarters, window 4 or 8
     quarters), all four variants read *easing* (21–37%). None reads stress.
2. **Oracle's contagion hit is 19% at the median, not a third.**
   - The 33% is at the 83rd percentile.
   - **Where the shortfall lands** is the biggest driver. Putting it all on cloud payments gives a
     median of 28%; spreading it over all of OpenAI's compute gives 18%, over all its costs 14%.
   - **How much OpenAI raises** comes next: 29% if it raises a quarter of its needs, 10% if three
     quarters.
   - **What holds everywhere:** Oracle's hit exceeds Microsoft's in all 162 variants, and is at
     least five times Microsoft's in 94%. Oracle stays the weak joint.
3. **CoreWeave's distance to default was the most benign of the twelve variants.**
   - All 12 are below 1.0 (0.53–0.91), so M2's trip is robust to measurement.
   - The published choices (a one-year volatility window and the KMV default point) give the
     highest value. Counting all debt, or leases, or using shorter or longer volatility windows,
     lowers it.
   - On 7 Dec it is 0.86 (range 0.51–0.86).
   - Oracle stays between 2.3 and 3.4 in every variant.

   This headline errs toward *less* stress, the opposite of the bias found in the other two.
4. **History: the "robust" and "borderline" labels need revising.**

   > **Withdrawn, 23 December 2026.** This table uses a significance test that was too generous (audit A038) and all-equipment investment. With the corrected test on the right series, none of the 72 variants gives q at or below 0.10 for any
   > light (`results/RESULTS_history_v2.md`, `results/history_v2_choices.csv`). The advice below to give H2 full weight is withdrawn too: block B8 gives no reading on 7 February.

   | light | variants with q ≤ 0.05 | variants with q ≤ 0.10 | label so far | revised |
   |---|---|---|---|---|
   | H1: core orders vs capex downturns | 56% | 81% | robust | moderately robust |
   | H2: Baa spread vs capex downturns | 83% | 99% | borderline | the most robust of the four |
   | H3: IT-investment slowdown vs Nasdaq bears | 25% | 42% | borderline | fragile |
   | H4: profit squeeze vs capex downturns | 3% | 61% | borderline | borderline (and mechanically coupled, A007) |

   - H3 depends on the lead window: its median q is 0.36 with a 12-month window and 0.06 with 18
     or 24 months.
   - Allowing for publication lags hurts H3 (median q 0.23 vs 0.16) but hardly moves H4.
   - Chip-production slowdowns (T2's analogue) and tech orders show no skill in any variant.
5. **A latent bug found by the harness, now fixed** (`history.py`, 9 Dec).
   - **The bug:** window bounds used calendar offsets on month-end dates. A month-end on the 28th
     or 30th moved forward to the 28th or 30th of a 31-day month, so an event dated on the 31st
     could fall outside a window it belonged in.
   - **How it was caught:** the fast and slow scorers disagreed in 54 of 72 variants: every
     variant with the 6/18-month false-alarm window or with publication lags.
   - **Effect on published results:** none. With 12- and 24-month offsets no event hit the
     boundary, and every History v1 number is unchanged.
   - Bounds now use month arithmetic (`history.mshift`), with a test.

## Choices not built

The audit chat's set includes "operating income excluding disclosed one-off charges over $1B" for
returns. It is not built: it needs a sourced list of charges, which the project doesn't have (dated
reason in `DECISIONS.md`, 9 Dec). The returns rows therefore cover 12 of the 24 specified variants.
The X3 measurement choices (prior-year base, constant currency) also need prior-year revenue readings
that aren't recorded yet.

## What to do with this

- Headlines outside the middle half say so (README and handoff updated).
- The January likelihood ratios use these robustness shares.
  - **H2 and M2** get full weight.
  - **H3** gets little, unless History v2 (R008) strengthens it.
  - **E2's** trip would be weak evidence by construction.
