# AI Capital-Cycle Fragility

A statistically careful attempt to measure **fragility in the AI / data-center capital
cycle**: the circular flow of money between investors, AI labs, hyperscalers and Nvidia that
some call a flywheel and others call a bubble.

The governing thesis is deliberately modest: **you cannot reliably predict the top of a
bubble, but you can characterise a regime with a stated error rate.** This repo holds itself
to that, including when it means retracting its own earlier results.

## Start here (every session, every chat)

1. [`HANDOFF.md`](HANDOFF.md) (index), then your chat's status file: [`handoff/main.md`](handoff/main.md)
   for research, [`audit/STATUS.md`](audit/STATUS.md) for the audit chat.
2. The newest entries in [`DECISIONS.md`](DECISIONS.md): every decision and why.
3. Before running any analysis or test, add it to [`experiments/log.csv`](experiments/log.csv),
   with the number of variants tried so far.
4. Every result names its data snapshot (`python src/snapshot.py current`; see
   [`data_manifests/`](data_manifests/README.md)).

Anything not written in these files is treated as not having happened. Pre-registered lights are
in [`WATCHLIST.md`](WATCHLIST.md), and the forecast record is in [`SCORECARD.md`](SCORECARD.md).

## Three futures, and a forecast record that can't be gamed (7 Dec 2026)

- **The question is now resolvable.** By the end of 2028, did the build-out stay durable (F1),
  overbuild without a credit crisis (F2), or end in a credit-amplified bust (F3)? It is resolved by
  three events: a capex turn (C), a credit event at CoreWeave or Oracle (K), and SMH falling 40%
  from a new peak (E).
- **Stated probabilities:** C 25%, K 25%, both 12.5%, E 40%, implying F1 62.5%, F2 12.5%, F3 25%.
  The rules are in [`HYPOTHESES.md`](HYPOTHESES.md). The design is the audit chat's.
- **Where the evidence points today.**
  - **The core of the build-out looks durable.** Data-centre capacity is scarce (vacancy 1.4%,
    80% of construction preleased). Azure, Google Cloud and AWS revenue together grew about 56%
    year on year. The builders are the richest balance sheets there are.
  - **The strain sits at the leveraged edge:** CoreWeave, Oracle, and Nvidia's receivables and
    controls.
  - **What the core's balance sheets don't show** (audit F3 steelman). They exclude much of the
    build-out's financing: leases signed but not started, special-purpose vehicles, private credit
    and GPU-backed loans, often resting on the same few counterparties. The credit-structure lights
    (`WATCHLIST.md` v1.7) and the financing census (R005) measure that layer.
  - **The lights.** The first easing lights read 5 easing, 0 stress (`WATCHLIST.md` v1.6), while the
    stress lights read 2 tripped.
  - **The bust future, split in two.** F3 now has a contained part (15%) and a spreading part (K2,
    10%).
- **The forecast register.** Every stated probability is a row in
  [`forecasts/register.csv`](forecasts/register.csv) (research),
  [`audit/register.csv`](audit/register.csv) (audit) or [`blind/register.csv`](blind/register.csv)
  (a third chat that sees none of this work).
  - **On 22 Dec 2026:** 138, 108 and 65 rows. 32, 26 and 22 forecasts have resolved, with mean Brier
    scores of 0.112, 0.103 and 0.094 (0.25 is a coin flip; lower is better).
  - **No edge shown yet.** On the 7 resolved questions that have a base rate, the base rate beat both
    research and the audit, and the blind chat matched it. Seven is too few to conclude from.
  - Nowcasts are kept apart. `python src/forecasts.py score` gives the current figures.
  - The two probabilities scored so far (M1, M2) turned out to be nowcasts: their outcomes were
    already in public data (audit A004, A009).
  - Each chat's questions are scored by the other chat, and both chats forecast.
  - Rows are hashed and timestamped with OpenTimestamps, so anyone can check that a forecast came
    before its data.
- **Every headline now states where it sits among its own variants**
  ([`results/RESULTS_multiverse_v1.md`](results/RESULTS_multiverse_v1.md), audit proposal R003).
  - **Return on new capital:** 13–37%, median 22%. "About 15%" is near the bottom of that range.
  - **Oracle's contagion hit:** median 19%; the 33% headline is at the 83rd percentile. Oracle is the
    weak joint in all 162 variants.
  - **CoreWeave's distance to default:** below 1.0 in all 12 variants. The published 0.91 was the
    most benign of them.
  - **History:** none of the four history lights is statistically reliable once the test is corrected
    (23 Dec 2026, audit A038). They stay on the list as descriptions.
