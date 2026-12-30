# SpaceX was missing from our map (28 December 2026)

Found by the audit (A063). Code: `src/spacex.py`, inputs `reported/spacex.csv`, read by hand from the September filing and the press. Not advice.
**CONFLICT, twice over:** this chat is Claude, made by Anthropic. Anthropic is SpaceX's largest computing customer, and SpaceX's AI unit competes with it. Astra has been asked to check this.

**SpaceX has become one of the biggest builders of AI data centres, and its plan depends on new money more than Oracle's or Amazon's does. It isn't close to trouble today: it held $90B and owed $39B in September.**

| if new money stopped for a year | spending, $B | share it could pay itself | short by, $B |
|---|---|---|---|
| the rule used for the six: September's quarter x 4 | 78 | 1.03 | 0 |
| its plan for this quarter x 4 | 150 | **0.54** | **70** |
| the same, with cash flow at September's pace | 150 | 0.69 | 47 |
| the plan, if the leased chips (up to $51B) are part of it | 117 | 0.69 | 37 |
| *both of those (added 29 December, audit A066)* | 117 | 0.88 | **14** |
| cash flow at September's pace, and a third of it leaves | 150 | 0.60 | 60 |
| analysts' average for 2027 | 240 | 0.34 | 160 |

For scale, on the first line's measure Oracle and Amazon are each short by $62B and CoreWeave by $38B. (Added 29 December: on their own plans Oracle and Amazon are $5B and $0 short, so SpaceX's gap is the largest of all. `RESULTS_yardsticks_v1.md`.)

- **The audit's $70B is right on its own terms, and near the top of a fair range.** It uses the last four quarters' cash flow, $15.8B. In September's quarter alone SpaceX took in $9.6B, four times the quarter before. At that pace the gap is $47B. **$14B to $70B is a fair statement.** (Until 31 December this said $10B: I had left out the 15% it pays up front for the leased chips. Astra read the contract.) (I first wrote $33B to $70B; the audit pointed out that I had changed one thing at a time.)
- **This quarter it plans to spend $35B to $40B.** In the latest quarter Meta spent $34B, Oracle $31B and Microsoft $39B.
- **With SpaceX at its plan, 21% of the seven's spending depends on new money.** For the six alone it is 17%.
- **The cash lasts about seven months from September at that pace,** keeping a quarter of it back. So it has to raise money, sell more, or slow down by about the end of April.
- **Its income can leave faster than its costs.** One customer was 34.5% of September's sales (the filing; the press names Anthropic). That contract and Google's can be ended on 90 days' notice from early 2027. The rent on its chips runs five years.

## What it changes
- **Events C, K and K2: nothing.** They name their companies and can't be edited. But **a cut or a failure at SpaceX wouldn't show in any of them.** It is on the dashboard as a separate line.
- **A wider credit question should name it** (HYPOTHESES.md allows this). It is far from the 1,000bp line that would bar it: its default insurance was about 195bp in October (audit). Proposed wording is in `handoff/main.md`. Its rating is investment grade, so it would add little to the odds. Its weight is on the spending side.
- **Safe names in `src/outside_k.py`:** SpaceX is out. Nothing moves.

## A correction to the audit's base rate
Its question asks whether SpaceX borrows $25B or more of new debt in the first half of 2027. The base rate counted 2026's first half as a yes. That money repaid older debt (a $20B loan for what X and xAI owed, then $25B of bonds to repay the loan), and the question's own rule leaves such debt out. So it is 1 of 2, 0.50, not 2 of 2, 0.75. I registered **0.62** against the audit's 0.72 (`forecasts/notes_2026-12-28_spacex.md`).

## Weak points
- Two of the four quarters' cash flows are press copies of filed figures. SpaceX's own data came on 28 December: it holds the September quarter alone, and that matches exactly.
- Nobody outside knows whether the plan includes the leased chips. Both cases are shown.
- Not counted above: $9.3B of cash due for radio spectrum in 2027 (audit A071). And more than half of the $37.8B it can't cancel is spectrum, not chips, so it is freer to slow its AI spending than that figure suggests.
- One quarter's cash flow may hold early payments from customers. Over nine months those were $4.9B, or $2.0B after unpaid bills.
