# R005 acceptance test: financing-structure census (written 8 Dec 2026, before any build)

R005 measures the F2-vs-F3 boundary in three layers: Minsky classes, systemic capital shortfall
(SRISK) and hidden leverage. This test is audit-authored and written before the build.

## Must pass

| # | requirement |
|---|---|
| 1 | **The node list is fixed before any number is computed.** Rules: every SEC filer that (a) is one of the five or CoreWeave; or (b) discloses in its latest 10-K/10-Q that AI or data-centre infrastructure is its principal business (neoclouds, data-centre developers and REITs, GPU lessors); or (c) is named as a counterparty of 10% or more of revenue or backlog by a node in (a). The list, with the filing line for each, is committed before computation. Nodes are added later only by the same rule, with the date, and **never removed** for being in distress. |
| 2 | **Minsky classes, quarterly, trailing 4 quarters.** Interest = cash interest paid (`InterestPaidNet`, else `InterestPaid`); where neither is tagged, interest expense plus capitalised interest, stated per node. Principal due = current portion of debt (`LongTermDebtCurrent`, else `DebtCurrent`) **plus** current finance-lease liabilities. Operating cash flow as filed. Hedge: OCF ≥ interest + principal due. Speculative: OCF ≥ interest only. Ponzi: OCF < interest. Variant with current operating-lease payments added to fixed charges, reported beside it. Unit tests on three hand-checked node-quarters. |
| 3 | **Headline:** the share of total node debt held by speculative plus Ponzi units, per quarter, with the node count in each class. No node is silently dropped; a missing tag shows as "n/t". |
| 4 | **SRISK** = k·D − (1−k)·E·(1 − LRMES), with k = 8%, D = book debt including leases, E = market equity, and LRMES ≈ 1 − exp(β·ln(1 − 0.40)), β from daily returns against SPY over 252 days. Where NYU V-Lab covers a node, the two agree in sign, and in level within 25% or the gap is explained. |
| 5 | **Hidden leverage, extracted from filing text** in the `filing_notes.py` style: fail loudly if the wording changes. Items: leases signed and not commenced; purchase and capacity obligations; guarantees (maximum exposure); VIE/SPV and joint-venture financing for data centres. Each figure carries its sentence. Each node's totals are reconciled where a table exists. |
| 6 | **Two debt totals per node:** on-balance-sheet, and including (5). Distance to default and SRISK are also reported on the second total, as variants. Registered rules are not changed. |
| 7 | **Snapshot named; trial count logged.** Choice variants (2, 4, 6) are declared in `experiments/log.csv` before running, and later added to R003's choice sets. |
| 8 | **No forecast is inferred** from the census without a registered row. The census feeds Y7 and the F2/F3 likelihood ratios in January only through rules written before the numbers. |
