# What prices need: implied growth since 2015 (R025, v1)

22 December 2026. Closes of 16 December 2026, snapshot 20261218. Code: `src/expectations.py`. Experiment X039.
Built to the audit's R025 test; the audit's prototype came first. Not a forecast, a valuation call or advice.

**The five hyperscalers' prices need less growth than usual, not more.** They need about 12 years of operating
profit growing 15% a year. Since 2016 the median quarter end needed 16, and 93% of quarter ends needed at
least today's 12. The lowest readings were in 2022 (10.0 at year end).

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
- **It weighs against a bust that starts in valuations.** Prices rose more slowly than operating profit.
- **It fits the project's thesis, that earnings would be the trigger.** The reading is low because operating
  profit is high. If that profit fell 20%, the five would be back at 15.5 years, close to the median, at
  today's prices.
- **The profits themselves are flattered.** Depreciation is growing 37–129% a year at the five, faster than
  operating income at every one, and it lags the spending (`results/RESULTS_depreciation_v1.md`).
- **Nvidia is priced as a peak-cycle earner:** 3.8 years, against a median of 24.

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
