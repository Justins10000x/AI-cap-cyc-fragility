# If new money stopped for a year, who could keep building? (23 Dec 2026)

> **Correction, 29 December: Oracle's and Amazon's shortfalls below ($62B each) rest on the heaviest quarter each has ever had, times four.** On their own plans for the next quarter they are $5B and $0 short; on the year ahead, $31B and $72B. The six's share that depends on new money is 7% to 17%, depending on the measure. `results/RESULTS_yardsticks_v1.md`.

> **Added 28 December: SpaceX, not one of the six (audit A063).** At September's pace it covers a year (1.03). At its plan for this quarter it covers 0.54 to 0.88 and is short by $14B to $70B. Its cushion is 0.29 over the year and 0.20 at the latest pace, against 1.03 and 0.78 for the four giants. `results/RESULTS_spacex_v1.md`.

Snapshot 20261218, latest quarterly filings. Code: `src/closed_window.py`. The rules, the tests and my expectation were committed before the first run (cfc7681, X051).
**Conflict:** this chat is Claude, made by Anthropic, a large customer of Amazon and Alphabet. Not advice.

> **Update, 24 December.** CoreWeave's debt due is now its balance sheet's current debt ($10.57B, was $10.97B). Its own money covered 0.00 of spending in 2026 Q1 and 0.14 in Q2 (was 0.07 and 0.19). It still covers none today.

> **Update, 23 December, afternoon (audit A033). Read this first.** The audit reproduced every input and changed what matters most.
> - **The better headline is the cushion: cash flow after dividends over spending.** For the four giants it was 2.30 at the end of 2023 and is **1.03 over the past year, 0.78 at the latest pace** (`src/cushion.py`; two separate readers
>   agree). The 1.25 below counts cash on hand, and part of that is borrowed. Without the $139B it raised in a year, Alphabet is at 1.28, not 1.78.
> - **One year flatters.** At the latest pace, with nothing growing, the money lasts Oracle six months, CoreWeave under three, Amazon nine, and Alphabet and Meta over five years. Only Microsoft pays its way.
> - **The labs would not run dry at once.** Anthropic's cash covers its signed commitments to the end of 2027 about 2.4 times, and 54% of those to 2030. OpenAI's position is known only from press figures. At most 6% of the six's cash flow rests on new lab money. (Corrected 25 Dec 2026, audit A053 and Astra AS017: this line gave a number of years, which isn't supported.) (Conflict: Anthropic made both chats.)
> - **It is not a warning light,** because it falls in a healthy build-out too. It is on the dashboard as a description.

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
| Oracle (Nov 2024, Nov 2025, Nov 2026) | 1.02 | 0.49 | 0.50 |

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

# Part 2: how big can the 2027 budgets get? (X052, 23 Dec 2026)
`src/window_forward.py`. Rules and expectation committed first (b21e605). All three expectations held.

**The four giants could fund about $1.1 trillion of 2027 spending themselves, a little more than analysts expect. But only by spending most of their cash pile, and they can do that once.**

| $B | last four quarters | analysts, 2027 | ceiling: above it, new money is needed | steady: above it, cash is running down |
|---|---|---|---|---|
| Alphabet | 160 | 357 | 382 (366–399) | 184 |
| **Amazon** | 215 | 319 | **269 (245–293)** | 190 |
| Meta | 104 | 164 | 201 (185–217) | 142 |
| Microsoft | 136 | 189 | 243 (210–275) | 199 |
| **the four** | 615 | 1,029 | **1,095 (1,006–1,185)** | **716 (626–805)** |

The middle case lets operating cash flow grow half as fast as last year. The range is no growth to all of it. Analysts' figures are S&P Global's of 6 September and may include leases for Meta and Microsoft.

- **They are already past the steady line.** The third quarter's pace is $808B a year, above every case. The build-out now runs on savings and borrowing, not on earnings alone.
- **Amazon is the one that must borrow.** At what analysts expect, it needs about $50B of new money in 2027 ($26B to $74B).
- **After 2027 the cushion is gone.** If spending reaches $1.0T, three quarters of the cash pile is used, and 2028 has to be paid from cash flow or lenders. **For the four together, a closed market would bite in 2028 more than in 2027. Amazon is the exception:** it falls short in 2027.
- **Two costs left out, both small** (audit A034): repayments on finance leases, $12B a year, and calendar-year rent. With both, the ceiling is about $1,079B and the steady line about $700B. The room above what analysts expect is
  real but thin.
- **For the January plans:** a total above about $1.1T means the giants themselves need lenders. Below about $0.7T they could pay as they go.
- **Leases barely matter yet:** about $11B of new rent for the six in the twelve months from their last balance sheets, and about $15B in calendar 2027 (audit A034). Then $37B in 2028, $57B in 2029, and $85B a year once all have started.

# Part 3: would this test have worked in 2000? (X053, and the audit's A034)
`src/telecom2000.py`, `reported/telecom_2000.csv`. Fifteen telecom companies fixed in advance. Research found seven. The audit then found seven more and wrote them down before scoring them.

| failed company had the lower cover | research's seven | the audit's seven | all fourteen |
|---|---|---|---|
| as registered (no debt renewed) | 9 of 12 pairs | 4 of 12 | 28 of 49 |
| **maturing debt renewed** | 11 of 12 (added after seeing the first) | **12 of 12 (clean test)** | **45 of 49** |

- **The registered version fails.** On new companies it did worse than a coin. BellSouth, SBC, AT&T and Verizon lived on short-term loans that lenders kept renewing.
- **The renewed-debt version passes its clean test,** with a 3% chance of doing so by luck. **It asks: with old debt renewed but nothing new, how much of the spending can go on?**
- **It is fragile.** Exodus scores 0.53 and Sprint 0.57. Count $414M of long-term investments as Exodus's cash and the clean result falls to 9 of 12 (audit).
- **Today, on that version, against the latest quarter's pace:** Alphabet 1.79, Meta 1.40, Microsoft 1.38, Amazon 0.82, Oracle 0.58, CoreWeave 0.27. The telecoms that failed ran from 0.00 to 0.72, the survivors from 0.57 to 1.22.
- **This ranks who is exposed. It isn't a chance of failure.** It assumes a market that shuts, as 2001's did. Oracle also has $26B of operating profit, and most of those that failed had none. No probability changes.
- **WorldCom's books were false.** Restated, its cover was 0.39, not 0.72.
- **Not found:** Winstar. WorldCom's spending and debt due, and two dividends, are from memory. Both chats knew the outcomes.
