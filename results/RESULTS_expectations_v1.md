# What prices need: implied growth since 2015 (R025, v1)

22 December 2026. Closes of 16 December 2026, snapshot 20261218. Code: `src/expectations.py`. Experiment X039.
Built to the audit's R025 test; the audit's prototype came first. Not a forecast, a valuation call or advice.

**Corrected the same day (audit A021).** The first version's headline said the five's prices "need less growth
than usual, not more". That is withdrawn: it depends on valuing every past year at today's 9%.

**What stands: the prices of 16 December need about 12 years of operating profit growing 15% a year at the five,
and about 4 at Nvidia, at a 9% cost of capital.** Whether 12 is low for the five depends on the discount rate:

| history valued at (today at 9%) | median years needed | quarter ends at or above today's 11.9 |
|---|---|---|
| 9.0% | 16.2 | 93% of 41 |
| 8.0% | 12.8 | 73% |
| 7.5% | 11.3 | 37% |
| 7.0% | 9.9 | 7% |

A history rate about 1.2 points lower makes today ordinary, and 2 points lower makes it expensive. Interest rates
were lower for much of that period. The next version adds a rate that moves with the 10-year Treasury yield plus 5
points, a premium fixed before the yields were read (X040); it waits for the next download.

All the history columns below use a constant 9%.

| | years of 15% growth needed | median since 2015 | quarter ends at or above today | if operating income were 20% lower | trailing growth |
|---|---|---|---|---|---|
| the five | **11.9** | 16.2 | 93% of 41 | 15.5 | +21% |
| Microsoft | 10.2 | 14.0 | 89% of 47 | 13.7 | +20% |
| Alphabet | 11.0 | 13.7 | 80% of 41 | 14.5 | +27% |
| Amazon | 15.6 | 31.9 | all 47 | 19.3 | +37% |
| Meta | 12.4 | 13.6 | 62% of 47 | 16.0 | −3% |
| Oracle | 8.8 | 7.7 | 47% of 47 | 12.2 | +39% |
| Nvidia | **3.8** | 23.9 | 96% of 47 | 7.0 | +117% |

CoreWeave has no reading: its operating income is about zero.

## What it means for the three hypotheses
- **It doesn't separate them.** The comparison with history turns on the discount rate, so it is no evidence for or
  against a bust that starts in valuations.
- **It isn't evidence for an earnings trigger either.** At 20% lower profit the five need 15.5 years, still under the
  9% median.
- **The profits themselves are flattered.** Depreciation is growing 37–129% a year at the five, faster than
  operating income at every one, and it lags the spending (`results/RESULTS_depreciation_v1.md`).
- **Nvidia is priced as a peak-cycle earner:** 3.8 years, against a median of 24 at a constant 9%.

## Checks
- **Against the prototype:** implied growth matches within one point for all six companies that have one. The
  one better tag: Nvidia's cash is $53.5B, not $29.1B, because its debt securities moved to a new tag.
- **Market values:** the price files are dividend-adjusted, so the adjustment was undone from cash dividends
  paid. The result agrees with the public float in each 10-K (Microsoft 94–100%, Alphabet 86–89%, steady).
- **Point in time:** each past date uses only filings public by then. Tests cover this, the splits, and each
  company's debt and cash tags.

## Limits
- **Implied growth has a ceiling.** It can't exceed the 20% return on new capital, so years of 15% growth is
  the main measure.
- **One discount rate (9%) and one tax rate (18%) throughout.** At 8% or 10% the levels shift by several
  points (the grid is in `results/expectations.csv`). The US rate was 35% before 2018, so readings before then
  are too low, which makes today's look less unusual than it is.
- **Survivors.** In every five-year window that had finished, the five together did grow 15% a year or more. That
  is about two independent periods, both ending in the boom, for companies chosen because they won. It is not
  evidence that they will again.
- **Stakes in other companies** ($342B at the five, at carrying value) are in the price but not in operating
  profit. Removing them lowers the five to 11.4 years. **Conflict:** Anthropic, which makes this chat, is among
  them.
- **No light.** A threshold needs its own registration, with probabilities, before it is used.
