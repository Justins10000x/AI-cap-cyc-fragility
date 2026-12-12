# R020 acceptance test: funders of last resort (written 12 Dec 2026 NZ, before the build)

**Question.** Who is writing the cheques that keep the loop funded, and is that changing? If the
marginal funder shifts towards sovereign money and the loop's own members, or rounds start pricing
down, outside capital is retreating. That is an F3 path the credit lights can't see. Audit-authored
(R000 rule 1). **Conflict:** both chats are Claude (Anthropic). Anthropic's own rounds are in scope,
flagged, and the audit's checks of them are labelled not independent.

## Fixed design

1. **Scope.** Every funding event of **$1B or more** into a node, where the nodes are:
   - the AI labs (OpenAI, Anthropic, xAI, Mistral, SSI, Thinking Machines, plus any lab later meeting
     the same $1B threshold);
   - the Y8 neocloud list;
   - the R005 nodes;
   - data-centre SPVs and joint ventures named in their filings.

   Instruments: equity, convertible, debt, SPV/JV equity, vendor financing, prepayments of $1B or more
   disclosed as financing.
2. **Fields per event:** announced date, closed date (if ever), node, instrument, amount, currency,
   pre/post-money valuation (equity), the prior round's post-money, lead and named investors, a
   source per field, a grade, and `announced_only` / `executed`. That last flag is the addendum's
   §4 rule: a headline figure is not a contract.
3. **Investor types**, fixed rules, applied in this order:
   1. **sovereign:** a state-owned fund or government entity (e.g. MGX, PIF, QIA, GIC, Temasek, CIC)
      and its controlled vehicles;
   2. **loop member:** any R005/R007 node (Nvidia, Microsoft, Amazon, Alphabet, Meta, Oracle,
      CoreWeave, AMD, Broadcom) and their controlled vehicles;
   3. **backer conglomerate:** SoftBank Group and its Vision Funds, separated because Y3 watches it;
   4. **financial:** VC, PE, hedge, crossover, private credit, banks;
   5. **public:** IPOs, listed equity and bonds.

   Each investor's type is recorded with the reason. A new investor is typed before its round is
   counted.
4. **When per-investor amounts are unknown,** the stated lead gets 50% and the rest is split equally
   among named participants. This is fixed now, and the allocation is labelled. A variant giving all
   participants equal shares is reported beside it.
5. **Three measures, rolling 6 months, from 9 Dec 2026:**
   - (a) sovereign + loop-member + backer share of new **equity** into labs and neoclouds;
   - (b) the share of priced equity rounds at a lower post-money than the node's previous priced round;
   - (c) the share of announced amounts not executed within 6 months.
6. **A 2024–26 backfill** describes the baseline only. It is labelled as reconstructed after the fact,
   and it never enters a light's status.
7. **The light, registered before the first measure is computed:** easing and stress rules for (a) and
   (b), with probabilities from both chats. The block assignment is fixed as the "backers" block, with
   Y2 and Y3.
8. **Point in time.** An event enters on the date it became public. Later corrections are new rows
   that name the old one, never edits.

## Must pass

| # | requirement |
|---|---|
| 1 | Items 1–8 implemented as written; departures logged in `experiments/log.csv` before running. |
| 2 | **Deduplication:** a round reported by several outlets, or in tranches, is one event (matched on node, instrument and close within 60 days, or explicitly stated tranches). Tested on the OpenAI Feb–Mar 2026 round and the Nov 2026 round. |
| 3 | **Announced vs executed on a known case:** the July 2026 "~$600B" Nvidia–OpenAI headline against the $105B guarantee filed in August is recorded as `announced_only` for the difference. |
| 4 | **Currency:** amounts are converted at the announcement-date rate (FRED daily), fixed. |
| 5 | **Sources and grades** for every field; filings or company statements wherever they exist. A secondary-only event is kept, graded, and shown separately in a filed-or-company-only version of measure (a). |
| 6 | **Snapshot named, trial count logged,** and the block's likelihood table (January update) states how (a) and (b) enter it, before the first computation. |
