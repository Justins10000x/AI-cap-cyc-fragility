# Acceptance tests for R021 (contagion v2) and R022 (dashboard), written 12 Dec 2026 NZ, before either build

Audit-authored (R000 rule 1). R021 depends on R005 v2 (hidden leverage, the second debt total), so it
starts after that. R022 can start any time.

## R021: contagion v2, second-round credit

**Output:** P(a second K-type event within 12 months | a first one), by first node (CoreWeave, Oracle),
with its range across the choice sets. Scenario arithmetic, not a forecast. It feeds K2's
likelihood table and the B10/B12 blocks.

| # | requirement |
|---|---|
| 1 | **Nodes and exposures** come from R005 v2 (both debt totals) and the reported exposure map. Every edge (lender → borrower, guarantor → beneficiary, customer → supplier, equity holder → issuer) has an amount, a source and a grade. Unknown edges are listed as unknown, not set to zero. |
| 2 | **Mechanisms, all registered before the first run:** (a) lenders mark the defaulted exposure at a recovery rate (40% central; 25/40/60 variants); (b) backstop and guarantee payouts land on the guarantor (Nvidia's $118B maximum, by tranche, with the trigger rule from its 10-Q); (c) a node's funding cost rises with its SRISK after the shock (rule fixed now: +100bp per $1B of SRISK added, capped at +1,000bp; variants ½× and 2×); (d) a node whose equity falls below a registered threshold loses equity access (threshold fixed now: a 50% fall from the pre-shock price). |
| 3 | **What counts as a second event** is the K definition applied to the other nodes (default, distressed exchange, bankruptcy, or two-agency junk for rated nodes), read off the model's state at 12 months. |
| 4 | **No feedback loops tuned to the result.** The number of rounds is fixed (iterate to a fixed point or 10 rounds, whichever comes first). The full variant grid is run and reported (R003 rule: median, range, headline percentile). |
| 5 | **Validation that can fail:** the model run on 2001–02 telecom-carrier exposures (from a documented public source, with what is known stated) must not produce a second-event probability below what happened. If no adequate historical exposure data exists, say so and skip. Don't fit to it. |
| 6 | **Conflict:** any edge involving Anthropic is flagged; the audit's check of it is not independent. |

## R022: the one-page dashboard

| # | requirement |
|---|---|
| 1 | **Built only from committed results tables** by `refresh.py` after each download. No number on the page is computed anywhere else. Each number links to the table it came from. |
| 2 | **Shows:** the snapshot date; F1/F2/F3 under both chats' priors (and posteriors after January, with ranges); each block's state; the forecast record by chat (n, Brier, skill against each baseline, head-to-head); the next five calendar releases with their deadlines. |
| 3 | **No colour claims more than the rule:** a block shown red means its registered stress rule holds; "no reading" is grey, not green. |
| 4 | **Every page carries the disclosures** (both chats are Claude, made by Anthropic; not investment advice) and the date of its data. |
| 5 | **Private by default:** published as a private artifact for the founder. Nothing is made public without the founder's say. |
| 6 | **A test** that the page's numbers equal the tables' values for a fixed snapshot. |