- **Base rates from past industry run-ups** ([`results/RESULTS_base_rates_v1.md`](results/RESULTS_base_rates_v1.md),
  audit proposal R004). Greenwood, Shleifer & You's result replicates: after a 100% two-year run-up,
  47% of US industries crashed 40% within two years, against 12% normally.
  - **Computer hardware** has been in such a run-up since May 2026.
  - **Semiconductors as an industry** peaked just under the bar (net +97%).
  - **SMH** met it in September, before its fall.
- **How the loop's borrowers are financed** ([`results/RESULTS_census_v1.md`](results/RESULTS_census_v1.md),
  audit proposal R005 v1).
  - **Minsky classes:** on their books the big five are hedge-financed. CoreWeave is speculative:
    its cash flow covers interest but not the $11B falling due.
  - **The level of debt:** the six's debt including finance leases nearly tripled in seven quarters,
    to $698B.
  - **Still to see:** the off-balance-sheet layer (v2).
- **Corrections from the audit:**
  - the return on new capital is about 15% unlagged, and 37% with capital lagged a year;
  - Oracle's contagion hit is 13–33% of operating income across reasonable assumptions;
  - History v1's H3/H4 scores against capex downturns are optimistic.

  Dated notes are in each write-up.

## Who depends on new money, measured fairly (29 Dec 2026)

- **On next year's figures, SpaceX needs more new money than the six big spenders together:** about $160B against $141B. CoreWeave can pay for none of its building. Oracle is about $31B short and Amazon $72B.
- **A correction:** we had said Oracle and Amazon were $62B short each. That multiplied the heaviest quarter either has ever had by four. `results/RESULTS_yardsticks_v1.md`.
- **Suppliers are owed $136B for equipment already delivered** to six builders, 2.2 times a year ago. A shrinking pile gives a little notice of a cut, and it isn't shrinking. `results/RESULTS_unpaid_bills_v1.md`.

## SpaceX was missing (28 Dec 2026)

- **SpaceX now builds AI data centres on the giants' scale, and we weren't following it** (found by the audit). At its plan for this quarter it could pay for 54% to 88% of a year's spending itself. It isn't in
  trouble today: $90B of cash against $39B of debt.
- **Events C and K don't name it, so they would miss it.** It is now on the dashboard. `results/RESULTS_spacex_v1.md`. (Conflict: Anthropic, which made this AI, is its largest computing customer.)

## Is 25% right for a deep spending cut? (28 Dec 2026, part 1)

- **On analysts' own forecasts, the giants' usual ups and downs give a 16% to 25% chance that spending falls 20% in some quarter of 2027 or 2028.** That is a floor: their history holds no bust, and they
  move together more than they used to.
- **C needs one quarter 20% down, not a year.** A flat 2028 would seldom trip it; one more than 10% lower usually would.
- **Of eight big booms in types of US investment since 1947, one had such a cut within the next two years.** Spending on computers is now 2.43 times its level of two years ago, against 1.44 at the dot-com peak.
- **Every US company since 2009:** after a doubling in two years, groups of five cut a year's spending by 10% or more 53% of the time, and 35% if another big year came first. **Our 25% looks low.** `results/RESULTS_booms_v1.md`.
- **From 2027 the giants can build with suppliers' loans that this event doesn't count,** so a second line now stands beside it. `results/RESULTS_building_v1.md`.

## The smaller builders, and the first cut blamed on money (24 Dec 2026)

- **If new money stopped, five of six smaller builders have two to five months of building paid for** (Nebius, IREN, Applied Digital, Cipher,
  TeraWulf; Core Scientific has nine). Little of their debt falls due soon, so the danger is unfinished buildings and cancelled chip orders.
- **The three AI clouds, CoreWeave, Nebius and IREN, need $69B of new money a year, more than Oracle or Amazon.** Their customers paying ahead
  are 77% of their cash flow. (Corrected and extended 25 Dec, audit A051 and A058.)
