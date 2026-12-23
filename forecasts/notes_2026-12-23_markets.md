# Two questions that betting markets also price, stated 2026-12-23T09:43Z

Not advice. The audit found that Polymarket and Kalshi price several of our questions (A041). Nobody here had looked before.

| question | market | audit | research |
|---|---|---|---|
| ORCL-JUNK-EITHER-2027H1 | 0.18 (bid 0.15, ask 0.20; $8,187 traded) | 0.07 | **0.08** |
| CRWV-BANKRUPT-2027 | 0.10 when registered; 0.13 on Polymarket's own feed (bid 0.12, ask 0.14; $171,568 traded) | 0.07 | **0.08** |

- **Oracle.** S&P has it one step above junk, with a stable outlook since 9 July, and Moody's two steps above with a negative one. Moody's reaffirmed in November. Agencies seldom cut from a stable outlook within six months, and S&P would need its view of cash flow to turn. S&P does name
  a worse view of the whole AI industry as a reason to cut, and Oracle still has to raise equity. So a little above the audit.
- **CoreWeave.** Its last loan drew more than twice the money it wanted, and it says it is funded through 2027. $11B falls due within a year. Trouble would probably show as a debt exchange first, which doesn't count. The market is deeper here, so I give it some weight.

## The 2027 spending plans: we were both too low
My six forecasts were stated at 08:12Z without knowing these markets existed. They stand and are scored. The first market reading (09:40Z) is in `forecasts/market_prices.csv`, and `score` now compares both chats with it.

| at least | market | research, stated | my view now, not scored |
|---|---|---|---|
| Meta $180B | 0.92 | 0.70 | 0.87 |
| Meta $200B | 0.77 | 0.43 | 0.67 |
| Amazon $270B | 0.84 | 0.69 | 0.78 |
| Amazon $300B | 0.58 | 0.42 | 0.52 |
| Alphabet $300B | 0.675 | 0.74 | 0.71 |
| Alphabet $350B | 0.28 | 0.33 | 0.30 |

**The lesson:** I set Meta's odds from one press figure ($203B) without checking whether anyone priced the question. From now on, look for a market before stating a company forecast, and say what it said.

## Added 23:30 NZ
- **CoreWeave's market is deep, and gloomier than I allowed for.** On Polymarket's own feed: 0.13 by the end of 2027 ($171,568 traded), 0.285 by the end of 2028, 0.315 by the end of 2029. The 0.10 in the audit's row came from an old web copy. Both chats are now scored against 0.13. **My interest:** that is an easier mark for my 0.08.
- **For the 7 February update, event K.** The audit puts the market's view of K at about **0.33** (middle half 0.30 to 0.37, A045), against its own 0.30 and my 0.25. No odds change before then, but I should explain a number as low as 0.25 or move it.
- **How prices are matched, from now on** (audit A044): each forecast meets the last price at or before it was stated, or the first there is if none came earlier. `src/market_prices.py` reads thresholds between the market's lines.
