# R024–R029: proposals from the week of 14–20 December 2026, with acceptance tests

Written by the audit chat on 20 Dec 2026 (NZ). Four of these come with **audit-built prototypes**. The
audit can't independently check its own builds, so each prototype is to be checked by the research chat
or a cold read. Nothing here binds until it is recorded in DECISIONS. Nothing here is investment advice.

| | proposal | evidence this week | built by the audit | for research to build |
|---|---|---|---|---|
| R024 | the policy channel and the cause of each trip | T5 tripped on Oracle's cancellations under the US remote-access rule, not on weaker demand (A014) | none (research's `policy_watch.py` already exists) | a trips log with causes, a registered policy light, a sensitivity line in the update |
| R025 | what's priced in | Micron beat and fell 6%; Oracle beat and rose 10% | `a025_implied_growth.py` | `src/expectations.py`, with history |
| R026 | mid-horizon questions | the scored record covers release nights, not the thesis | **15 questions registered** in `register.csv` (MH-*) | counter-forecasts; its own MH questions |
| R027 | the private-credit loan books | the weakest data in the project (session 13) | `bdc/a027_bdc_fetch.py`, `bdc/a027_bdc_scan.py` | the download step; review of the matches |
| R028 | inputs that go stale silently | this week's download failed for FRED; by-hand readings are weeks old | `a028_staleness.py` | as-of dates on every light; "stale" as a state |
| R029 | a calibration review at n = 30 | all three chats put Oracle's backlog fall at about 30% | none | a script and a short write-up |

---

## R024: the policy channel and the cause of each trip

**Why.** None of the three futures names policy as a mechanism. Yet the first fundamental light to trip
(T5) was set off by an export rule: Oracle cancelled contracts under the remote-access rule. Read as a
demand signal, it would move the January update the wrong way. Research's `policy_watch.py` already
lists what each filing says. What's missing is turning that into the update's inputs.

**Proposal.**
1. **A trips log**, `reported/trips.csv`: one row for every light that trips, with:
   - date and light;
   - cause, one of `demand`, `supply`, `policy`, `accounting`, `market` or `unknown`;
   - a quote from the source and its citation.

   The cause is judged by the chat that records the trip. The other chat checks it within 7 days, and a
   disagreement is logged rather than overwritten.
2. **A policy light, P1,** registered with probabilities before any reading. A suggested definition:
   - **Stress:** in a 10-Q or 10-K, any of the five, Nvidia or CoreWeave quantifies at least $1B of
     revenue, RPO or bookings lost or cancelled because of a US export or remote-access rule.
   - **Easing:** the rule is withdrawn, or the authorisation deadline (17 Feb 2027) passes with
     licences granted to the named providers.
3. **The update.** A block whose state change has the cause `policy` is shown twice: as computed, and
   with that block at 1 : 1 : 1. Policy cuts both ways. Cancellations can strand capacity, which points
   to F2, but they don't show that demand is weak.

**Acceptance test.**
1. `trips.csv` exists, and every light shown TRIPPED in `watchlist_status.csv` has a row.
2. The Oracle T5 row has the cause `policy` and quotes the 10-Q passage.
3. P1 is registered in a new WATCHLIST version, with probabilities and a stamp, before its first
   reading.
4. `lr_update.py run` prints the policy-neutral line whenever a block's change has the cause `policy`.

## R025: what's priced in

**Why.** Busts come when results fall short of what prices assume, not when results are bad. The project
measures results well and expectations not at all.

**Prototype:** `a025_implied_growth.py`, output in `a025_output.txt`, snapshot 20261218. It is a
reverse DCF on operating profit:
- EV = price × diluted shares + debt − cash;
- NOPAT = TTM operating income × 0.82;
- 10 years of growth g, with reinvestment g ÷ RONIC, then a 3% terminal;
- r = 9% and RONIC = 20%, with a grid of r 8/9/10% and RONIC 15/25%.

| | trailing growth | implied 10-year growth (central) |
|---|---|---|
| the five combined | +21% | **+18% a year** |
| Microsoft | +20% | +16% |
| Alphabet | +27% | +17% |
| Amazon | +37% | above RONIC (over +20%) |
| Meta | −3% | +19% |
| Oracle | +39% | +14% |
| Nvidia | +117% | **+8%** |

Read this as: the spenders are priced for sustained high growth, while the supplier is priced as a
peak-cycle earner.

**Known limits of the prototype:**
- Debt is found through a tag hierarchy. Oracle needs `LongTermNotesAndLoans` and CoreWeave
  `DebtInstrumentCarryingAmount`, the latter flagged.
- Leases are excluded.
- One tax rate is used for all.
- CoreWeave's operating income is about zero, so it has no implied growth.

**For research:** `src/expectations.py`.

**Acceptance test.**
1. On snapshot 20261218 the central implied growth matches the prototype's within 1 percentage point
   for every company, or each difference is explained by a documented, better tag choice.
