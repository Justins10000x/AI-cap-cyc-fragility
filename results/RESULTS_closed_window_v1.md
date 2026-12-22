# If new money stopped for a year, who could keep building? (23 Dec 2026)

Snapshot 20261218, latest quarterly filings. Code: `src/closed_window.py`. The rules, the tests and my expectation were committed before the first run (cfc7681, X051).
**Conflict:** this chat is Claude, made by Anthropic, a large customer of Amazon and Alphabet. Not advice.

## The answer
**Three of the six could pay for a full year at today's pace from their own money: Alphabet, Meta and Microsoft. Oracle could pay for half, and CoreWeave for none. Amazon is on the line.**
Own money is a year's operating cash flow plus three quarters of cash on hand, less debt due and dividends, with buybacks stopped.

| $B, next year | own money | spending at the latest pace | covered | range over 24 variants | must be raised or cut | raised in the last year, net |
|---|---|---|---|---|---|---|
| Alphabet | 367 | 205 | 1.78 | 1.38–2.72 | 0 | 139 |
| Meta | 187 | 136 | 1.38 | 1.20–2.01 | 0 | 33 |
| Microsoft | 213 | 157 | 1.35 | 1.25–1.94 | 0 | −9 |
| **Amazon** | 247 | 309 | **0.80** | 0.71–1.35 | 62 | 124 |
| **Oracle** | 61 | 123 | **0.50** | 0.43–0.93 | 62 | 67 |
| **CoreWeave** | 0 | 38 | **0.00** | 0.00–0.41 | 38 | 25 |
| all six | | 969 | | | **162 (17%)** | 379 |

- **17% of the six's spending depends on new money.** Over the 24 variants it is 3% to 21%, with a median of 9%, so the central case is near the top.
- **I expected under 10%, and I was wrong.** I hadn't counted on Amazon.
- **Oracle and CoreWeave fall short in all 24 variants.** That is the firm result.
- **Amazon falls short in half of them,** and one quarter decides it. It spent $77B in the third quarter. If a normal year is its last four quarters ($215B), it covers itself 1.02 to 1.35 times.
  Its own plan for 2026, about $220B, says the same.

## The cushion has halved in two years
Covered, central rule, at each quarter-end:

| | Sep 2024 | Sep 2025 | Sep 2026 |
|---|---|---|---|
| Alphabet | 3.24 | 2.23 | 1.78 |
| Microsoft | 2.62 | 2.46 | 1.35 |
| Amazon | 1.92 | 1.41 | 0.80 |
| these three together | 2.47 | 1.92 | 1.23 |
| Oracle (Dec 2024, Nov 2025, Nov 2026) | 1.02 | 0.49 | 0.50 |

- **Own money grew by 66%. Spending grew by 232%.** (The three together, $499B to $827B and $202B to $672B.)
- **They went from paying down outside money to depending on it.** In the year to September 2024 the three repaid $58B more than they raised, on top of dividends and buybacks. In the last year they raised $254B.

## What it means for the thesis
- **A closed market would slow the build-out, not stop it.** The four giants together cover 1.25 times their spending. That fits an overbuild without a credit crisis (F2) better than a bust (F3).
- **The weak edge is where the thesis put it.** Oracle and CoreWeave are 17% of the spending and 62% of what depends on new money.
- **CoreWeave needs 1.5 times what it raised last year; Oracle needs about what it raised.** About $30B of Oracle's came from selling shares in the last six months.
- **Direction matters more than level.** One more year like the last would take the three well below 1. Growth in 2027 budgets, due from late January, is what decides it.

**The price is a smaller problem than the supply, except at the edge** (added after the run). At the 8.65% Oracle paid on its dearest November notes, borrowing $62B adds $5.4B a year of interest, a fifth of its
operating income. For CoreWeave, $38B at 13% adds $4.9B, and it has no operating profit.

## Corrected on the way
- **Oracle's cash runway is about two quarters, not seven.** `RESULTS_runway_v1.md` gave seven on 11 November. The table was refreshed with the November quarter, the text wasn't.
- **Oracle's debt due within a year was read from May** ($7.2B). It is $9.9B. `src/rate_stress.py` now stops if a balance is older than the quarter. Oracle's debt that reprices within a year goes from $73B to $76B.

## Limits
- **A total shutdown for a year is an extreme.** Nothing here says it is likely.
- **Left out, against them:** $1.3T of signed leases that haven't started, supplier commitments, and the landlords, who live on new project loans. So the true need is larger.
- **Left out, in their favour:** long-term investments, undrawn credit lines, and cuts to spending. Oracle expects its cash burn to fall to about $5B by May.
- **Operating cash flow may include customers' prepayments.** For CoreWeave that was $6.3B of $7.2B (Astra AS002). They may not repeat.
- **Oracle's cash flow swings** ($23B, then $6B in the last two quarters), which is why its range is wide.
