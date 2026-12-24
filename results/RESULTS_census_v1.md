# Financing census v1: how the loop's borrowers are financed (R005)

> **Update, 12 December 2026 (v1.1, audit finding A013).** The tables below are the original v1.
> - **Interest is now measured one way for every node:** interest expense plus capitalised interest,
>   with cash paid shown beside it. Where no expense tag covers four quarters (Meta), cash paid is
>   used and labelled.
> - **Classes and the headline are unchanged in the latest quarter:** 6.9% of node debt sits in
>   speculative or Ponzi units, all of it CoreWeave's.
> - **CoreWeave's interest is $2.4B a year on this measure,** not $1.7B: $2.1B of expense plus $0.3B
>   capitalised.
> - **New variant: operating cash flow excluding customer prepayments** (increases in deferred revenue).
>   - **CoreWeave is Ponzi on this measure** in six of the last seven quarters, including 2026 Q3.
>   - Its $7.2B of trailing operating cash flow includes **$6.3B of customer prepayments**. Without
>     them, the $0.9B left doesn't cover its $2.4B of interest.
>   - So CoreWeave's ability to service its debt rests on customers paying in advance. Those
>     customers are mainly the large AI buyers.
>   - Oracle's prepayment tag stops in February 2026, so its variant is n/t in the latest quarter.

Data snapshot **20261209**. Script: `src/census.py`. Acceptance test: `audit/r005_acceptance.md`, written
by the audit chat before the build. Nothing here is investment advice.

**Scope of v1.** The census covers the six nodes admitted under rule (a): Microsoft, Alphabet, Amazon,
Meta, Oracle and CoreWeave.
- **The node list** (`reported/census_nodes.csv`) was committed before any number was computed
  (commit 894a951).
- **Eight rule-(b) candidates** are listed: Applied Digital, Equinix, Digital Realty, Core
  Scientific, IREN, Cipher, TeraWulf and Nebius. Each is admitted only once its principal-business
  line is quoted from its latest filing, and nodes are never removed for distress.
- **Rule (c)** adds no new SEC filer yet. CoreWeave's 10%-plus customers are unnamed in its table,
  and OpenAI files nothing with the SEC.
- **Not yet built:** hidden leverage from filing text and the second debt total (acceptance items 5
  and 6), which are v2. Filing text for all of the five is now in the download.

## Minsky classes (latest quarter; trailing four quarters, $B)

| node | quarter | operating cash flow | interest | principal due in 12 months | debt incl. finance leases | class |
|---|---|---|---|---|---|---|
| Microsoft | Sep 2026 | 195.9 | 3.2 (expense; capitalised n/t) | 4.4 (finance-lease current n/t) | 106.5 | hedge |
| Alphabet | Sep 2026 | 179.6 | 4.3 (expense + capitalised) | 2.1 | 129.8 | hedge |
| Amazon | Sep 2026 | 168.3 | 4.5 (expense; capitalised n/t) | 8.7 | 195.4 | hedge |
| Meta | Sep 2026 | 133.1 | 1.5 (cash paid) | 2.7 (finance-lease current n/t) | 83.7 | hedge |
| Oracle | Aug 2026 | 46.9 | 5.1 (expense; capitalised n/t) | 8.4 | 134.5 | hedge |
| **CoreWeave** | Sep 2026 | 7.2 | 1.7 (cash paid) | **11.3** | 48.2 | **speculative** |

Three node-quarters (CoreWeave, Meta, Oracle) were checked by hand against the raw facts and are
pinned in `tests/test_census.py`. Adding current operating-lease liabilities to the fixed charges
(the declared variant) changes no class in the latest quarter.

## The headline: share of the nodes' debt held by speculative or Ponzi units

| quarter | 2024 Q4 | 2025 Q1 | Q2 | Q3 | Q4 | 2026 Q1 | Q2 | Q3 |
|---|---|---|---|---|---|---|---|---|
| share | 0.0% | 3.2% | 3.8% | 4.7% | 5.1% | 5.2% | 5.8% | **6.9%** |
| debt counted ($B) | 260 | 271 | 290 | 300 | 428 | 487 | 613 | **698** |
| speculative or Ponzi | — | CoreWeave | CoreWeave | CoreWeave | CoreWeave | CoreWeave | CoreWeave | CoreWeave |

- **The rising share is all CoreWeave.** Its operating cash flow ($7.2B) covers its interest
  ($1.7B) but not the $10.9B of principal due within a year (corrected 24 Dec 2026, was $11.3B), so it must refinance to stay current.
  Its debt went from $8B to $48B in seven quarters.
- **No node is Ponzi.** Every node's cash flow still covers its interest.
- **The bigger story is the level.** The six nodes' debt, including finance leases, rose from about
  $260B to **$698B in seven quarters (2.7 times)**. It is almost all at hedge units, with very
  large operating cash flows:
  - Alphabet $14B → $130B
  - Amazon $69B → $195B
  - Oracle $89B → $135B
  - Meta $30B → $84B
  - CoreWeave $8B → $48B
- **Missing tags:** Meta's total debt isn't tagged in four of the eight quarters (2025 Q1–Q3,
  2026 Q1). In those quarters it is left out of the debt counted, not set to zero. That shows as
  dips in the "debt counted" row.

## SRISK: capital shortfall if the market falls 40% ($B; negative = surplus)

| node | beta vs SPY (252 days) | market equity | debt + leases | expected fall (LRMES) | SRISK |
|---|---|---|---|---|---|
| Microsoft | 0.91 | 3,406 | 134 | 37% | −1,959 |
| Alphabet | 1.26 | 3,538 | 150 | 47% | −1,700 |
| Amazon | 1.25 | 2,760 | 296 | 47% | −1,316 |
| Meta | 1.36 | 1,660 | 84 | 50% | −756 |
| Oracle | 2.35 | 287 | 169 | 70% | −66 |
| **CoreWeave** | 3.71 | 25 | 67 | 85% | **+1.8** |

Prices are at 7 December. **CoreWeave is the only node with a capital shortfall in a 40% market fall.**
Oracle's surplus is thin: with a beta of 2.35 it loses 70% in that scenario, and its debt plus leases
is 59% of its market value.

Not yet done (acceptance item 4): the cross-check against NYU V-Lab, which covers the five. It needs
V-Lab's published figures, which the project hasn't retrieved.

## What it means for F2 against F3

- **On balance sheets, the core is hedge-financed.** Leverage risk on the books is concentrated in one
  node, CoreWeave. This leans toward F2, a contained overbuild.
- **But the core's borrowing has nearly tripled in under two years.** The steelman's claim that the
  build-out's real leverage is off balance sheet (leases not yet started, SPVs, guarantees) is exactly
  what v1 can't see.
- **v2 settles which reading holds:** hidden leverage from filing text, the second debt total, and Y7
  (off-balance-sheet build against operating cash flow).
- **No forecast is inferred here** (acceptance item 8). The census feeds Y7 and the January
  likelihood ratios only through rules written before the numbers.
