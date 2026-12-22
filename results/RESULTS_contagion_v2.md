# R005 v2 and R021: what the balance sheets leave out, and whether one failure brings a second (22 Dec 2026)

Snapshot 20261218 plus the latest 10-Qs. Code: `src/hidden_leverage.py`, `src/contagion2.py`. Every rule was committed before the
first run (commit 600da5d, X042 and X043). **Conflict:** this chat is Claude, made by Anthropic. No link here names Anthropic. Not advice.

## Contagion in one paragraph
**If CoreWeave fails first, the chance that Oracle follows within a year is 26%, near the top of its own range (3% to 34%, median 19%),
against 7% assumed on its own. If Oracle is cut to junk first, the chance that CoreWeave follows is 50%, also near the top (19% to 63%,
median 44%), against 19% on its own.** Nearly all of that comes from the two falling together, not from one pushing the other.

| first event | second, alone | falling together | plus known links | median of 216 variants | range |
|---|---|---|---|---|---|
| CoreWeave | Oracle 7% (assumed) | 24% | **26%** | 19% | 3–34% |
| Oracle | CoreWeave 19% | 43% | **50%** | 44% | 19–63% |

- **The five and Nvidia never have a second event** in any variant.
- **The links we can name add 2 and 7 points.** If CoreWeave failed tomorrow and nothing else moved, Oracle's odds wouldn't change.
- **That is mostly ignorance, not safety.** Nobody discloses who holds CoreWeave's $47.5B or Oracle's $134.9B of debt. A CoreWeave default would cost
  lenders $19–36B, and the model has nowhere to put the loss.
- **CoreWeave usually goes first.** In 53% of the paths where Oracle reaches junk, CoreWeave had already failed.

**Against our registered odds.** Weighting the two by which is likelier to come first gives about 33% (26% at the medians). Research registered K2 at
40% of K, and the audit 47%. Theirs also counts a high-yield spread of 6%, and channels missing here. **No probability changes:** the next update is
7 February, and this is scenario arithmetic.

## Hidden leverage
**The six owe about $1.7 trillion on a wider count, 2.4 times the $0.7 trillion the census counts.** The wider count adds operating leases and today's value
of $1,326B of signed leases that haven't started ($772B; $582B to $938B on other terms).

| $B | counted debt | leases not started, today's value | wider total | distance to default: counted | wider |
|---|---|---|---|---|---|
| Microsoft | 106 | 223 | 357 | 11.9 | 8.9 |
| Alphabet | 130 | 82 | 232 | 11.5 | 10.0 |
| Amazon | 195 | 111 | 406 | 10.0 | 8.3 |
| Meta | 84 | 189 | 273 | 8.7 | 6.4 |
| Oracle | 135 | 142 | 311 | 3.3 | **2.6** |
| CoreWeave | 48 | 24 | 91 | 0.9 | **0.7** |

- **A024's lease figures are confirmed.** Research read the four untagged ones separately: Microsoft $364.6B, Alphabet $130.5B, Oracle $263B and
  CoreWeave $47.4B. All match.
- **Its discount rate holds up.** Oracle's own started leases imply 6.0–6.6%; A024 used 6.5%.
- **Guarantees, at their maximum:** Nvidia $118.0B, Alphabet $70.8B, Meta $41.5B. Counting them moves no one near default.
- **Found while reading: the market values Oracle's debt at 78 cents on the dollar** ($105.5B against $134.9B, 30 Nov). It was 89 cents in May
  ($114.4B of $128.1B). Part of that is low coupons on long bonds. Its November notes pay 7.00% to 8.65%.

## Limits
- **Oracle's 7% is an input,** from S&P's 1981–2018 record: 9.8% of BBB- companies and 2.9% of BBB companies went to junk or default within a year.
  The model gives the lift, not the level.
- **Asset correlation is read from share prices** (0.66 between the two). In a crisis it could be higher.
- **What falls together may have a cause we leave out,** above all OpenAI, which owes both of them years of payments (contagion v1).
- **Not modelled:** lenders pulling back from everyone, customers moving to survivors, and Nvidia's lost sales.
- **One building could be counted twice** across the six, if one of them leases a site and lets it to another. The filings don't say.
- **Counted debt here is $698B, against $709B in A024,** because this uses Oracle's August balance sheet, as the published distances to default do.
- **Not validated.** The acceptance test asks for a run on the 2001–02 telecom failures. I have no documented set of those exposures, so it is skipped,
  as the test allows.
- **Departures from the acceptance text:** purchase commitments are listed but not added to debt, and SRISK counts from zero up in the funding-cost
  rule. Without the second, any fall in Microsoft's shares would hit the cap.