- **IREN cut its spending plan on 5 November by $5B to $10B and blamed financial markets.** We missed it for seven weeks. Nebius and
  CoreWeave raised theirs, so it is one of three. Light Y11 now watches for the next cuts, with four questions for February.
- **Customers paid the three AI clouds $11.3B early in a year, but only $0.5B in the September quarter,** because bills went unpaid. $1.9B at CoreWeave can
  be cancelled. `results/RESULTS_customer_advances_v1.md`.
- Two old landlords look no better on the same measure. What differs is cash flow: 60% of spending, against 21% at best.
- `results/RESULTS_small_builders_v1.md`, `reported/neocloud_plans.csv`, `forecasts/notes_2026-12-24_neoclouds.md`.

## Audit (4 Dec 2026)

The whole project was re-run on the repo's own code and the 2 Dec data: 82 tests pass, every
script runs, and results are now identical across pandas versions after a gap-filling fix. See
[`AUDIT_2026-12-04.md`](AUDIT_2026-12-04.md):
- **CoreWeave's September quarter** made four write-ups stale, all worse: debt $47.5B, 79% of it
  due or newly borrowed within a year (78% since the 24 Dec correction). Dated updates were added.
- **Counting leases as debt** lowers distance to default: CoreWeave 0.82, Oracle 2.99.
- **OpenAI's September-quarter revenue** was about $10B, up 49%, and its 2026 plan is within reach,
  which is evidence against the thesis and recorded as such. In the same quarter, Microsoft booked
  $10.0B of revenue from OpenAI.

## How a shortfall at OpenAI would spread (4 Dec 2026)

![contagion v1](results/contagion_v1.png)

- **Oracle is the weak joint:** its estimated OpenAI backlog ($332B, S&P) is 4.6x its yearly
  revenue. If OpenAI raises only half of what its plan needs for two years, it pays the clouds about
  25% less; Oracle's yearly profit hit equals about a third of its operating income (23-49%).
  *Corrected 7 Dec (audit A006): that is the top of the range; across reasonable assumptions it is
  13–33%, and Nvidia's second round $13–29B. Oracle is the weak joint in every variant.*
- **Microsoft and Amazon absorb it** (3% and 1%); Microsoft's OpenAI backlog is at least $218B,
  implied by its CFO. CoreWeave's distance to default slips from 0.91 to about 0.88.
- **Second round:** cancelled capex costs Nvidia about $28B of revenue ($14-42B), before OpenAI's
  own-site chip purchases. Disclosure: built by Claude (Anthropic, an OpenAI competitor); inputs are
  reported figures with sources. See [`results/RESULTS_contagion_v1.md`](results/RESULTS_contagion_v1.md).

## Testing the lights on 40 years of history (4 Dec 2026)

![history v1](results/history_v1.png)

- **Correction, 23 Dec 2026:** what this section calls IT capex or IT investment is investment in all business equipment. The rerun on the right series is `src/history_ipe_check.py` (X054).
- Long-history versions of six lights, rules fixed before scoring, tested against IT capex
  downturns, chip-supplier busts and Nasdaq bears since 1986, and against 2,000 time-shifted
  copies of each signal.
