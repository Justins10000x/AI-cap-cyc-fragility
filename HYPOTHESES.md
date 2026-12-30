# Three futures for the AI capital cycle (registered 7 December 2026)

**The question the project now answers:** by the end of 2028, which of three futures did the AI
build-out take? Each warning light is judged by how well it tells these futures apart. A light that
fires equally in all three tells us nothing, whatever its colour.

The design is the audit chat's (`audit/PROPOSALS.md`, R001, audit-authored). The research chat
refined the rules and states the probabilities below. The futures are labelled F1–F3 because H1–H4
are already watch-list lights. Nothing here is investment advice.

| future | what happens by the end of 2028 | historical shape |
|---|---|---|
| **F1: durable build-out** | neither C nor K | electricity in the 1920s (early phase), cloud in the 2010s |
| **F2: overbuild without a credit crisis** | C, and not K | telecom equipment suppliers 2001, crypto mining 2022 |
| **F3: credit-amplified bust** | K (with or without C) | railways 1840s and 1870s, telecom carriers 2001–02 |

The three are mutually exclusive and cover every outcome.

## The events (rules fixed 7 December 2026; not to be edited)

Horizon: calendar 2027 and 2028, using data released by 31 March 2029.

**C: capex turn.** The five's combined quarterly capex is 20% or more below the same calendar
quarter a year earlier, in any quarter from 2027 Q1 to 2028 Q4.
- The five: Microsoft, Alphabet, Amazon, Meta and Oracle.
- Capex: the tags in `src/hyperscalers.py`.
- Values as first reported in SEC filings. Oracle's fiscal quarters map to calendar quarters by period end, as in `src/watchlist.py`.
- A quarter counts only once all five have filed for it.
- The 20% threshold is borrowed from the roadmap addendum, not chosen here.

**K: credit event.** By 31 December 2028, either of:
1. CoreWeave, Inc. or Oracle Corporation (or a consolidated subsidiary of either) has:
   - a payment default: interest or principal missed and not paid within its grace period;
   - a distressed exchange, as labelled by S&P, Moody's or Fitch; or
   - a bankruptcy or insolvency filing.
2. Oracle's senior unsecured rating is below investment grade at two of S&P, Moody's and Fitch at
   the same time.

K is fixed to these two nodes. Wider credit events (other neoclouds, data-centre developers, the
financing vehicles behind them) are registered later as separate questions, from the R005 census.
A node is never added to a credit question while it is already in distress, defined as a 5-year CDS
or benchmark bond spread above 1,000bp on the day it is added.

**E: equity crash (scored, but outside F1–F3).** SMH closes at least 40% below its highest close
since 7 December 2026 (inclusive), on any trading day through 31 December 2028.
- Closes are adjusted for splits and distributions, as `fetch_data.py` downloads them.
- **Amendment to the audit's draft:** the peak must come on or after the registration date. SMH was
  already 30% below its June 2026 peak on 1 December, so "a peak within the horizon" would have
  resolved partly on data already seen.
- The project doesn't try to time equity tops. E is tracked so that the equity side has a scored
  record too.

## Registered probabilities (research chat, 7 December 2026, before any data in the horizon)

| event | probability |
|---|---|
| C (capex turn) | 25% |
| K (credit event) | 25% |
| C and K both | 12.5% |
| E (SMH falls 40% from a new peak) | 40% |

**Implied futures:** F1 62.5%, F2 12.5%, F3 25%. These rows are in `forecasts/register.csv`
(R001-C, R001-K, R001-CK, R001-E). They are judgement, not model output. Sources: `WATCHLIST.md`,
`results/RESULTS_market_v1.md`, `reported/capex_forecasts.csv`, and the SMH computation below.

**K (25%).**
- **CoreWeave, about 20%.** Its 5-year CDS (1,268bp on 5 Nov) implies about a 35% chance of default
  over two years, at 40% recovery and under market (risk-neutral) pricing. Real-world default rates for
  high-yield credits run well below risk-neutral ones, so 20% is used. Its distance to default was
  0.90 at the November month-end.
- **Oracle cut to junk by two agencies, about 10%.**
- **Combined.** The two are correlated, because both depend on OpenAI paying, so the chance that at
  least one happens is about 25%.

**C (25%).**
- **What it takes.** A quarter 20% below the year before needs a turn starting by about mid-2028.
- **What forecasts expect.** Rising capex: $1.1–1.2T in 2027 and about $1.4T in 2028
  (`reported/capex_forecasts.csv`).
