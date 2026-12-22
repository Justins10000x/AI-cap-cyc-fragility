# A024: the obligations the balance sheets leave out (audit, 22 Dec 2026)

First reading for light Y7 and R005 item 5. **Built and read by the audit, so not independently checked.** Figures: `a024_reading.csv`.
Arithmetic: `a024_summary.py`, output in `a024_output.txt`. Cash flow and debt: snapshot 20261218. Not investment advice.

## Result

**The six have signed $1.33 trillion of leases that haven't started. That is 2.3 times a year ago and nearly twice the $709B of debt the census counts.**
None of it is on a balance sheet. All of it is disclosed in the notes.

| $B | a year ago | now | growth | times yearly operating cash flow |
|---|---|---|---|---|
| Microsoft | 106.2 | 364.6 | +243% | 1.9 |
| Meta | 58.1 | 355.7 | +512% | 2.7 |
| Oracle | 248.0 | 263.0 | +6% | **5.1** |
| Amazon | 75.0 | 164.9 | +120% | 1.0 |
| Alphabet | 42.6 | 130.5 | +206% | 0.7 |
| CoreWeave | 39.1 | 47.4 | +21% | **6.6** |
| **all six** | **569.1** | **1,326.2** | **+133%** | 1.8 |

September quarters; Oracle's are November.

- **These are total future payments, not debt.** Spread over 10 to 20 years, they are worth roughly **$0.8T today** ($0.6T to $0.9T on other terms).
  The rates and terms in that estimate are mine. On that basis they about equal the counted debt; they don't double it.
- **Backstops are growing too.** Alphabet's promises to cover other firms' data-centre leases went from $6.5B to $48.0B in a year. Meta guarantees up to
  $41.5B of the value of two data-centre ventures. These are maximum amounts, not expected losses.
- **Purchase commitments are larger still but aren't debt:** Alphabet $802B, Meta $455B, Amazon $254B, Oracle $62B. Microsoft's wasn't found.

## What it means

1. **The growth is at the strongest companies.** Microsoft and Meta account for about 73% of the increase. That is the opposite of a build-out resting on
   its weakest borrowers.
2. **The burden is heaviest at the weakest.** Oracle and CoreWeave owe 5 to 7 years of today's cash flow. Oracle's total barely grew because leases are
   starting: its lease liabilities on the balance sheet went from $24B to $53B.
3. **A slowdown would hurt more than capex shows.** Capex can be cut in a quarter. Signed leases can't. So a turn in demand would leave fixed payments
   behind, which makes the credit future (F3) worse if it comes. It doesn't by itself make it likelier.
4. **The matching debt sits with the landlords:** developers, ventures and private funds that borrow against these leases. This reading shows what the
   tenants owe. It doesn't show who lent, or on what terms.

## Update, 22 Dec, 17:15: confirmed, with a history
- **Research read the four untagged figures separately and all match.** The founder's run of `a024_fetch.py` matches them too.
- **The five by quarter, $B:** 530 (Sep 2025), 675, 821, 1,119, 1,279 (Sep 2026, Oracle Nov). The jump was in the June quarter (+297).
- **It wasn't always rising.** Microsoft's fell from 116 in September 2024 to 93 in June 2025, before nearly quadrupling.
- Five history rows were corrected: older Microsoft and Alphabet wording gives two amounts, and the script had read only the first.

## Limits
- The history has gaps: seven filings don't match the pattern or give two amounts, and are left as errors.
- Read through a page-reading tool. Eight figures match SEC tags exactly and Amazon's table adds to its tagged total. The current lease figures for
  Microsoft, Alphabet, Oracle and CoreWeave have no tag, and are confirmed by two separate readings.
- Definitions differ. Amazon's covers all its leases, not only data centres. CoreWeave's leaves out one lease of up to $16.9B and others it can't
  quantify. Meta's may include its venture leases, so the two aren't added together.

## Y7: a proposal
- **Rule:** the five's leases not commenced, year-on-year growth, against the growth of their trailing four-quarter operating cash flow. Stress: faster in
  four consecutive quarters. Easing: slower in two.
- **It can't be registered as a blind forecast:** leases grew 141% against 30% for cash flow, so its first reading is all but known.
- **Leave B16 at `no_reading` for 7 February.** Both sealed tables give it weight, and a rule written now would be written knowing the answer.
- **Register forward questions instead,** for example whether the total passes $1.6T by the June 2027 quarter, after the history is in.