- **Second correction, 23 Dec 2026 (audit A038):** the significance test was too generous. No light is "robust"; the q values below are too small.
- **Robust (withdrawn):** falling core capital-goods orders came before every IT capex downturn in their
  sample (median lead 5.5 months, q = 0.01). **Borderline:** credit spreads, IT investment growth
  halving, the profit squeeze. **No skill:** chip-production slowdown (the TSMC light's analogue).
- **The 2000 lesson:** in the 12 months before the March 2000 Nasdaq peak, all of these were off,
  as they are now (orders +14%, IT investment +20%, profits +23%). They warn of the capex turn by
  months, not the equity top. Added as watch-list v1.5 (H1-H4). See
  [`results/RESULTS_history_v1.md`](results/RESULTS_history_v1.md).

## First market readings, two lights tripped (3 Dec 2026)

![market v1](results/market_v1.png)

- **M2 tripped: CoreWeave's distance to default is 0.91** (Merton). Its September-quarter 10-Q added
  $12B of debt ($47.5B) and nearly doubled debt due within a year ($11.0B); with June's debt it
  would be 1.03. Revenue grew 42% in the quarter, so this is fast growth on fast-rising debt.
- **M1 tripped: the 12 AI stocks suddenly move as one** (absorption-ratio shift +2.78, top 1% of
  days). But the back-test shows that in this basket M1 has always followed sell-offs (chips fell
  20% in the month before this one), and chips did better than average afterwards: it marks
  stress that has arrived, not a top.
- **Oracle's distance to default is 3.30**: investment-grade territory.
- Both stated probabilities missed (20% and 35%). *Corrected 7 Dec: both were nowcasts, stated
  after their outcome was in public data (audit A004); the record is in [`SCORECARD.md`](SCORECARD.md).* See [`results/RESULTS_market_v1.md`](results/RESULTS_market_v1.md).

## The seller side (30 Nov 2026)

![sellers v1](results/sellers_v1.png)

- **Why returns are falling:** margins went up (23% to 27% since 2021); revenue per dollar of
  capital more than halved (3.19 to 1.51). Capital is outrunning revenue, the overbuild signature.
- **The accelerator:** Nvidia's revenue has been 49-55% of the five hyperscalers' capex every
  quarter since 2024. Its fiscal-2028 guide (~$741B) needs ~$1.4T of their capex in 2027, more
  than Goldman's above-consensus $1.2T, or much more revenue from the buyers Nvidia finances.
- **The Cisco-2001 check:** late-boom signs are showing (cash conversion 0.80 ex investment gains,
  receivables up $40B in two quarters, accruals highest since 2012, commitments $119B to $279B);
  bust signs are not (inventory, write-downs). Four new lights (S1-S4), set before the 10-Q. See
  [`results/RESULTS_sellers_v1.md`](results/RESULTS_sellers_v1.md).

## Does the build-out earn its keep? Returns on capital (24 Nov 2026)

![returns v1](results/returns_v1.png)

- **Capital has more than doubled in two years** ($687B to $1,618B for the five hyperscalers)
  while operating income rose by half. Return on physical capital is 41%, the lowest since 2016.
- **The return on the last year's new capital is about 15% pre-tax** on the unlagged measure (37%
  with capital lagged a year, because capital under construction earns nothing yet; audit A005), just above a 10-12%
  hurdle, and has fallen in each of the last eight quarters.
- **Next year at flat capex**, $686B of new capital needs $69-82B of profit growth to earn the
  hurdle; last year's growth was $91B. If profit grows as much again, the new capital earns at
  most 13.2%. Oracle (about 6% on new capital unlagged, 18% lagged) and CoreWeave (negative) are already below it. See
  [`results/RESULTS_returns_v1.md`](results/RESULTS_returns_v1.md).

## Are the earnings real? Depreciation (21 Nov 2026)

![depreciation v1](results/depreciation_v1.png)

- **The earnings are not propped up by accounting.** If servers lasted 4 years instead of the
  stated 5.5-6, Microsoft, Alphabet, Amazon and Meta would lose 3-8% of operating income.
- **The exposure is at the leveraged end.** At 4 years, Oracle would lose about a fifth of its
  operating income, and CoreWeave would go from -$0.2B to about -$2.8B a year.
- **The real pressure is timing.** Over the last year the five hyperscalers' depreciation rose
  $49B (+47%) while operating income rose $91B (+21%). If capex merely stays at the latest
  quarter's level, depreciation rises another $82B next year, almost all of last year's profit
  growth. Revenue has to keep growing as fast just for profit to stand still. That is the
  mechanism behind "earnings run out of steam". See
  [`results/RESULTS_depreciation_v1.md`](results/RESULTS_depreciation_v1.md).

## The watch list (21 Nov 2026)

Twelve warning lights with thresholds written down in advance ([`WATCHLIST.md`](WATCHLIST.md)):
capex guidance, TSMC revenue, GPU rental prices, memory prices, cloud backlog, credit, Nvidia's
collection time, OpenAI funding, CoreWeave's interest burden. **At registration: 0 tripped,
10 clear, 2 waiting for data.** Closest to tripping: Microsoft's flat backlog and small capex
trim, CoreWeave's credit (85% of threshold), Nvidia's lengthening collection time.
Run `python src/watchlist.py` after each data update.

