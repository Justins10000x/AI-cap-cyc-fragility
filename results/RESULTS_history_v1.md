# History v1: would our warning lights have seen past downturns coming? (4 December 2026)

> **Update, 7 December 2026 (audit finding A007).** The original text below is unchanged.
> - **H3 and H4 are partly built from the series that defines capex events.**
>   - H3 (IT-investment growth falling below half its peak) must happen before that growth turns
>     negative.
>   - H4 can only be on while that growth is still positive.
>   - The circular-shift null doesn't remove this link. Their p and q *against capex downturns* are
>     therefore optimistic, and "H4 warned before every IT capex downturn" should be read with that
>     in mind.
>   - Results against Nasdaq bears, H3's cited evidence, are not affected. History v2 (audit
>     proposal R008) will define capex events on a series no signal uses.
> - **H3's q values:** 0.055 against Nasdaq bears, 0.128 against capex downturns, and 0.136
>   against supplier contractions. The watch list's "0.06–0.07" is stale.
> - **Unscripted variants:** the "first month" dating (credit spread q = 0.09) and "they pass
>   under every variant tried" have no script in `src/`. Treat them as unverified.
> - **Correction:** the profit squeeze came back on in **June 2000**, about 12 months before the
>   IT capex downturn, not "in early 2001". The write-up's own table says June 2000.
> - **Publication lags:** profits are published 2–3 months after the quarter, so H4's 12-month
>   median lead is about 9–10 months in real time.

**Question.** Every warning light on the watch list was chosen by reasoning, not tested. This
builds long-history versions of six of them from public US data back to 1986, then asks, for
three kinds of downturn:
1. Did each signal switch on before the downturn?
2. How often did it cry wolf?
3. Did it do better than chance?

Code: `src/history.py` (rules fixed in its docstring before any score was computed), figure
`src/make_figure_history.py`, tests `tests/test_history.py` (5). Data: FRED, downloaded 2 Dec 2026.