2. Debt and cash tags are chosen per company, with a test for each company that pins the values at its
   latest balance date.
3. The grid is always reported beside the central case.
4. A quarterly history back to 2015, as first reported, so that a base rate for "implied growth above
   X" exists before any threshold is set.
5. No light until a threshold is registered with probabilities.

## R026: mid-horizon questions (built)

**Why.** Release-night questions test reading the news. The thesis plays out in 2027–28. Questions
3–12 months out are the stepping stones.

**Registered:** 15 audit-originated questions, stated 19 Dec 12:14Z, `release_id none`.
- **SMH drawdowns:** 25%, and 40% (an early E).
- **CoreWeave price:** below $30, and above $75.
- **High yield** at 4.50%.
- **Oracle's ratings:** S&P to junk or a negative outlook, and a Moody's cut.
- **OpenAI** raising equity at $1T or more.
- **Lights:** Y5, T5 at a company other than Oracle, E1b, H1, H100 rents below $3, T7, Y3.

Seven of the 15 sit between 25% and 75%. Three carry base rates from `a026_base_rates.py`. They are in
T3's pack.

**Acceptance test.**
1. `forecasts.py check` passes (it does).
2. **Counter-forecasts:** research counter-forecasts all 15 within 7 days and T3 forecasts them from
   the pack, both stamped.
3. **Resolution:** each question resolves only by its named source.
4. **Research's own:** research originates at least 10 MH questions of its own by 15 January.

## R027: the private-credit loan books (built, awaiting data)

**Why.** If this ends badly, the debt that's hardest to see is where it starts. Listed BDCs file their
whole loan book every quarter.

**Prototype:**
- `bdc/a027_bdc_fetch.py`, which the founder runs on the Mac with `--sec-contact`, standard library only.
  It saves the latest 10-Q or 10-K of ARCC, OBDC, BXSL, FSK, GBDC and MAIN to `bdc/_raw/` (git-ignored),
  with a manifest of SHA-256s.
- `bdc/a027_bdc_scan.py`, which parses every schedule-of-investments row and groups the rows into
  portfolio companies. It flags those that match a list of 40 data-centre, GPU-cloud and AI-compute names
  or 10 sector phrases.
- **Output:** candidate holdings, with cost and fair value, and each BDC's matched share of total
  investments.
- **Tested on a fixture** in `bdc/tests_fixture/`: the delayed-draw continuation rows join their
  company, and the share is 6.79% as constructed.

It produces a list of candidates, not a measurement.

**Acceptance test.**
1. The fetch saves six filings and a manifest.
2. The scan runs on all six without error, and the fixture test passes.
3. **Review:** a person reviews every candidate, and confirmed matches go to
   `reported/bdc_ai_exposure.csv` with the BDC, borrower, fair value, filing and reviewer.
4. **Reporting:** exposure as a share of total investments, per BDC and in total.
5. **Quarterly re-runs;** a light is considered only after two quarters.

## R028: inputs that go stale silently (built)

**Why.** On 18 Dec FRED failed, yet the status page still showed "HY spread 3.55%" without a date.
By-hand readings had fallen weeks behind.

**Prototype:** `a028_staleness.py`, output in `a028_staleness_output.txt`. It sets an allowed age per
input, from the series' cadence and lag. On snapshot 20261218:

| light | stale input | age |
|---|---|---|
| T2 | TSMC November not entered | 78 days |
| T6a | CoreWeave CDS | 43 days, against a daily series |
| T6b and H2 | FRED spreads | 14 days |
| Y3 | SoftBank CDS | 13 days |
| X4 | Microsoft backlog ex OpenAI | 171 days |
| T3 | GPU rents in `watchlist_readings.csv` | 47 days |

The FX files for the census are missing entirely.

**Acceptance test.**
1. **As-of dates:** every row of `watchlist_status.csv` carries the as-of date of its newest input.
2. **A "stale" state:** a light with an input older than its allowed age reads `stale`. A test feeds
   an old file and checks it.
3. **Reporting failures:** `refresh.py` prints and saves the stale and missing inputs after every
   download. The manifest records which downloads failed.
4. **The update:** a stale light counts as `no_reading` (rule 8 does this already for unchanged
   readings), and the report lists the stale blocks.

## R029: a calibration review at n = 30

**Why.** All three chats made the same largest miss, so the error may come from shared habits of
reasoning rather than chance.

**Acceptance test.** Once each pair has 30 common resolved forecasts:
1. **Reliability diagrams:** one per chat, in 5 bins.
2. **Largest misses:** the 5 largest Brier contributions per chat, each with that chat's stated
   reasoning quoted from its notes.
3. **Shared misses:** a table of questions where all three chats sat on the same side of 0.5 and were
   wrong.
4. **A one-page write-up**, with no change to any registered rule. Changes go through new DECISIONS
   entries.
