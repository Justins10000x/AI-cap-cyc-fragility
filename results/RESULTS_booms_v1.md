# How often does a spending boom end in a 20% cut? (28 December 2026; types of investment added 29 December)

Event C is a 20% cut: the five giants' combined quarterly spending 20% or more below a year earlier, in any quarter of 2027 or 2028. Research has it at 0.25 and the audit at 0.20. Both were judgement. This checks them against history.
Code: `src/booms.py`. Rules committed before part 1 ran, **and before part 2's data had been downloaded** (91b5883, X067 and X068). Not advice. **Conflict:** this chat is Claude, made by Anthropic, whose demand helps decide what happens.

**Part 1: laid over analysts' own forecasts, the giants' usual ups and downs give a chance of 16% to 25%. That is a floor, because their history holds no bust. No odds move before 7 February.**

| how spending grows from here | chance of C | chance of a 10% cut |
|---|---|---|
| as fast as since 2018 | 0.00 | 0.03 |
| analysts: $1.10T in 2027, then +12% in 2028 | **0.16** | 0.47 |
| analysts: $1.10T in 2027, then +6% in 2028 | **0.25** | 0.49 |
| no growth after September 2026 | **0.44** | 0.66 |
| *added later:* newest consensus, $1.08T, then +10% | 0.16 | 0.48 |
| *added later:* swings three quarters as wide, +12% or +6% | 0.00 or 0.16 | 0.25 or 0.38 |

- **It turns on 2028, not 2027.** On analysts' paths C never comes from 2027 alone. It comes when 2028 is like 2019 or 2023, the two flat years on record, after the big jump they expect in 2027.
- **C needs one quarter 20% down, not a year.** (Corrected 29 December, audit A064. I had written that a plateau could easily trip C.) A flat 2028 would seldom trip it: when 2028 lands within 5% of 2027, C happens in 0% to 18% of paths. When 2028 is more than 10% lower, it happens in 62% to 89%. Most of the 0.44 are years that fell. Not everyone would call a year 10% lower a bust.
- **For C to happen in mid-2028, spending must come in 27% to 30% below analysts' path.**
- **One at a time, the giants' booms usually do end in a cut:** in 5 of 8 finished cases, at least one of the next eight quarters was 20% or more down on the year (Microsoft 2013, Alphabet 2018, Meta 2022, Oracle 2015 and 2021; not Meta 2015, Amazon 2020 or Alphabet 2024). Together they have never fallen more than 10%, because they took turns.
- **They no longer take turns as much.** Their yearly growth was unrelated until 2022 (average link -0.02) and moves together since (0.41). (Added later.) That is why the figures above are a floor.
- **What analysts say about 2028:** Goldman Sachs and Morgan Stanley +12%, JPMorgan +10%, Bloomberg Intelligence high single digits. In a Barclays survey of 288 investors (7 to 18 December), 70% expect 2028 spending to fall short of the $1.6T consensus and nearly three in four expect spending to peak by 2028. The report gives no share for an outright fall. (The $1.6T appears to include SpaceX, as the survey's 2027 figure of $1.4T does, so it can't be set beside the five's totals above.)
- **Betting markets:** none prices C. A play-money one gives 65% that the five spend less in some quarter than in the one before, by the end of 2027, which is a much easier bar.

## A fault in my first run
The first run gave 0.38 and 0.25 on analysts' paths. I had centred the swings on an average that included 2026's surge, so the paths fell short of analysts' totals. Corrected before part 2's data arrived, and the paths now average those totals exactly.

## Against my expectation
Growth as in history: under 0.05, right. On analysts' paths I expected 0.05 to 0.15, and with no growth 0.2 to 0.3. Both came out higher.

## How fragile this is
There are only eight yearly patterns to draw from, so the chances move in steps of about an eighth. Swings a little narrower cut 0.16 to zero.

## Part 2: everyone else
The rules changed twice after the audit's checks (A064, A069), both times before the figures they apply to had been opened. The details are in `src/booms.py`.

**Every type of US business investment since 1947: 1 boom in 8 had a 20% cut within the next two years.** Counted from where ours will stand at the end of 2026: a boom that has run nine quarters without a cut.

| | booms | cut within two years |
|---|---|---|
| **after nine boom quarters** | 8 | **0.13** |
| the same, finished windows only (as registered) | 7 | 0.00 |
| from the first boom quarter | 34 | 0.15 |
| the same, since 1985 | 16 | 0.25 |
| any two years at all, boom or not | 3,571 quarters | 0.07 |

- **I expected 0.3 and was wrong.** But eight cases say little: the true rate could be anything from 0 to about a half. Starting the count at 5, 7, 11 or 12 quarters gives 0.14 to 0.20 (audit).
- **Big booms last.** After nine quarters, the first 20% fall came 4, 10, 25, 29, 41 and 87 quarters later, and twice it never came. That fits what this project tries not to do: time the top.
- **The one that broke was the last one:** factory building, mostly chip plants. It grew to 2.5 times in two years by the end of 2023, and fell 20% on the year four quarters after its ninth boom quarter.
- **The dot-com boom isn't in this count.** No type of tech investment grew by half in two years then: computers peaked at 1.44 times and software at 1.47. **US spending on computers is now 2.43 times what it was two years ago.** Only the early 1960s beat that, starting from almost nothing.
- **It is a low guess for C.** A type of investment adds up thousands of companies and is smoothed for the seasons. C is five companies, unsmoothed.

**Every US company since 2009, one at a time and in random groups of five: still to come.** The first download failed. The range for C will be read from these two, on a yearly fall of 10%, which comes up about as often as C does. Expected, before any figure: 0.55 to 0.60 for companies, 0.35 to 0.40 for groups. If that is right, our 0.25 is too low, and my next forecast of C has to say why it stays or move.
