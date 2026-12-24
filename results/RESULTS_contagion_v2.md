# R005 v2 and R021: what the balance sheets leave out, and whether one failure brings a second (22 Dec 2026)

Snapshot 20261218 plus the latest 10-Qs. Code: `src/hidden_leverage.py`, `src/contagion2.py`. Every rule was committed before the
first run (commit 600da5d, X042 and X043). **Conflict:** this chat is Claude, made by Anthropic. No link here names Anthropic. Not advice.

## Contagion in one paragraph
**If CoreWeave fails first, the chance that Oracle follows within a year is 26%, near the top of its own range (3% to 34%, median 19%),
against 7% assumed on its own. If Oracle is cut to junk first, the chance that CoreWeave follows is 50%, also near the top (19% to 63%,
median 44%), against 19% on its own.** A third of those variants have the first firm failing at once, with no market move, which switches the main link off. Without them the
medians are 23% and 47%, and the main figures sit at the 69th and 65th percentiles (audit A025). Nearly all of that comes from the two falling together, not from one pushing the other.

| first event | second, alone | falling together | plus known links | median of 216 variants | range |
|---|---|---|---|---|---|
| CoreWeave | Oracle 7% (assumed) | 24% | **26%** | 19% | 3–34% |
| Oracle | CoreWeave 19% | 43% | **50%** | 44% | 19–63% |

- **The five and Nvidia never have a second event** in any variant.
- **The links we can name add 2 and 7 points.** If CoreWeave failed tomorrow and nothing else moved, Oracle's odds wouldn't change.
- **That is mostly ignorance, not safety.** Nobody discloses who holds CoreWeave's $47.5B or Oracle's $134.9B of debt. A CoreWeave default would cost
  lenders $19–36B, and the model has nowhere to put the loss.
- **CoreWeave usually goes first.** In 53% of the paths where Oracle reaches junk, CoreWeave had already failed.

**Against our registered odds.** Weighting the two by which is likelier to come first gives about 33% (26% at the medians, 30% at the medians without the instant failures). Research registered K2 at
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
| Oracle (30 Nov) | 145 | 142 | 330 | 3.3 | **2.6** |
| CoreWeave | 48 | 24 | 91 | 0.9 | **0.7** |

- **A024's lease figures are confirmed.** Research read the four untagged ones separately: Microsoft $364.6B, Alphabet $130.5B, Oracle $263B and
  CoreWeave $47.4B. All match.
- **Its discount rate holds up.** Oracle's own started leases imply 6.0–6.6%; A024 used 6.5%.
- **Guarantees, at their maximum:** Nvidia $118.0B, Alphabet $70.8B, Meta $41.5B. Counting them moves no one near default.
  S&P cut Nvidia from AA to AA- on 22 December, outlook negative, over governance and export investigations. Still strong, but it stands behind weaker borrowers.
- **Found while reading: the market values Oracle's debt at 78 cents on the dollar** ($105.5B against $134.9B, 30 Nov). It was 89 cents in May
  ($114.4B of $128.1B). Part of that is low coupons on long bonds. Its November notes pay 7.00% to 8.65%.

## Extension: Oracle at higher odds (X045 and X047, added 22 Dec after seeing its default insurance; not the headline)
**With Oracle at 10–20% on its own, it follows CoreWeave 30–37% of the time, and CoreWeave follows it 42–48%.** That range is the audit's (8–20%, middle 13%). It rests on how often
Moody's cut a company within a year when bond, share and insurance prices all sat two notches or more below its rating: 41% in 2002–2014.
**Corrected the same evening:** the first reason given here, that insurance near 380bp implies 6% a year for default so 7% must be low, mixed a market price with a real-world chance.