**v1.1 (added 21 Nov, before any Oct-Dec quarter filing):** E1a trips if the five hyperscalers'
combined operating income falls year on year while their depreciation keeps rising; E1b if two
or more do so individually. Baseline: combined operating income +20.5%, depreciation +49.9%
(Jul-Sep 2026); one company (Meta) already squeezed. The Oct-Dec quarter trips E1a below $128.7B.

**v1.2 (added 24 Nov):** E2 trips if the five's pre-tax return on the last year's new capital
falls below 12% (now 14.6%, down eight quarters running).

## Rate stress (20 Nov 2026)

- **Rates are an accelerant, not a cause.** For Microsoft, Alphabet, Amazon and Meta, even
  +100bp on all their debt would cost under 2% of operating profit. Oracle covers interest
  only ~4 times. **CoreWeave's operating income doesn't cover its interest at all**; higher
  rates deepen that hole. See [`results/RESULTS_rate_stress_v1.md`](results/RESULTS_rate_stress_v1.md).

## The demand end, OpenAI (17 Nov 2026)

![OpenAI funding gap](results/labs_openai_v1.png)

- **On OpenAI's own reported plan, compute alone ($856B, 2026–30) costs more than all its
  expected revenue ($840B)**, and $156B must be raised on top of the $122B raised in March.
- **If revenue grows 50% a year instead of ~83%, OpenAI must raise about $520B more, or cut
  compute and its suppliers sell about $186B less** (some mix in practice).
- Built on reported, not filed, figures (FT, Sept 2026), kept in `reported/`. Details in
  [`results/RESULTS_labs_openai_v1.md`](results/RESULTS_labs_openai_v1.md).

## What the filing notes say (13 Nov 2026)

- **Correction to the 9 Nov result:** $105B of Nvidia's $108.5B guarantees is for an OpenAI
  affiliate, was signed in August 2026, and takes effect only from fiscal 2029. On money
  actually deployed, Nvidia's ecosystem exposure is about 33% of a year's revenue ($99B), not 66%.
- **Nvidia put $31B of new money into private companies in six months**, has committed $25B
  more, and has begun committing to buy cloud capacity from AI clouds that buy its products ($36B).
- Direct customer concentration has not risen. Details and limits in
  [`results/RESULTS_filing_notes_v1.md`](results/RESULTS_filing_notes_v1.md).

## The hyperscalers (11 Nov 2026)

![hyperscalers](results/hyperscalers_v1.png)

- **The five hyperscalers combined now spend more on capex than their businesses generate in
  cash**: $230B against $199B in 2026 Q3 (116%), up from 63% a year earlier and 50% two years ago.
- **Four of five are above 100%** (Amazon 182%, Oracle 123%, Alphabet 121%, Meta 104%);
  Microsoft, at 68%, is the exception. Their combined long-term debt rose from about $231B to
  $540B in a year.
- **Cash is not the immediate constraint**: the five hold about $563B of liquid funds against
  a combined gap of about $30B a quarter, having borrowed ahead. Alphabet and Meta report zero
  buybacks in 2026. Amazon is tightest, at about five quarters. See
  [`results/RESULTS_runway_v1.md`](results/RESULTS_runway_v1.md).
- Demand for Nvidia's chips now leans on credit at every level of the loop. Limits in
  [`results/RESULTS_hyperscalers_v1.md`](results/RESULTS_hyperscalers_v1.md).

## Circular-funding ratio v1 (9 Nov 2026)

![circular-funding v1](results/circular_v1.png)

- *(Corrected 13 Nov: the 66% includes a $105B guarantee not yet in force; see above.)*
- **Nvidia's money in the AI ecosystem rose from ~2% of a year's revenue to 66% in twelve
  months**: $47.9B of private stakes, $42.8B of listed stakes and $108.5B of guarantees
  (maximum exposure) at July 2026, against $303B of trailing revenue.
- **In the April 2026 quarter, 23% of Nvidia's pre-tax profit came from gains on its
  investments**, largely in companies that buy its chips.
- **CoreWeave funds about three-quarters of its build-out with outside money**; debt quadrupled
  in 18 months to $35.6B and interest takes about a fifth of revenue every quarter.
- An upper bound, not proof the revenue is fake; limits and next steps in
  [`results/RESULTS_circular_v1.md`](results/RESULTS_circular_v1.md).