- **Overlap with K.** About half the credit-event paths also bring a capex turn, hence 12.5% for
  both.

**E (40%).**
- **SMH history since 2000.** From a random start date, a 40% fall from a later peak within two
  years happened 22.5% of the time. After two-year gains above 80% (the gain to 1 Dec was 93%), it
  happened 37.5% of the time. That second figure comes from 176 overlapping start dates but only a
  few independent episodes. The computation is logged as X023.
- **Weighted by future.** E has about a 20% chance under F1 and about 70% under F2 or F3. Weighted by
  the futures' probabilities: 0.625 × 0.2 + 0.375 × 0.7 ≈ 39%, rounded to 40%.

**The forecast record so far:** every probability resolved to date was a nowcast
(`SCORECARD.md`). These are the first long-horizon forecasts.

## What comes next (sequence from the audit's design)

1. **Counter-forecasts.** The audit chat registers its own probabilities for C, K, CK and E in
   `audit/register.csv`, to be scored against these (the founder's two-forecaster tournament,
   7 Dec).
2. **January, before the big-four results.**
   - Each block of lights gets a likelihood ratio across F1:F2:F3, registered as a range. The blocks
     are credit, earnings, suppliers, market and demand.
   - Lights that move together count once, as a block.
   - A light whose ratio is near 1:1:1 is reported as uninformative, whatever its colour.
3. **After each data round.**
   - A posterior over F1–F3, shown with its sensitivity to the prior and to the ratio ranges.
   - Only C, K and E are scored. Interim posteriors are records, not forecasts.
4. **Which work tells which futures apart.**
   - F1 against F2 is about end demand: revenue adequacy (R006), demand elasticity (R012).
   - F2 against F3 is about financing structure: the Minsky/SRISK census (R005), market-implied
     expectations (R009).

*Disclosure:* the research chat is Claude, made by Anthropic. Anthropic is one of the AI labs whose
demand and funding bear on which future happens.

## Added 8 December 2026 (NZ): K2, and F3 reported in two parts

The rules above are unchanged.

- **The problem.** K resolves on a single credit event, even a contained one. The audit's strongest
  case for F1 argues that a CoreWeave default on its own would be a failure at the edge, not a
  spreading bust. F3 as registered can't tell the two apart.
- **K2: a credit event that spreads.** K happens, and within 12 months of the first K event either:
  - the other named node (CoreWeave or Oracle) also has a K event; or
  - the ICE BofA US High Yield OAS (FRED `BAMLH0A0HYM2`) is at or above 6.00% at a month-end.

  It is registered as R001-K2 at **10%**. The audit chat proposed it (`audit/forecast_notes_2026-12-07.md`).
  The "second event" part uses the two named nodes, because R005's wider node set isn't fixed yet.
- **Reporting from now on.** F3 is shown in two parts:
  - contained, K without K2: 15%
  - spreading, K2: 10%

  K together with a capex turn (R001-CK, 12.5%) is shown alongside.
- **The audit chat's counter-forecasts** (stated 7 Dec, 02:34 UTC): C 20%, K 30%, both 12%, E 42%,
  which imply F1 62%, F2 8%, F3 30%. The research chat's figures are F1 62.5%, F2 12.5%, F3 25%.
- **The first easing lights** (`WATCHLIST.md` v1.6) are the evidence for F1 against F2. They read
  5 easing, 0 stress and 3 waiting.

## Added 31 December 2026 (NZ): a line beside C

The rules above are unchanged, and so are the odds.

- **The problem** (audit A077). C reads cash paid for property and equipment. From 2027 Amazon can buy up to about $80B of equipment with a supplier's loan, and Oracle up to $15.7B, which their cash spending may never show. Amazon can also pay for some equipment a year late. So C could trip while building goes on, or miss a cut in orders.
- **The line:** *building, however it is paid for* = cash paid + the rise in equipment received but not yet paid for + equipment bought with a supplier's or vendor's loan + new finance leases (`src/building.py`), for the same five companies and quarters.
- **How it is used:** wherever C is reported, this line's growth on the year stands next to it, as "C, confirmed by building", "C on cash only", or "a cut that cash doesn't show yet". It scores nothing and resolves nothing.
- **How to read C** (audit A064): C needs one quarter 20% down, not a year. A flat 2028 would seldom trip it. A 2028 that is more than 10% lower usually would, and not everyone would call that a bust.