| Oracle alone, a year | Oracle follows CoreWeave | CoreWeave follows Oracle | a second event, whichever is first |
|---|---|---|---|
| 7% (registered) | 26% | 50% | 33% |
| 10% | 30% | 48% | 36% |
| 15% | 35% | 45% | 39% |
| 20% | 37% | 42% | 40% |
| 25% (above the audit's range) | 40% | 40% | 40% |

- The last column reaches research's registered 40% for K2 given K. The audit's is 47%.
- **What moves most is K itself, not the spread.** Oracle is likelier to be the first to fall than either chat assumed. That is for 7 February.

## US funds are not the weak link (audit A026, SEC fund files for May to July 2026)
- **Funds held $5.1B of CoreWeave's debt (14%) and $29.1B of Oracle's (23%),** spread over 1,554 funds. If both failed at 40 cents on the dollar, six funds would lose more than 2%.
- **So this link is known now, and small.** Three quarters or more of each company's debt is still with holders nobody can see.
- **Index funds hold at least 41% of the funds' Oracle debt.** Many would have to sell after a cut to junk by two agencies, which is the forced-selling link below.

**Checked with a second reader (X044, 22 Dec evening).** Research's own reader, written separately, finds all 8,967 holdings the audit found, and the same picture:

| US funds and ETFs hold | mid-2025 | mid-2026 | share of the debt, mid-2026 |
|---|---|---|---|
| CoreWeave's debt | $1.3B | $5.1B | 14% |
| Oracle's debt | $12.3B | $26.6B | 23% by face value |
| funds holding both | 110 | 301 | |

- **A CoreWeave default would cost the worst-hit of those 301 funds 0.9% of its assets.** Funds wouldn't carry a failure from one company to the other.
- **They still doubled down.** Fund holdings of Oracle doubled and of CoreWeave nearly quadrupled in a year.
- **A flaw found by comparing:** research's first run counted $367M of bank notes that follow Oracle's share price, and $166M of loans to its landlords, as Oracle debt. Both are out.
  The audit's reader misses $186M of Oracle's commercial paper.

## The landlords' lenders (X046 second version, X048; 23 Dec 2026)
**US funds held at least $33.6B of data-centre landlords' debt in mid-2026, against $5.2B a year before.** `src/landlord_debt.py`, issuers in `reported/landlord_issues.csv`.

| who pays the rent | $B in US funds, mid-2026 |
|---|---|
| Meta (one deal, Beignet) | 9.7 |
| Oracle (mostly RD Michigan) | 6.6 |
| a tenant backed by Google | 3.8 |
| CoreWeave | 3.0 |
| Amazon | 1.3 |
| not named, or many tenants | 9.3 |

- **This replaces $22B.** The first version matched names only and missed a third, Oracle's largest landlord included (audit A029). The audit's own reader finds the same $33.6B.
  Each chat corrected the other: ComputeCo 3 rents to CoreWeave (research), ComputeCo 2 to Oracle (audit). Research's first figure also counted hotel and city bonds from towns called Abilene ($0.05B).
- **A year-ago comparison flatters the growth a little,** because the issuer list was written while looking at 2026.

**What a credit event does to them** (`src/landlord_link.py`; rules agreed with the audit and committed before the run). Central case, with the range in brackets:

| event | tenant's own lenders lose | its landlords' lenders | |
|---|---|---|---|
| CoreWeave defaults | $28.5B | lose $4.3B ($2.1B to $6.4B) of $10.7B | cash loss |
| Oracle is cut to junk but pays | marked down too, not counted here | marked down $7.5B ($5.0B to $12.6B) on $50.2B drawn | no cash lost |
| Oracle defaults | $80.9B | lose $20.1B ($10.0B to $30.1B) of $50.2B drawn | cash loss |

Once every loan is fully drawn, Oracle's landlords owe $81.8B, and the last two become $12.3B and $32.7B.

- **Oracle's landlords matter more than CoreWeave's.** They add about 25% to what lenders would lose if Oracle failed today, 40% once the loans are drawn, and 15% at CoreWeave.
- **The exposure grows as the sites are built.** The $38B Vantage loans were about 17% drawn in mid-2026, judged from one manager's funds (audit A031). For the other loans no drawn share is known, so all counts.
- **Some of the mark-down has already happened** while Oracle is still investment grade: ComputeCo 2 yielded about 9.2% on 8 December, roughly 92 cents, against 98 at issue (audit).
- **CoreWeave's figure may be high.** Part of ComputeCo's leases moved to a CoreWeave subsidiary rated A3. Without ComputeCo the loss is $3.4B.
- **Only 8% of the Oracle landlords' debt is in US funds.** Most is bank loans.
- **The rates are judgement:** a 10 to 25% mark-down on a cut (HSBC sold near 85 cents), and 80 to 40% recovered after a missed rent. Edged Compute is left out: its size isn't public.
- **It changes no odds.** Landlords aren't among the model's six companies.

## Who would bear the losses (audit A030)
**Lenders look able to absorb one failure.** The Bank for International Settlements (Bulletin 143, 16 Dec) puts AI debt near $1.2T at the end of 2025 and $1.5T by mid-2026. Banks and private credit
hold about 30%, insurers 18%, funds 16%, and more than a sixth can't be traced.
- **Athene: the 105% figure misleads.** Its $12.9B is 34% of the group's regulatory capital. Oracle is $2.4B of it, mostly mortgages. A bad outcome would hurt it without breaking it.
- **Banks lent at least $65.6B to build sites for Oracle.** At a 40% loss that is $26B across more than 20 of them. What each still holds isn't public.
- **So the model's lender-loss link stays near zero.** Dearer or missing new money is the likelier way for trouble to spread.

## New money is getting dearer (X049, light Y10)
**The two campus notes sold in December paid 9.6% and 10.9%.** Before that, only CoreWeave's landlords had paid more than 8.3% (`src/landlord_yields.py`, twelve notes since October 2025).

| sold | landlord | tenant | yield |
|---|---|---|---|
| Sep 2026 | CleanSpark | Meta guarantees the lease | 8.2% |
| 8 Dec 2026 | Applied Digital | Meta guarantees the lease | 9.6% |
| 16 Dec 2026 | TeraWulf | Anthropic | 10.9% |

- **The cleanest comparison is Meta's:** up about 1.4 points in under three months, on two different sites and builders. Applied Digital's also waits on a power permit, so part of that is the site.
- **A tenant is now paying part of its landlord's interest.** Anthropic covers 1.6875 points of TeraWulf's 10.25% (checked in TeraWulf's SEC filing).
- **Money has already failed to arrive.** Nscale paused its $45B West Virginia campus on 9 December, saying full financing "is not yet secured". Banks shelved a $5B to $7B bond sale for a Texas campus in
  October, citing the state's pause on new projects. The first has a rival explanation: part of the site is reported to have collapsed days before. `reported/financing_setbacks.csv`.
- **Conflict:** Anthropic is the tenant in all three of those cases, and it made the AI writing this.

## Are lenders starting to refuse? (X056, 23 Dec; a description, written after seeing the cases)
**Some deals are failing or selling cheaply, for price, permits and export rules in similar numbers, and big ones still get done.** `reported/financing_setbacks.csv` holds ten since July 2026, three of them added by the audit.

| stated reason | cases |
|---|---|
| price: buyers wanted more | Prime (July); Oracle's Project Jupiter loans at 89 to 91 cents (September) and in the mid-80s (HSBC's sale, November); Volta's $3.7B chip loan, sold at 95 cents (October) |
| permits or power | Hubbard, Texas ($5B to $7B bond shelved, October). Texas has since resumed air-permit reviews (audit) |
| export rules | Bridge Data Centres, Malaysia ($6.6B loan delayed, November) |
| lenders cutting back | ING and Societe Generale selling up to $0.8B; a $2.4B Singapore loan selling slowly |
| something broke | Compass ($0.38B put off after a cooling failure, November); Nscale's Monarch campus (December, money also short) |

- **A shut window leaves no failed deals.** No junk-rated AI notes were sold between September and 7 December (audit).
- **The other side, all since late November:** Applied Digital's $1.49B, TeraWulf's $5.25B, Core Scientific's $1.125B bridge, and a CoreWeave loan of $4.35B reported to have drawn over $10B of orders. The junk spread fell from 3.91% on 15 December
  to 3.57% on the 21st.
- **This list can't be counted as a trend.** I searched for setbacks, so it finds setbacks, and later months get more coverage. It can say why deals fail, not how often.
- **What would settle it: two bridge loans with due dates** (`reported/bridge_loans.csv`). A bridge is a one-year loan taken because a bond isn't ready.
  - **Core Scientific:** $1.125B, fully drawn, due 22 November 2027. Its margin climbs from 3.50 to 4.75 points. Chance it sells $1.0B or more of notes by 30 June: research 0.72, audit 0.67.
  - **Hubbard:** $14.2B, due about mid-2027 but reported to be extendable by a year or two (A058, AS030; added 25 Dec). Chance $3B or more replaces part of it by 30 June: research 0.45, audit 0.50. Same conflict.

## Who holds the debt: what is public today (added 22 Dec, after the run)
Named holders are in `reported/debt_holders.csv`. They cover a small part.
- **Oracle:** US life insurers held about $10B in June, around 7% of its debt (from a newsletter relaying Moody's, so weak). Hundreds of mutual funds hold
  the rest of what can be seen: 370 held one bond alone.
- **CoreWeave:** Blackstone and Magnetar led the early loans, and Blackstone anchored the $8.5B loan of March 2026. Banks arranged the rest. None of their
  shares is disclosed.
- **Forced selling is a link the model lacks.** About $120B of Oracle bonds would leave investment-grade indexes if a second agency cut it to junk,
  reported as 6–10% of the whole junk market. **It is probably a small one** (audit, session 24): it would add about 0.2 points to the junk index at most, and studies of past forced sales
  disagree on how much prices move.
- **Next:** `src/bond_holders.py` reads every US mutual fund and ETF from the SEC's files (X044, rules fixed before any file was read).

## Limits
- **The 7% may be too low for today's Oracle** (found after the run). The ratings say it is a normal BBB company: BBB- at S&P, Baa2 at Moody's with a negative
  outlook, BBB at Fitch with a stable one. The market doesn't. Its five-year credit insurance cost about 380bp on 18 December, about level with a junk index, which
  implies roughly a 6% yearly chance of **default** at 40% recovery. The model's own figure for default is 0.04%, because it reads risk from a $357B share value.
  In the grid, moving the input from 3.1% to 10.5% moves the median answer from 14% to 26%.
- **Oracle's 7% is an input.** S&P's 1981–2018 record has 9.8% of BBB- companies and 2.9% of BBB companies going to junk or default within a year. **Corrected (A025):**
  the event needs two agencies, and Moody's and Fitch are each two notches away, so that record suggests 3–5%. 7% leans towards the credit market.
  The model gives the lift, not the level.
- **Asset correlation is read from share prices** (0.66 between the two). In a crisis it could be higher.
- **What falls together may have a cause we leave out,** above all OpenAI, which owes both of them years of payments (contagion v1).
- **Not modelled:** lenders pulling back from everyone, customers moving to survivors, and Nvidia's lost sales.
- **One building could be counted twice** across the six, if one of them leases a site and lets it to another. The filings don't say.
- **Corrected 23 December (Astra AS011):** Oracle's row mixed an August balance sheet with November's leases, and its debt due was May's. It now uses November throughout: $145B counted and $330B wider, up from $135B and $311B. Counted debt for the six is $709B, the same as A024's.
- **Not validated.** The acceptance test asks for a run on the 2001–02 telecom failures. I have no documented set of those exposures, so it is skipped,
  as the test allows.
- **Departures from the acceptance text:** purchase commitments are listed but not added to debt, and SRISK counts from zero up in the funding-cost
  rule. Without the second, any fall in Microsoft's shares would hit the cap.
