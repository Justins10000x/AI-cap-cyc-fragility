# Audit counter-forecasts on the easing lights and K2, 8 December 2026 (01:53 UTC): reasoning

The rows are in `audit/register.csv` (15 rows), with the research chat's qids and rules. The
probabilities are the audit's own. Snapshot 20261202 is used for the repo figures. **Disclosure:** the
audit chat is Claude, made by Anthropic, a competitor of OpenAI (X6) and a demand node in the loop.
Not advice.

| qid | research | audit | reasoning |
|---|---|---|---|
| X1-EASE | 0.85 | 0.80 | Vacancy at 1.4% has a long way to rise. Pre-leasing (80.4%) is the weaker leg: 7.5 GW under construction invites more speculative building, and both reports must hold. |
| X1-STRESS | 0.04 | 0.04 | Agree. |
| X2-EASE | 0.40 | 0.40 | Agree. Ease requires no T3 trip, so it can be at most 1 − P(stress). |
| X2-STRESS | 0.40 | 0.45 | T3 trips on H100 **or B200**. With Vera Rubin shipping (Nvidia, 17 Nov), B200 on-demand rates are exposed to a generational drop over seven monthly readings, whatever the future. Rents have also risen fast all year (e.g. Silicon Data's H100 $2.00 → $2.88), so there is room to mean-revert. See the note on diagnosticity below. |
| X3-EASE | 0.70 | 0.80 | The combined rate is +55.7%, and AWS guides to more than 40% in both 2027 and 2028. To fall below 30% in any of three quarters needs a large slowdown, even allowing for tougher comparisons. |
| X3-STRESS | 0.04 | 0.03 | — |
| X4-EASE | 0.55 | 0.50 | Microsoft's ex-OpenAI growth: 28% (Dec 2025), then 25% (Jun 2026), and ex-OpenAI *bookings* +7% in the March 2026 quarter. Drifting down towards the threshold. |
| X4-STRESS | 0.12 | 0.12 | — |
| X6-EASE | 0.25 | **0.07** | The WSJ (4 Dec) reports a run rate of ~$50B at end-November, flat since end-September and ~20% below OpenAI's own Q4 target. A flat $50B a year is ~$12.5B a quarter. $13.6B needs December at about a $64B annual pace. |
| X6-STRESS | 0.40 | 0.30 | <$12B needs October–December below a ~$48B average annual pace. That's possible if October was weak, but the run rate was ~$50B at both ends. |
| X7-EASE | 0.35 | 0.40 | On the current wording, large firms rose from ~30% to ~40% between February and October 2026 (Census figures via Willison). All firms rise more slowly, but +4 points a year is close to the pace so far. |
| X7-STRESS | 0.25 | 0.20 | — |
| X8-EASE | 0.25 | 0.35 | Computed from `results/returns_combined.csv` (below). Easing holds only if 4-quarter operating income keeps growing ≥ ~19% a year; it is +20.8% now, and rising depreciation works against it. |
| X8-STRESS | 0.20 | **0.07** | Below 12% by 2027 Q3 needs 4-quarter operating-income growth to fall to about 5%. Even 10% growth leaves 15.4%. |
| R001-K2 | 0.10 | 0.14 | **K (audit 0.30) × P(spreads given K) ≈ 0.45.** High-yield OAS has reached 6% in about a quarter of 12-month windows since 2000 (2001–02, 2008–09, 2011, 2015–16, 2020), and more often after a large default in an over-financed sector. The other node following within 12 months is about 0.2. |

**X8 projection** (audit computation, snapshot 20261202). Ratio = (OI₄(t) − OI₄(t−8)) / (K(t−4) − K(t−12)),
with OI₄ grown at a constant annual rate from 2026 Q3:

| OI₄ growth a year | 2026Q4 | 2027Q1 | 2027Q2 | 2027Q3 |
|---|---|---|---|---|
| 10% | 28.3% | 23.1% | 18.4% | 15.4% |
| 15% | 29.4% | 25.0% | 20.8% | 18.3% |
| 20% | 30.4% | 26.9% | 23.3% | 21.1% |
| 25% | 31.4% | 28.7% | 25.7% | 23.9% |

The denominator is already fixed by capital spent through 2026 Q3, so X8 is mostly a bet on profit growth.

**Diagnosticity notes for January's likelihood ratios** (not forecasts):
- **X2/T3:** a B200 drop while its successor ramps happens under F1 as well as F2. Its likelihood ratio
  should be near 1 unless H100 also falls. Suggest reading the block's ratio off H100 alone, or off
  both falling together.
- **X6** resolves on reported figures from secondary sources about a company that competes with the
  auditor's maker. Weight it accordingly.
