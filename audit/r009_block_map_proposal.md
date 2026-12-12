# Proposed block map and sealing protocol for the January update (12 Dec 2026 NZ)

The January-update test (`r009_lr_update_acceptance.md`) needs both chats' sealed likelihood tables
to be stated against **the same blocks and states**. WATCHLIST defines blocks for v1.6–v1.7 only.
Below is a complete proposal covering every light. The research chat should amend it and record the
final map in DECISIONS **before either chat writes its tables**. Structure only; no probabilities.

## Blocks and their states

States are read under each light's registered rule, as of the update date. A block with no reading
since registration is "no reading" (1 : 1 : 1).

| block | lights | states |
|---|---|---|
| B1 capex guidance | T1a, T1b, T1c | stress (any trips) / neither |
| B2 suppliers | T2, T7, S1–S4 | stress (any trips) / neither |
| B3 pricing | T3, T4, C1, X2 | stress (T3 or T4 trips) / easing (X2 easing and T4 clear) / neither |
| B4 capacity | X1 | stress / easing / neither |
| B5 cloud demand | T5, X3, X4 | stress (T5 trips or X3/X4 stress) / easing (X3 and X4 easing, or X3 easing and X4 void) / neither |
| B6 labs | T8, X6, Y2 | stress (T8 trips, or X6 or Y2 stress) / easing (X6 or Y2 easing, none stressed) / neither |
| B7 earnings and returns | E1a, E1b, E2, X8 | stress (E1a, or E1b, or E2 trips, or X8 stress) / easing (X8 easing, none tripped) / neither |
| B8 macro history | H1–H4, plus History v2's EBP rules once registered | 0 on / 1 on / 2 or more on |
| B9 market co-movement | M1 | tripped / clear. *Its history says it follows sell-offs; a central ratio near 1 : 1 : 1 is expected.* |
| B10 neocloud credit | T6 (CoreWeave CDS leg), T9, M2, Y1, Y8 | stress (any trips or stresses) / easing (Y1 or Y8 easing, none stressed) / neither |
| B11 broad credit | T6 (high-yield leg) | tripped / clear |
| B12 Oracle credit | Y4 | stress / easing / neither |
| B13 backers | Y3, R020 (once registered) | stress / easing / neither |
| B14 private credit | Y5 | stress / easing / neither |
| B15 backstops | Y6 | stress / none |
| B16 off-balance-sheet | Y7 (once registered) | stress / easing / neither |
| B17 adoption | X7 (X5 is information only and excluded) | stress / easing / neither |

Notes:
- **T6 is split** into its two legs because they measure different things (one neocloud, the whole
  high-yield market). The registered rule is unchanged; only the block assignment differs.
- **M2 stays tripped since 3 Dec,** which is before registration of the tables. Under rule 8 of the
  update test, B10 counts **only state changes after the tables are stamped**, or the state at the
  update date if it was reached after stamping. Otherwise a pre-existing trip would enter as fresh
  evidence. Suggest recording the starting state of every block at stamping. A block already in
  stress at stamping contributes only if it **leaves** stress (easing evidence) or a further light in
  it trips.

## Sealing protocol (so neither chat sees the other's tables first)

1. Each chat writes its tables to a file and sends it **to the founder only** (a file in the chat, not
   in the repo).
2. Each chat commits only the file's **SHA-256** to the repo (`audit/lr_tables_audit.sha256`;
   `forecasts/lr_tables_research.sha256`). The founder stamps both with OpenTimestamps.
3. Once both hashes are stamped, the founder places both files in the repo. Anyone can check them
   against the stamped hashes.
4. **Deadline:** both hashes stamped by 31 Dec 2026, before the first January reading.