> **CORRECTION, 23 December 2026: the wrong series was used.** This page says "information-processing equipment" throughout, but the data are FRED Y033RC1Q027SBEA, investment in **all** business
> equipment: machines, trucks and aircraft as well as computers. The right series is Y034RC1Q027SBEA. What is affected: the "IT capex downturn" dates, the profit squeeze (H4) and the halving of investment
> growth (H3). Not affected: core orders, tech orders, chip production, credit and the Nasdaq dates. The numbers below are correct for all equipment. `src/history_ipe_check.py` reruns everything on the right
> series (X054). Found by research while starting X055; the blind chat had used the right series on 13 December.
>
> **What the right series says (snapshot 20261223-2, `results/history_ipe_check.csv`; the audit's preview, A035, was the same):** H4 is stronger (before all 7 downturns, 2 false alarms in 10, q 0.005 against 0.090). H1 is stronger (0.005). **H3 loses what it was
> registered for:** against Nasdaq bears q goes from 0.055 to 0.613. H2 weakens against capex downturns (0.037 to 0.187). Three of the eight new downturns were falls of under 1%, so H3 and H4 shouldn't be oversold.
>
> **SECOND CORRECTION, 23 December 2026: the significance test was too generous, and "robust" no longer holds for any light (audit A038).** The test slid each light's history by 24 months or more and never by less, so it left out the slides
> most likely to score as well as the real one. Its small p values are too small, and the q values rest on those. Two repairs, on the right series:
>
> | best q | published method | audit: calibrated slides | research: random spells (X058, `src/history_spell_test.py`) |
> |---|---|---|---|
> | H1, orders | 0.005 | 0.16 | 0.12 |
> | H2, bond spread | 0.066 | 0.16 | 0.18 |
> | H3, investment slowdown | 0.066 | 0.16 | 0.12 |
> | H4, profit squeeze | 0.005 | 0.16 | **0.05** |
>
> **Only H4 passes 0.10, on one of the two. With every figure as it stood on the day it warned before 6 of 7, with 2 false alarms in 9 (`results/RESULTS_history_v2.md`). Too few downturns to prove more, so it stays a description.** The lights aren't useless: H1 warned before 5 of 6 downturns and H4 before all 7. Seven downturns are too few to be sure it wasn't luck.
> **So block B8 gives no reading on 7 February** (agreed by both chats). The lights stay on the watch list as descriptions.

**Honest framing.** The author knows the broad history (2000–02, 2008–09), so this is not a blind
test. The discipline available is to fix every rule in code before scoring, then report
everything, including the signals that fail and the choices that move the results.

![history v1](history_v1.png)

## The downturns (defined mechanically)

| kind | rule | dates since 1986 |
|---|---|---|
| **IT capex downturn** | business investment in information-processing equipment below a year earlier, after a year of growth (dated to the quarter's last month) | Dec 1987, Jun 1990, **Jun 2001**, Mar 2008, Mar 2016, Dec 2019 |
| **Chip-supplier contraction** | US semiconductor production below a year earlier, after a year of growth | Dec 2001, Dec 2008, Jun 2015 |
| **Nasdaq bear market** | peak followed by a 30%+ fall (a bear ends once the index is 50% off its low) | Aug 1987, Oct 1989, **Mar 2000**, Oct 2007, Feb 2020, Nov 2021 |

## The signals (analogues of our lights)

| | rule | analogue of |
|---|---|---|
| A1 | tech orders (computers & electronics) below a year earlier, 3-month sums | T1 capex cuts |
| A2 | core capital-goods orders below a year earlier, 3-month sums | T1, broader |
| A3 | semiconductor production growth below half its 12-month high | T2 (TSMC growth slowing) |
| A4 | Baa corporate spread 1 point above its 12-month low | T6 credit |
| A5 | corporate profits below a year earlier while IT investment still grows | E1 earnings squeeze |
| A6 | IT investment growth below half its 2-year high | the accelerator |
| ANY3 | three or more of A1–A6 on at once | — |

**Scoring.**
- **Hit:** the signal switched on in the 24 months before the downturn.
- **False alarm:** it switched on with no downturn from 12 months before to 24 months after.
  Episodes whose 24 months have not yet passed are left open, not judged.
- **Skill:** the share of downturns warned of minus the share of warnings that were false.
- **Chance:** each signal's on/off history is slid to 2,000 random positions in time. That keeps
  its persistence and how often it is on, but breaks any link to the downturns.
- **p** is how often a slid copy did as well. **q** corrects p for running 21 tests at once
  (Benjamini–Hochberg).

## Results

| signal → downturn | warned of | median lead | false alarms | time on | skill (chance) | q |
|---|---|---|---|---|---|---|
| **Core capital-goods orders → IT capex** | **4 of 4** | 5.5 months | 3 of 8 | 32% | **0.63** (−0.18) | **0.010** |
| Baa credit spread → IT capex | 3 of 5 (1 late, 1 missed) | 2 months | 1 of 5 | 5% | 0.40 (−0.35) | 0.037 |
| IT investment growth halved → Nasdaq bear | 4 of 5 (1 late) | 10.5 months | 4 of 10 | 45% | 0.40 (−0.06) | 0.055 |
| Core orders → chip-supplier contraction | 3 of 3 | 13 months | 4 of 8 | 32% | 0.50 (−0.31) | 0.055 |
| "Three or more on" → IT capex | 4 of 5 | 9 months | 4 of 9 | 24% | 0.36 (−0.18) | 0.075 |
| Profit squeeze → IT capex | **5 of 5** | 12 months | 4 of 10 | 21% | 0.60 (0.01) | 0.090 |
| Chip production slowing → IT capex | 3 of 5 | 13 months | 6 of 10 | 26% | 0.00 (−0.02) | 0.513 |
| Chip production slowing → Nasdaq bear | 2 of 4 | 8.5 months | 7 of 10 | 26% | −0.20 (−0.05) | 0.724 |
| Tech orders → IT capex | 3 of 4 | 5 months | 7 of 10 | 35% | 0.05 (−0.01) | 0.513 |

The full table, for all 21 pairs, is in `results/history_scores.csv`.

**Robust:** core capital-goods orders. They fell before every IT capex downturn in their sample
(2001, 2008, 2016, 2019), usually by about half a year, and they pass under every variant tried.

**Borderline** (q between 0.03 and 0.09, moving across 0.05 with reasonable choices of dating
and scoring): the Baa credit spread, IT investment growth halving, the profit squeeze, and
"three or more on".
- The credit spread rarely switches on and mostly arrives with the downturn (median lead 2
  months).
- The profit squeeze warned before all five capex downturns, with a median lead of a year, but
  also gave four false alarms.

**No skill:** a slowdown in chip production growth, which is the analogue of our TSMC light T2,
and narrow tech orders as a warning of capex downturns. **T2 is therefore a weak light.**

## The finding that matters most: 2000

**In the 12 months before the March 2000 Nasdaq peak, every one of these signals was off.**
- **They had fired in 1998**, around the Russia/LTCM crisis: profits falling while IT investment
  grew, orders dipping, credit widening. Then all of them went quiet through 1999.
- **They came back on in early 2001**, after the stock-market top, and two to six months before
  the IT capex downturn itself.

The economy-wide numbers warn of the turn in *capex* by a few months. They did **not** warn of
the *equity* top in its final year. The 2000 top came while the real economy looked strongest.

## Where they stand now (Oct–Nov 2026 data)

**All seven are off, and every input is accelerating rather than turning:**
- core capital-goods orders +14% on a year earlier
- tech orders +17%
- IT equipment investment +20%, the fastest of this cycle
- corporate profits +23%
- chip production +12%
- the Baa spread 1.54%, near its tightest

On economy-wide data, the IT capex cycle shows no turn.

**Two open episodes:**
- **The profit-squeeze analogue** fired in June 2025 (profits −0.8% on a year earlier in Q2 2025,
  while IT investment grew 10%). Historically that came a median 12 months before capex downturns,
  but with four false alarms. Its window runs to mid-2027.
- **The chip-production slowdown** fired in April 2026, but that signal has no record of skill.

**How to read this together with the rest of the project.** The macro all-clear is not evidence
of safety. It is what 1999 looked like. The strains this project has found are concentrated:
- CoreWeave's leverage and distance to default
- the return on the hyperscalers' new capital (15%, near the hurdle)
- Nvidia's cash conversion and receivables
- Nvidia's guidance needing more capex than any forecast

Those do not show up in national aggregates until they spread. The history test says the
economy-wide lights are useful for timing the capex turn itself, a few months ahead. The
company-level lights are what can see strain before that.

## Limits

- **Revised data.** FRED serves today's revised figures, not what was known at the time. Orders,
  IT investment and profits are all revised, so their real-time record would be worse. Baa
  spreads and the Nasdaq are not revised.
- **Few events:** 3–6 per type. Every rate here describes a small sample. One downturn more or
  less changes the percentages a lot.
- **Choices that move the results:** the windows (24 months before, 12 and 24 for false alarms)
  and the dating of quarterly events. Dating capex downturns to the quarter's first month instead
  of its last pushes the credit spread to q = 0.09. The robust result (core orders) does not move.
- **Publication lags are ignored:** about a month for orders and production, two months for
  profits.
- **This history is the US economy, not the AI build-out.** Today's capex is concentrated in a
  handful of companies, data-centre buildings are not in "information-processing equipment", and
  past cycles were not financed the same way.
- Nothing here is investment advice.
