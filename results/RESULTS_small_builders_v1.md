# If new money stopped, how far could the smaller builders get? (24 December 2026)

Snapshot 20261223-3, latest quarterly filings. Code: `src/small_builders.py`. Rules and my expectation were committed before the first run (fa86ea7, X061).
**Conflict:** this chat is Claude, made by Anthropic, which rents from TeraWulf among others. Not advice.

**Four of the five have about four months of building paid for. After that they need lenders, shareholders or customers. Core Scientific has about ten months.**

| $ billion | own money for a year | a year's building at today's pace | covered | months | signed commitments | raised in the past year |
|---|---|---|---|---|---|---|
| Applied Digital (Aug) | 3.1 | 8.3 | **0.37** | 4 | not given | 8.1 |
| Cipher | 2.2 | 6.2 | **0.36** | 4 | 1.6 | 4.5 |
| Core Scientific | 1.9 | 2.2 | **0.87** | 10 | 4.2 | 3.2 |
| IREN | 6.4 | 19.3 | **0.33** | 4 | 18.9 | 11.9 |
| TeraWulf | 1.1 | 3.4 | **0.33** | 4 | not given | 5.1 |
| *Digital Realty* | 0 | 4.6 | *0.00* | 0 | 3.8 | 3.9 |
| *Equinix* | 3.2 | 6.2 | *0.52* | 6 | 6.4 | 5.7 |

Own money counts cash set aside for buildings, three quarters of free cash and a year's cash flow, less debt due and dividends.

## What it means
- **A low number isn't a warning by itself.** Digital Realty, a sound old landlord, scores zero, because it pays out its profits and borrows to build. It could stop its dividend; that alone would not finish its buildings either.
- **What sets the builders apart is cash flow.** The two old landlords earn about 60% of what they spend. The five earn between -8% and 21%. (IREN's 13% is mostly customers paying in advance.)
- **The danger is unfinished buildings, not debt falling due.** Debt due within a year is 11% of TeraWulf's debt, 10% of IREN's and 2% or less elsewhere. If money stopped, orders for chips and buildings would stop well before anyone defaulted. That matches the audit's A050 and Astra's AS014.
- **Size.** The five spend $39B a year, 4% of what the six giants do. $25B of it depends on new money, on top of $162B at the six. IREN alone spends half as much as CoreWeave.

## The first cut blamed on money
**On 5 November IREN cut its plan for the year to June 2027 from $25B-$30B to about $20B.** Its co-CEO said it was "purely and simply financial markets". Of the $15B left to spend it had $9B lined up; $6B still had to be raised.
- It is the mechanism the project is built to catch: money, not demand, stopping the building. IREN says its prices are rising and its orders are up 22% in a quarter.
- **Against reading too much into it:** a week later Nebius raised its plans and CoreWeave raised the bottom of its range. IREN leans on convertible notes and share sales, so a fall in AI shares hits it harder than most.
- **We missed it for seven weeks,** because our records followed only the five giants. `reported/neocloud_plans.csv` now follows the AI clouds, with four questions registered for February (`forecasts/notes_2026-12-24_neoclouds.md`).

## With money raised since
| | covered | with money raised since | and signed loans not yet drawn |
|---|---|---|---|
| Applied Digital | 0.37 | 0.54 | 0.55 |
| Cipher | 0.36 | 0.48 | 0.48 |
| Core Scientific | 0.87 | 0.87 | 0.92 |
| IREN | 0.33 | 0.33 | 0.50 |
| TeraWulf | 0.33 | 1.83 | 1.88 |

- **Core Scientific's $1.1B bridge loan adds nothing here,** because it falls due inside the year. It says it needs project bonds in early 2027, and $4.4B of signed work depends on them.
- **TeraWulf's figure flatters.** Its $5.25B of notes at 10.25% closes on 28 December, and pays for a new campus for Anthropic whose cost isn't in the spending yet.
- Money raised is before fees, and other raisings since the balance dates may be missing. None was found for IREN.

## Against my expectation
Right: the size (3% to 5%), and buildings rather than refinancing. Wrong: I expected the middle builder to cover about half, and it covers 0.36. Without the set-aside cash I expected all five under 0.35, and Core Scientific is at 0.49. Digital Realty is below the range I gave the old landlords.

## Limits
- **The range is wide.** Over 48 variants: Applied Digital 0.19 to 0.87, Cipher 0.00 to 0.92, Core Scientific 0.23 to 1.18, IREN 0.17 to 1.18, TeraWulf 0.00 to 0.73. Every one of the five is below 1 in the middle variant (0.19 to 0.66).
- Four departures were made while reading the filings, before any ratio was computed. They are listed in the script. The largest: IREN's chips sit on a line of their own that the usual tag misses.
- Nebius is left out because its quarterly figures aren't in the SEC's data feed. It plans $40B to $45B for 2027, so it matters more than any of these five. **Next step: read its filings by hand.**
- CoreWeave's own count of its third-quarter spending is $14.5B; it had paid $9.4B in cash. `closed_window.py` uses the cash figure, so it understates what CoreWeave needs if the rest must be paid soon.