## Current status (v3.1, 6 Nov 2026 — the day after the AI sell-off)

![v3.1](results/v31_nov2026.png)

- **Pre-registered out-of-sample test passed.** Before running it, we predicted that v3, code
  frozen, would date no explosive NVDA episode through October 2026. Replayed week by week
  from 18 Sep to 5 Nov, it never flagged one, and it stayed silent through a 24% fall from the
  October peak, as designed.
- **Nvidia shows no valuation bubble on the evidence.** Tested on price ÷ trailing revenue
  (SEC filings, dated by filing), there is no explosive episode since 2012 (p = 0.20); the
  same test on price over the same window finds the 2016–18 episode (p = 0.068). At its
  October 2026 peak, NVDA's price/sales was at the 64th percentile of its 2012–26 range, and
  the multiple has been falling for two years.
- **The price-only verdict is not robust.** Starting the sample at Nvidia's 1999 IPO instead of
  2009 flips "not explosive" to "explosive since April 2026". Equal-weight S&P (RSP) shows
  nothing on either sample: whatever is explosive is concentrated, not market-wide.
- **Next is the revenue itself.** The ratio test takes revenue as given. If some of it is
  financed by Nvidia's own investments in its customers, a bubble would sit in the denominator,
  which is what the circular-funding ratio is for.

Full write-up: [`results/RESULTS_v31.md`](results/RESULTS_v31.md). Earlier: v3 results in
[`results/RESULTS_v3.md`](results/RESULTS_v3.md); why v2 was withdrawn in
[`docs/REFEREE_REPORT_v2.md`](docs/REFEREE_REPORT_v2.md).

## Method in one paragraph

A bubble is operationalised as a **mildly explosive autoregressive root in log valuation**,
tested with the Phillips–Shi–Yu GSADF procedure (implemented from scratch; the prefix-sum
version is validated against the reference to 1e-14). Critical values come from an
**order-preserving wild bootstrap**, so the null carries the sample's own volatility path
(Harvey et al. 2016). Episodes are dated against **family-wise critical values** that control
false flags per 52-week window (Phillips & Shi 2020), with PSY's ⌈log T⌉ minimum duration.
Across series, Benjamini–Hochberg FDR. Each dated episode is evaluated on what someone relying
on it would have lived through: gain after detection, loss before the test says "over", and
what came next. Every bubble test is also a test of a fundamentals model (Fama's
joint-hypothesis problem), so conclusions are meant to be reported across a ladder of them:
price → price/sales → price/earnings. The broader research design (circular-funding ratio,
leverage-cycle stress tests) is in [`docs/roadmap.md`](docs/roadmap.md), with a Sep 2026 update
in [`docs/roadmap_addendum_2026-09.md`](docs/roadmap_addendum_2026-09.md).

## Reproduce

```bash
pip install -r requirements.txt
pytest -q                                  # 382 tests, ~2 min: every simulation claim above

# real data (Yahoo prices, SEC revenue, FRED macro) into ./data, on your own machine:
python src/fetch_data.py --sec-contact "Your Name you@example.com"
python src/refresh.py                      # re-run every analysis on the new data; lists the tables that changed
python src/oos_realtime.py                 # v3.1 real-time replay -> results/oos_realtime.csv
python src/nvda_valuation.py               # v3.1 price-to-revenue test
python src/make_figure_v31.py              # -> results/v31_nov2026.png
python src/circular_funding.py             # circular-funding ratio v1 -> results/circular_*.csv
python src/make_figure_circular.py         # -> results/circular_v1.png
python src/depreciation.py                 # depreciation v1 -> results/depreciation_*.csv
python src/make_figure_depreciation.py     # -> results/depreciation_v1.png
python src/returns.py                      # returns v1 (after depreciation.py) -> results/returns_*.csv
python src/make_figure_returns.py          # -> results/returns_v1.png
python src/dupont.py; python src/accelerator.py; python src/seller_quality.py   # sellers v1
python src/make_figure_sellers.py          # -> results/sellers_v1.png
python src/market.py                       # breadth, absorption ratio, distance to default
python src/make_figure_market.py           # -> results/market_v1.png
python src/history.py                      # back-test of light analogues since 1986 (~1 min)
python src/make_figure_history.py          # -> results/history_v1.png
python src/contagion.py                    # OpenAI shortfall scenarios through the loop
python src/make_figure_contagion.py        # -> results/contagion_v1.png
python src/run_v3.py                       # v3 on its own samples (to 18 Sep 2026) -> results/*_v3_snapshot.csv (~3 min)
python src/window_sensitivity_v3.py        # v3 NVDA dating by window -> results/window_sensitivity_nvda_snapshot.csv
                                           # (the committed v3 tables used Stooq prices in no snapshot: audit A002, A008)
python src/event_baselines.py             # R018: option-implied baselines for event questions -> results/event_baselines.csv
python src/blocks.py                       # R009: the 17 blocks' states -> results/block_states.csv
python src/lr_update.py check <tables.csv>  # R009: validate a likelihood table before sealing
python src/funders.py                      # R020: funding events and the 2024-26 baseline -> results/funders_*.csv
python src/import_blind.py <T3 register>   # R023: append-only copy of the blind forecaster's register
python src/dashboard.py                    # R022: the one-page dashboard -> results/dashboard.html
python src/forecasts.py score              # forecast register: checks, Brier and skill vs baselines -> results/forecast_scores*.csv
python src/stamp.py verify                 # no stamped forecast row has been edited (--ots: check the proofs)
python src/size_study.py 400               # false-positive study  -> results/size_study.csv
python src/boom_vs_bubble.py 300           # boom vs bubble        -> results/boom_vs_bubble.csv
python src/make_figure_v3.py               # -> results/v3_summary.png
```

