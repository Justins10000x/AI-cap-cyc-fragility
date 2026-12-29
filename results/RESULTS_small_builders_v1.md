# If new money stopped, how far could the smaller builders get? (24 December 2026, second version 25 December)

> **29 December:** TeraWulf's $5.25B of notes closed on 28 December (8-K), so they now count as raised. They pay for a new campus whose cost isn't in the spending below. TeraWulf guarantees that it gets finished, without a stated limit, but not the notes themselves.

Snapshot 20261223-3 and Nebius's 6-Ks of 12 November. Code: `src/small_builders.py`. The first version's rules were committed before its run (fa86ea7, X061).
**Conflict:** this chat is Claude, made by Anthropic, which rents from TeraWulf among others. Not advice.

> **What changed on 25 December (audit A051, Astra AS020; X064).** I counted all restricted cash as money for building. The filings say that of only two-thirds; the rest is held for debt payments or power contracts. I also missed a $630M share sale at IREN, and counted TeraWulf's December notes before they closed. **"About four months" is now "two to four".** Nebius is added.

**Five of the six have two to five months of building paid for. After that they need lenders, shareholders or customers paying ahead. Core Scientific has about nine.**

| $ billion | own money for a year | a year's building at today's pace | covered | months | first version | without customers paying ahead | with money raised since |
|---|---|---|---|---|---|---|---|
| **Nebius** | 11.3 | 29.2 | **0.39** | 5 | | **0.20** | 0.39 |
| **IREN** | 6.4 | 19.3 | **0.33** | 4 | 0.33 | **0.21** | 0.36 |
| Applied Digital (Aug) | 2.3 | 8.3 | **0.28** | 3 | 0.37 | | 0.45 |
| Cipher | 1.8 | 6.2 | **0.28** | 3 | 0.36 | | 0.41 |
| Core Scientific | 1.5 | 2.2 | **0.71** | 9 | 0.87 | | 0.71 |
| TeraWulf | 0.6 | 3.4 | **0.16** | 2 | 0.33 | | 0.16 (1.66 if its notes close on 28 Dec) |
| *Digital Realty* | 0 | 4.6 | *0.00* | 0 | 0.00 | | |
| *Equinix* | 3.2 | 6.2 | *0.51* | 6 | 0.52 | | |

Own money counts restricted cash that is for building, three quarters of free cash and a year's cash flow, less debt due and dividends.

## What it means
- **The three AI clouds need more new money than Oracle or Amazon.** At today's pace CoreWeave, Nebius and IREN spend $86B a year, and $69B of it isn't covered ($67B if CoreWeave's restricted cash is counted too, audit A058). The same test gives $62B each for Oracle and Amazon (`RESULTS_closed_window_v1.md`).
- **Their customers are now a main lender.** Over the past year $11.3B of the three AI clouds' $14.7B of cash flow, 77%, was customers paying before they are served: half of it at CoreWeave, nearly all at IREN and Nebius (AS027; recomputed here). Without it IREN and Nebius have two to three months, not four or five. That money comes with new orders, so it would slow just when lenders do. It is now tracked on four lines: `results/RESULTS_customer_advances_v1.md`.
- **The danger is unfinished buildings, not debt falling due.** Debt due within a year is 11% of TeraWulf's debt, 10% of IREN's and 2% or less elsewhere. If money stopped, orders for chips and buildings would stop well before anyone defaulted. That matches the audit's A050 and Astra's AS014.
- **Nebius can slow down more easily than IREN.** It says it orders servers shortly before they are installed, and only $0.2B of purchases it can't cancel fall due within a year. IREN has $18.9B of chips and construction on order (some can be cancelled for a charge). But Nebius has also signed $13.2B of leases that haven't started. (Corrected 25 Dec: I had set Nebius's $2.7B of long power contracts beside IREN's orders, A058.)
- **A low number isn't a warning by itself.** Digital Realty, a sound old landlord, scores zero, because it pays out its profits and borrows to build. What sets the builders apart is cash flow: the two old landlords earn about 60% of what they spend, the six between -8% and 21%.

## When lenders have to say yes again
| date | who | what |
|---|---|---|
| 31 December 2026 | CoreWeave | its $2.6B loan stops lending |
| 31 December 2026 | IREN | last day to draw on its $2.4B of 9% chip loans |
| early 2027 | Core Scientific | project bonds to replace its bridge loan |
| about mid-2027 | Nexus (Texas; Anthropic's site) | a $14.2B construction loan. **It can be extended,** to about mid-2028 or mid-2029; reports differ. The bond meant to replace it was shelved in October and may be launched in January |
| 16 October 2027 | Nebius | a one-year, $3.5B loan from Citi falls due; it isn't known to be drawn |
| 22 November 2027 | Core Scientific | its $1.1B, 364-day loan falls due |

**$4.6B must be replaced in 2027:** Nebius and Core Scientific (`reported/bridge_loans.csv`). (Corrected 25 Dec, audit A058: I said $18.8B, but Texas can be extended.)

## The first cut blamed on money
**On 5 November IREN cut its plan for the year to June 2027 from $25B-$30B to about $20B.** Its co-CEO said it was "purely and simply financial markets". Of the $15B left to spend it had $9B lined up; $6B still had to be raised.
- It is the mechanism the project is built to catch: money, not demand, stopping the building. IREN says its prices are rising and its orders are up 22% in a quarter.
- **Against reading too much into it:** a week later Nebius raised its plans and CoreWeave raised the bottom of its range. IREN leans on convertible notes and share sales, so a fall in AI shares hits it harder than most.
- **We missed it for seven weeks,** because our records followed only the five giants. `reported/neocloud_plans.csv` now follows the AI clouds, light Y11 watches for the next cuts (`WATCHLIST.md` v1.12), and four questions are registered for February (`forecasts/notes_2026-12-24_neoclouds.md`).

## Against my expectation (first version)
Right: the size (the five spend 4% of what the six giants do), and buildings rather than refinancing. Wrong: I expected the middle builder to cover about half, and it covers 0.28. Without the set-aside cash I expected all five under 0.35, and Core Scientific is at 0.49. Digital Realty is below the range I gave the old landlords.

## Limits
- **The range is wide.** Over 72 variants: Applied Digital 0.19 to 0.87, Cipher 0.00 to 0.92, Core Scientific 0.23 to 1.18, IREN 0.17 to 1.18, Nebius 0.26 to 0.78, TeraWulf 0.00 to 0.73. All six are below 1 in the middle variant (0.29 to 0.69).
- **Nebius is read by hand,** from its 6-Ks and its 2025 annual report. Astra rebuilt it separately and gets the same 0.39 and 0.20 (AS024). It doesn't say what its restricted cash is for; I count the part it calls current ($0.85B). Its short-term loan from Citi is netted out, because it falls due within a year and may not be drawn.
- **It plans to speed up.** Nebius's $40B-$45B for 2027 is about half as much again as the pace used here.
- What customers paid ahead is the rise in deferred revenue less the rise in unpaid bills. The audit and Astra use the first alone for IREN, which gives two and a half months; mine gives 2.6.
- Departures from the first rules are listed in the script. IREN's chips sit on a line of their own that the usual tag misses.
- CoreWeave counts $14.5B of spending in its third quarter and paid $9.4B in cash. Astra has solved the gap (AS023): $2.0B more is owed to suppliers, $0.4B is new finance leases, and $2.6B is equipment moved out of construction in progress, so bought in earlier quarters. So the cash figure in `closed_window.py` is the right one, and only the $2.0B is a new bill. (Corrects my earlier line that the whole gap was owed.)
