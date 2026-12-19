# R027: first scan of six listed BDCs' loan books, reviewed (audit, 20 Dec 2026)

Filings: the latest 10-Q or 10-K of ARCC, OBDC, BXSL, FSK, GBDC and MAIN (quarter or year to 30 Sep 2026),
downloaded by the founder on 20 Dec NZ (`_raw/manifest.json`, with SHA-256s). Scan: `a027_bdc_scan.py`.
Review: by the audit chat, row by row, in `a027_reviewed.csv`. **The review is the audit's, so it isn't
independent.** The research chat or the founder should confirm the classes.

## Result

| | total investments ($B) | core ($M) | share | core + adjacent | undrawn to core names ($M) |
|---|---|---|---|---|---|
| ARCC | 29.5 | 363.3 | 1.23% | 1.70% | none listed |
| OBDC | 16.5 | 104.1 | 0.63% | 0.63% | **142.4** (9.0% of its $1,582.8M undrawn) |
| MAIN | 5.5 | 0 | 0% | 0.75% | |
| BXSL, FSK, GBDC | 36.0 | 0 | 0% | 0% | |
| **six combined** | **87.5** | **467.4** | **0.53%** | **0.74%** | |

Core = data-centre developers and operators, GPU clouds, compute funds. Adjacent = maintenance and service
providers to data centres.

## What it means

1. **Listed BDCs lend little directly to the AI build-out.** About half a percent of $87.5B is core
   exposure. If AI infrastructure is financed by private credit at scale, most of it isn't in these
   books. It sits in private funds, SPVs, project bonds and ABS, for example the Meta-type
   off-balance-sheet campus financings. So **Y5 (BDC discounts) measures private-credit stress in
   general, not AI exposure,** and Y7 (off-balance-sheet) and R024's work matter more than a BDC light.
2. **The new lending tilts toward AI compute.** At OBDC, compute borrowers take 0.6% of the funded book
   but 9.0% of undrawn commitments. That rests on one fund and four names, so it's a direction to watch
   next quarter, not a trend.
3. **Exposure is concentrated in neoclouds.** OBDC holds CoreWeave SPV debt, Nscale debt plus equity
   (Series B marked at 5x cost), a compute fund and a probable compute borrower. ARCC holds subordinated
   (not first-lien) loans to two large data-centre developers.
4. **Limits:**
   - six BDCs only;
   - names and phrases are matched, so a borrower with a neutral name is missed (OBDC says it invests
     "cross-platform" in data-centre assets and GPUs, which may sit in joint ventures this scan can't see);
   - one quarter only.

## Parser corrections made during the review (all tested on fixtures in `tests_fixture/`)
- Footnote markers like "(2)" are skipped in $M-format filings (ARCC, FSK) but read as negative values
  in $000 filings, where "(25)" is a value. The format is detected per filing.
- Where a row ends in "% of net assets", the two numbers before it are the company's cost and fair value
  (ARCC prints the company's totals there). Only those rows count.
- Companies are matched once, by name with footnote markers removed, and the first occurrence is kept.
  That's the current schedule, not the prior period's or the commitments note.
- "AI infrastructure" needs a word boundary. It had matched "FTAI Infrastructure".