Run from the repo root. `data/` is git-ignored; result tables in `results/` are committed.

## Layout

```
src/
  psy_bubble_detector.py   reference GSADF implementation (v1; slow, used as ground truth in tests)
  fast_psy.py              prefix-sum BSADF, ~1000x faster, validated against the reference
  psy_v3.py                wild bootstrap, family-wise dating, episode evaluation, BH-FDR
  fundamentals.py          boom-vs-bubble simulation; look-ahead-free valuation ratios
  run_v3.py, size_study.py, boom_vs_bubble.py, make_figure_v3.py
  fetch_data.py            downloads prices (Yahoo), revenue (SEC), macro (FRED) into data/
  oos_realtime.py          v3.1 week-by-week real-time replay, frozen v3 code
  nvda_valuation.py        v3.1 price-to-revenue test, same-window control, decomposition
  make_figure_v31.py
  circular_funding.py      circular-funding ratio v1 from SEC company facts (self-reconciling)
  expectations.py          what growth prices need (reverse DCF), point-in-time history since 2015 (R025)
  make_figure_circular.py
  hyperscalers.py          hyperscaler capex vs operating cash flow and debt
  make_figure_hyperscalers.py
  watchlist.py             pre-registered warning lights, evaluated against latest readings
  rate_stress.py           interest coverage and rate shocks, as a feature on the thesis
  labs.py                  demand end: lab funding-gap scenarios on reported figures
  make_figure_labs.py
  filing_notes.py          figures from the written notes of the 10-Qs (fails if wording changes)
  runway.py                how long each hyperscaler can fund its gap from cash on hand
  depreciation.py          locked-in depreciation and server-life sensitivity (vintage model)
  make_figure_depreciation.py
  returns.py               return on physical capital, return on new capital, hurdle test
  make_figure_returns.py
  dupont.py                return on capital = margin x revenue per $ of capital
  accelerator.py           Nvidia revenue vs hyperscaler capex; guidance vs capex forecasts
  seller_quality.py        Nvidia inventory, collection, cash conversion, accruals, commitments
  make_figure_sellers.py
  market.py                breadth, absorption ratio (AI basket), Merton distance to default
  history.py               long-history analogues of the lights, scored against past downturns
  make_figure_history.py
  contagion.py             exposure map to OpenAI and shortfall scenarios (reported exposures)
  make_figure_contagion.py
  snapshot.py              frozen, hash-verified data snapshots (run by fetch_data.py)
  forecasts.py             forecast register: checks, Brier/log scores, head-to-head (R002)
  hidden_leverage.py       debt with leases not started and guarantees added (R005 v2)
  contagion2.py            does one credit event bring a second? (R021)
  capex_season.py          the big four's 2027 plans, read by bands fixed on 22 Dec 2026
  closed_window.py         who could keep building for a year with no new money
  cushion.py               the giants' cash flow after dividends over their spending, by quarter
  window_forward.py        how big 2027 spending can get before outside money is needed
  telecom2000.py           the same test on the telecom companies of 2000 (7 of 15 found)
  who_moves_first.py       when investment turns, lenders or profits first?
  history_ipe_check.py     History v1 rerun on the right investment series
  history_spell_test.py    is the history test honest? random lights with the same rhythm
  history_v2.py            the same lights with every figure as it stood that day, and the bond premium (R008)
  landlord_debt.py         data-centre landlords' debt in US funds, by who pays the rent (exploratory)
  landlord_link.py         what a cut or default at CoreWeave or Oracle does to the landlords' lenders
  landlord_yields.py       what new campus notes cost, the readings behind light Y10
  tsmc_january.py          base rates for the questions on TSMC's January results
  market_prices.py         what prediction markets say about our own questions
  current_debt.py          debt due within a year, as the balance sheet shows it
  small_builders.py        if new money stopped: how far six smaller builders get, with two old landlords as the control
  rehearsal.py             the February update tried on made-up readings: is it too sure of itself?
  booms.py                 how often does a spending boom end in a 20% cut? (event C)
  building.py              the giants' building however it is paid for, to stand beside event C
  yardsticks.py            who depends on new money, on three measures of spending
  unpaid_bills.py          equipment received but not paid for: early notice of a cut?
  wide_credit.py           base rates for five other builders, Nebius and IREN failing by the end of 2028
  spacex.py                SpaceX on the same tests as the six big spenders (an added case)
  customer_advances.py     customers paying ahead at the three AI clouds, on four lines (a description)
  outside_k.py             what betting markets and default insurance say about a CoreWeave or Oracle failure
  investment_draws.py      check on two forecasts: computer investment falling or slowing by autumn 2027
  big4_january.py          the same for the big four's results and 2027 spending plans
  bond_holders.py          who holds Oracle's and CoreWeave's debt, from the SEC's fund files
  dashboard.py             one page from committed tables -> results/dashboard.html (R022)
  question_base_rates.py   base rates behind research's TSMC and mid-horizon questions (R026)
  stamp.py                 SHA-256 digests of pre-registrations for OpenTimestamps; edit check
  window_sensitivity_v3.py v3 NVDA episode dating across family-wise windows
  legacy_v2_cusum_monitor.py   withdrawn; kept for provenance
tests/                     the claims, as tests (test_v3.py, test_valuation.py, test_circular.py)
results/                   RESULTS_v3.md, tables, figure
docs/                      roadmap, Sep-2026 addendum, referee report on v2
HANDOFF.md, handoff/       session index and the research chat's status
DECISIONS.md               decision log, newest first
experiments/log.csv        every analysis and test, logged before it runs, with trial counts
audit/                     the independent audit chat's area (STATUS.md, checks A001, ...)
data_manifests/            SHA-256 manifests of each frozen data snapshot (data itself stays local)
reported/                  reported (non-filed) figures, each with source and grade
WATCHLIST.md, SCORECARD.md pre-registered warning lights; summary of the forecast record
HYPOTHESES.md              the three futures (F1-F3) and the events that resolve them (R001)
forecasts/                 the forecast register, outcomes, timestamp digests and proofs
```

## Next

See [`handoff/main.md`](handoff/main.md): scheduled readings, research queue, and questions for
the audit chat.

## Caveats

Detection characterises a regime; it does not time anything. Section 3 of the results shows
the price rising 20–178% *after* detection. Nothing here is investment advice.

## License

MIT — see [LICENSE](LICENSE).

## References

- Phillips, Shi & Yu (2015). Testing for multiple bubbles. *International Economic Review* 56(4).
- Phillips & Shi (2020). Real time monitoring of asset markets: bubbles and crises. *Handbook of Statistics* 42.
- Harvey, Leybourne, Sollis & Taylor (2016). Tests for explosive financial bubbles in the presence of non-stationary volatility. *Journal of Empirical Finance* 38.
- Giacomini, Politis & White (2013). A warp-speed method for conducting Monte Carlo experiments involving bootstrap estimators. *Econometric Theory* 29(3).
- Fama (1970). Efficient capital markets: a review of theory and empirical work. *Journal of Finance* 25(2).
