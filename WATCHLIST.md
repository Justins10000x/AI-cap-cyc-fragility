# Watch list: the warning lights (thresholds pre-registered 21 November 2026)

**Purpose.** Nobody can date the top. What the project can do is say how many of the conditions
that preceded past capex busts are present. Dot-com broke when the money behind the spending ran
out, and spending fell before suppliers' revenue did. These signals are chosen because they
tend to move before that happens.

**Rules.** Thresholds below were written on 21 November 2026, before the next reading of any of
them. They are not to be edited to fit later data; a revised version gets a new date and keeps
this one. Evaluated by `src/watchlist.py`; readings and guidance live in `reported/` with sources.
Every status is a description of conditions, not a trading signal.

## The lights

| code | signal | trips when | baseline (Nov 2026) | next reading |
|---|---|---|---|---|
| T1a | Capex guided down year on year | any of the five guides next year's capex below this year's | no 2027 figures yet; Alphabet and Amazon say 2027 will be "significantly" higher, Meta "aggressive" | late Jan to early Feb calls |
| T1b | Standing capex guidance cut | a guidance midpoint cut by 10% or more | worst: Microsoft −2.9% (~$175B → ~$170B, Oct 28, attributed to supply delays) | Oracle mid-Dec; the rest Jan/Feb |
| T1c | Several cut at once | two or more companies cut in the same earnings round | one (Microsoft) | as above |
| T2 | TSMC monthly revenue | growth below +20% year on year for two consecutive months | +59.7% (October) | ~10 Dec |
| T3 | GPU rental prices | H100 or B200 typical on-demand rate 15% or more below three months earlier | H100 $3.52/hr, B200 $8.38/hr (Nov to date), up 7–8% on October | monthly |
| T4 | Memory contract prices | a forecast or actual quarterly DRAM contract price decline | Q4 2026 +10–15%, Q1 2027 +5–10%, Q2 +3–8%, H2 2027 0–5% (TrendForce) | monthly / quarterly |
| C1 | **Early warning**: GPU rents and memory both falling | T3 and T4 trip together | — | — |
| T5 | Cloud backlog (remaining performance obligations) | any of Microsoft, Alphabet, Oracle, CoreWeave down 3% in a quarter, or down two quarters running | Microsoft flat (−0.1%, Jun → Sep), Alphabet +9.3%, Oracle +4.1%, CoreWeave +5.0% | quarterly filings |
| T6 | Credit | CoreWeave 5-year CDS above 1,500bp, or US high-yield spread above 5.0% | CoreWeave 1,268bp (record, 5 Nov); high-yield 3.32% | daily (reported) |
| T7 | Nvidia days to collect payment | above 75 days | 64 (Oct quarter; 45 in April) | Nvidia 10-Q |
| T8 | OpenAI funding | a round below $852B post-money, a failed or withdrawn raise, or 2026 revenue reported below $30B | last round $852B (Mar 2026) | news |
| T9 | CoreWeave interest / revenue | above 30% in a quarter | 22% (Jun quarter) | CoreWeave 10-Q |

**Not thresholded:** power and data-center deals (utility contracts, grid hookups, construction
starts, cancellations). They matter, but they arrive as scattered announcements with no common
unit, so they are logged as notes rather than given a number that would look more precise than it
is.

## Status at registration: 0 tripped, 10 clear, 2 waiting for data

Lights closest to their thresholds, and worth watching:
- **Microsoft**: a small guidance trim and its first flat quarter of backlog, both explained as
  supply timing, not demand. One more backlog decline would trip T5.
- **CoreWeave's credit**: CDS at 85% of the threshold.
- **Nvidia's collection time**: rising for two quarters (45 → 60 → 64 days).
- **Memory**: price increases are narrowing through 2027, though still increases.

Leading in the healthy direction: TSMC revenue up 60% a year, GPU rental prices rising, Alphabet's
and Oracle's backlogs still growing.

## v1.1: earnings running out of steam (added 21 November 2026)

Added after the depreciation result ([`results/RESULTS_depreciation_v1.md`](results/RESULTS_depreciation_v1.md)),
before any company has filed for the October–December 2026 quarter. The v1 lights above are
unchanged. Computed from SEC filings by `src/watchlist.py` (no reported data needed).

| code | signal | trips when | baseline (Jul–Sep 2026 quarter) | next reading |
|---|---|---|---|---|
| E1a | **Earnings squeeze, all five**: Microsoft, Alphabet, Amazon, Meta, Oracle | their combined operating income is below the same calendar quarter a year earlier while their combined depreciation is above it (quarters in which all five have reported) | operating income $134.3B, +20.5%; depreciation +49.9% | Oct–Dec quarter complete early Feb; trips if combined operating income < $128.7B |
| E1b | **Breadth**: the same squeeze company by company | two or more of the five in the same calendar quarter | one: Meta (operating income $13.0B vs $20.5B; depreciation $6.81B vs $4.76B) | Oracle mid-Dec, the rest late Jan to early Feb |

**Why these.** The thesis is that the build-out breaks when earnings and credit run out of steam.
Depreciation from capex already spent rises on a fixed schedule (about $82B over the next four
quarters at flat capex), so profit falling while depreciation rises is that mechanism showing up
in the reported numbers.

**Rules.**
- Operating income is GAAP as filed, with no adjustment for one-off charges, so there is no room
  for judgement after the fact.
- Oracle's fiscal quarter ending 30 November counts as calendar Q4.
- E1a uses only quarters for which all five have filed.

**Already worth noting.** Combined operating income has been almost flat for three quarters
($130.3B, $133.7B, $134.3B) while quarterly depreciation rose from $36.1B to $44.6B. For the
Oct–Dec quarter, E1a trips if combined operating income falls more than 4.2% below the July–
September level.

**Stated probabilities, for scoring (written 21 Nov 2026, before the data).** These are the
assistant's judgement, not a model output.
- **E1a trips on the Oct–Dec 2026 quarter: 10%.** The October–December quarter is usually the
  strongest of the year for advertising and retail, and the other four grew in July–September.
- **E1b trips on that quarter: 15%.** Meta is likely to stay squeezed against a strong prior-year
  quarter ($24.7B), but a second company would have to see operating income fall year on year,
  and none was close in July–September.

## Status with v1.1: 0 tripped, 12 clear, 2 waiting for data

## v1.2: return on new capital (added 24 November 2026)

Added after returns v1 ([`results/RESULTS_returns_v1.md`](results/RESULTS_returns_v1.md)), before
any company has filed for the October–December 2026 quarter. v1 and v1.1 are unchanged.

| code | signal | trips when | baseline (Jul–Sep 2026) | next reading |
|---|---|---|---|---|
| E2 | **Return on new capital, all five**: pre-tax return on the capital added over the last year | the change in the five's combined 4-quarter operating income ÷ the change in their combined net property and equipment (incl. finance leases) over 4 quarters falls below **12%**, the top of the assumed 10–12% pre-tax hurdle | **14.6%**, down for eight quarters in a row (97% in mid-2024) | Oct–Dec quarter complete early Feb |

**Rules.** Computed by `src/returns.py` from SEC filings: GAAP operating income as filed,
capital as reported, and only quarters in which all five have filed. It is an upper bound on the
return the AI capital earns, because all profit growth is credited to the new capital. So a trip
is a strong signal, and staying clear is a weak one.

**What the next quarter needs.** If capital grows in Oct–Dec as much as it did in Jul–Sep, E2 trips
if the five's 4-quarter operating income is below **$538B** (now $527B). That means
Oct–Dec operating income must grow about 9% on the year before, against 20.5% growth in
Jul–Sep. A faster rise in capital raises the bar.

**Stated probabilities, for scoring (written 24 Nov 2026, before the data).** These are the
assistant's judgement, not a model output.
- **E2 trips on the Oct–Dec 2026 quarter: 20%.** Profit growth has been running well above the
  ~9% needed, but capital is rising faster each quarter.
- **E2 trips on any quarter up to and including Jul–Sep 2027: 55%.** The measure has fallen about
  one to two points a quarter recently (18.3%, 18.0%, 15.9%, 14.6%), and Alphabet, Amazon and Meta
  have said 2027 capex will be higher than 2026's (see T1a baseline).

## Status with v1.2: 0 tripped, 13 clear, 2 waiting for data

> **Note added 7 December 2026 (audit finding A005); E2's rule and probabilities are unchanged.**
> - E2's unlagged ratio falls mechanically whenever capex accelerates, whatever the eventual
>   return. So "a trip is a strong signal" overstates: a trip while capex is accelerating is weak
>   evidence on its own.
> - Measured over two years with capital lagged a year, the return on new capital was 37% in
>   Jul–Sep 2026, against 14.6% on E2's measure.

## v1.3: the seller side, Nvidia (added 30 November 2026)

Added after sellers v1 ([`results/RESULTS_sellers_v1.md`](results/RESULTS_sellers_v1.md)), before
Nvidia files its 10-Q for the October 2026 quarter (due ~4 December). This is the Cisco-2001
check. v1–v1.2 are unchanged. S1, S2 and S4 are computed by `src/seller_quality.py` from SEC
filings. S3 is read from the filing text into `reported/watchlist_readings.csv`.

| code | signal | trips when | baseline (Jul 2026 quarter) | reference |
|---|---|---|---|---|
| S1 | Inventory days (inventory ÷ quarterly cost of revenue × 91) | above **150** | 119 | 2024–25 boom 59–106; 2022 downturn 147 then 212 |
| S2 | Cash conversion: 4-quarter operating cash flow ÷ 4-quarter net income excluding after-tax investment gains | below **0.70** | 0.80 | 2024–25 boom 0.89–1.00 |
| S3 | Supply and capacity commitments | lower than at the previous quarter-end (orders cut) | $279B (from $119B) | $95B (Jan), $119B (Apr), $279B (Jul 2026) |
| S4 | Inventory and purchase-commitment provisions ÷ quarterly revenue | above **6%** | 0.8% | 2022 downturn up to 8.5%; April 2025 export-rule charge 5.2% |

**How to read them.** S2, like T7 (collection days), worsens in a late boom, when sales outrun
collections. S1, S3 and S4 move once a downturn starts. In 2022, cash conversion rose *above* 1 as
inventory and receivables turned back into cash, so S2 alone says nothing about a bust.
Provisions trip for any cause. The thresholds were set on one downturn and one policy-driven
charge, so this is a small sample.

**Stated probabilities for the October 2026 quarter's 10-Q (written 30 Nov 2026).** These are the
assistant's judgement. The 8-K already shows receivables up another $18B to $81B, and that was
taken into account.
- **S1 inventory above 150 days: 10%.**
- **S2 cash conversion below 0.70: 20%.** It trips if October-quarter operating cash flow is below
  about $22B, if net income excluding investment gains repeats July's $53.2B. July's cash flow was
  $24.1B, when receivables rose $22B; October's rise was smaller ($18B).
- **S3 commitments cut: 10%.** Nvidia's guidance implies more supply, not less.
- **S4 provisions above 6%: 5%.**

## Status with v1.3: 0 tripped, 17 clear, 2 waiting for data

## v1.4: market prices (added 2 December 2026)

Added with `src/market.py` ([`results/RESULTS_market_v1.md`](results/RESULTS_market_v1.md)).
**M1 was registered before the AI-basket prices were ever downloaded**, so its data has not been
seen. Its threshold is the signal level from the published method, not one chosen here. Earlier
lights are unchanged.

| code | signal | trips when | baseline | reference |
|---|---|---|---|---|
| M1 | Absorption ratio of 12 AI names (NVDA, AMD, AVGO, TSM, MU, ASML, AMAT, MSFT, GOOGL, AMZN, META, ORCL): share of return variance explained by the top 2 components, 500-day window, 250-day half-life | standardised shift (15-day mean vs 1-year mean, in 1-year standard deviations) at or above **+1.0** | not yet computed | Kritzman, Li, Page & Rigobon (2011) |
| M2 | CoreWeave distance to default (Merton; default point = debt due in 12 months + half the rest) | below **1.0** | **1.10** (6 Nov 2026); peak 1.67 (Jun 2026) | CDS 1,268bp implies ~21% a year |

**Stated probabilities (written 2 Dec 2026).**
- **M1 trips on its first computation, after the next download: 20%.**
- **M2 trips at any month-end before 31 March 2027: 35%.** From the 6 Nov position it needs about a
  30% fall in the share price at today's volatility, or volatility rising from 97% to about 105% a
  year. Falling prices usually bring higher volatility, so the two tend to arrive together.

## Status with v1.4 at registration: 0 tripped, 18 clear, 3 waiting for data

## First readings of v1.4 (3 December 2026, prices to 1 Dec): 2 tripped, 17 clear, 2 waiting

- **M1 TRIPPED: absorption-ratio shift +2.78**, against a +1.0 threshold. It crossed +1.0 on 9 Nov.
  **Back-test recorded after the trip:** in this basket, M1's six earlier trips (2018–2025) all
  followed falls in chip stocks, and chip stocks did better than average afterwards. So in this
  basket it marks a sell-off already under way, not a coming top. The threshold stays as
  registered; see `results/RESULTS_market_v1.md`.
- **M2 TRIPPED: CoreWeave distance to default 0.91.** CoreWeave's September-quarter 10-Q shows debt
  up $12B to $47.5B, and debt due within a year up from $6.2B to $11.0B. With June's debt at
  today's price, it would be 1.03.
- Both stated probabilities resolved against the forecast (M1 20%, M2 35%); see `SCORECARD.md`.
- Also refreshed: the US high-yield spread is 3.60% (T6 clear), CoreWeave's backlog rose 27.6%
  (T5 clear), and its interest is 21% of revenue (T9 clear).

## Sources for the baselines

- Capex guidance: [Meta Q3 2026 release (SEC 8-K)](https://www.sec.gov/Archives/edgar/data/0001326801/000162828026066700/meta-09302026xexhibit991.htm);
  [valueaddvc.com capex tracker](https://valueaddvc.com/blog/big-tech-ai-capex-in-2025-microsoft-google-meta-amazon-and-the-spending-race);
  [Oracle Q1 FY27 call (Yahoo Finance/Zacks)](https://finance.yahoo.com/technology/ai/articles/oracle-q1-earnings-call-centers-140000080.html);
  [Oracle Q1 FY27 release (SEC 8-K)](https://www.sec.gov/Archives/edgar/data/0001341439/000119312526387905/orcl-ex99_1.htm);
  [Big Tech Q3 capex deep dive](https://456xresearch.substack.com/p/big-tech-q3-capex-deep-dive-2027)
- [TSMC October 2026 revenue (SEC 6-K)](https://www.sec.gov/Archives/edgar/data/0001046179/000104617926000796/tsm-revenue20261110.htm)
- [GPU Rental Price Index, November 2026](https://gpurentalprices.com/gpu-price-index/2026-11)
- [TrendForce sees DRAM price growth slowing after Q4 2026 (EconoTimes)](https://econotimes.com/TrendForce-Sees-DRAM-Price-Growth-Slowing-After-2026-Fourth-Quarter-1778815)
- CoreWeave CDS: S&P Global Market Intelligence via [Reuters (AOL)](https://www.aol.com/articles/ai-data-center-stocks-slip-112314000.html)
- Backlog, high-yield spread, CoreWeave interest, E1 (operating income, depreciation), E2 (operating income, capital) and S1/S2/S4 (Nvidia): SEC company facts and FRED, refreshed by the script; S3 from Nvidia's 10-K/10-Q text


## v1.5: long-history analogues, tested before being added (4 December 2026)

Added after History v1 ([`results/RESULTS_history_v1.md`](results/RESULTS_history_v1.md)). These are
the only lights on this list with a track record. Their rules are identical to the back-test in
`src/history.py`: nothing was tuned after scoring. Computed monthly from FRED data. Earlier lights
are unchanged.

| code | trips when | evidence (1986–2026, vs chance) | now |
|---|---|---|---|
| H1 | core capital-goods orders below a year earlier (3-month sums) | **robust**: before all 4 IT capex downturns in its sample, median lead 5.5 months, 3 false alarms in 8, q = 0.01 | off: orders +14% (Oct) |
| H2 | Baa corporate spread 1 point above its 12-month low | borderline: q = 0.04–0.09; mostly arrives with the downturn (lead 2 months) | off: 1.54%, would need about 2.46% |
| H3 | IT equipment investment growth below half its 2-year high | borderline: before 4 of 5 Nasdaq bears, lead 10.5 months, q = 0.06–0.07 | off: growth +20% (Q3), would need below about 10% |
| H4 | corporate profits below a year earlier while IT investment still grows | borderline: before all 5 IT capex downturns, lead 12 months, but 4 false alarms; q = 0.09 | off now; **fired June 2025** (profits −0.8%), window open to mid-2027 |

**What the history test says about the existing lights:**
- **T2 is weak.** Its analogue, chip-production growth halving, showed no skill against IT capex
  downturns or Nasdaq bears.
- **E1 has support.** Its macro analogue (H4) warned before every IT capex downturn.

**The key caution:** in the 12 months before the March 2000 Nasdaq peak, all of these were off.
They warn of the capex turn by a few months, not of the equity top. An all-clear here is what 1999
looked like.

**Stated probabilities (written 4 Dec 2026), each for data released by 28 Feb 2027.** These are
the assistant's judgement. The scorecard so far shows it under-estimating stress, which is noted
but not adjusted for.
- **H1: 3%.** Orders would have to swing from +14% to below a year earlier within three releases.
- **H2: 5%.**
- **H3: 5%.** Q4 2026 IT investment growth would have to fall below about 10%.
- **H4: 3%.** Q4 2026 profits would have to fall below a year earlier.

> **Note added 7 December 2026 (audit finding A007); H1–H4's rules and probabilities are
> unchanged.**
> - **H3's q values:** the script gives 0.055 against Nasdaq bears, 0.128 against capex downturns
>   and 0.136 against supplier contractions, not "0.06–0.07".
> - **H3 and H4 are partly built from the series that defines capex events,** so their scores
>   against capex downturns are optimistic. "E1 has support" leans on exactly such a pair, so it is
>   weaker than written. History v2 (R008) will fix this.
> - **From 7 December, every stated probability is also a row in `forecasts/register.csv`.** The
>   three futures the lights are now weighed against are in `HYPOTHESES.md`.

## Status with v1.5: 2 tripped (M1, M2), 21 clear, 2 waiting for data

## v1.6: easing lights, evidence against the thesis (added 8 December 2026)

**Why.** Until now every light detected stress (self-audit, 4 Dec). A light that only fires one way
can confirm the thesis but never refute it. These eight measure the other side: evidence that the
build-out is durable (F1 in [`HYPOTHESES.md`](HYPOTHESES.md)) rather than an overbuild (F2).
- **Origin.** The audit chat drafted them as cruxes in its strongest case for F1
  ([`audit/steelman_H1_2026-12-07.md`](audit/steelman_H1_2026-12-07.md)), and the research chat
  amended them.
- **Each light has two sides.** An easing side favours F1 and a stress side favours F2. A reading in
  between is uninformative, and a light that stays uninformative is reported, not dropped.
- **Blocks.** Lights that share data with an older light form one block with it and count once.
- **How much each counts.** How strongly a reading favours F1 or F2 (a likelihood ratio) is
  registered per block in January. All that is fixed now is the direction: easing favours F1,
  stress favours F2.
- **Code.** Evaluated by `easing()` in `src/watchlist.py`; written to `results/watchlist_easing.csv`.
  v1–v1.5 are unchanged.

| code | signal | easing (favours F1) | stress (favours F2) | block, twin | first reading (7 Dec) | next reading |
|---|---|---|---|---|---|---|
| X1 | Idle capacity: CBRE primary-market vacancy; share of capacity under construction preleased | vacancy < 3% and preleased ≥ 70% | vacancy > 5% or preleased < 60% | capacity (new) | **easing**: 1.4%, 80.4% (H1 2026) | H2 2026 report, ~Feb–Mar 2027 |
| X2 | GPU rents hold up | H100 ≥ $3.00 (about −25% a year from $3.52) and no T3 trip | T3 trips | pricing; same data as T3 and C1, one block | **easing**: H100 $3.52 (Nov) | monthly |
| X3 | Cloud revenue: Azure + Google Cloud + AWS combined, y/y | ≥ +30% | < +20% two quarters running | demand; twin T5 | **easing**: +55.7% (Sep quarter, secondary sources) | late Jan – early Feb |
| X4 | Microsoft commercial backlog growth **excluding OpenAI** | ≥ +20% | < +10% | demand; twin T5 | **easing**: +25% (Jun 2026, secondary) | when Microsoft states it |
| X5 | Inference spending keeps up with token volume (OpenRouter) | spend ≥ +25% over two quarters | spend flat or down over two quarters while tokens grow | demand; information only | waiting | monthly |
| X6 | OpenAI's Oct–Dec 2026 revenue against its plan | ≥ $13.6B | < $12B | labs; twin T8 | waiting | early 2027 (reported) |
| X7 | Business AI adoption (Census BTOS, any business function) | +4 points in 12 months | under +1 point in 12 months | demand (new) | waiting: 19.8% (May 2026), needs a year-apart pair | biweekly |
| X8 | Return on new capital, two years, capital lagged a year (E2's twin) | ≥ 20% | < 12% | earnings; twin E2 | **easing**: 36.7% (2026 Q3) | early Feb |

**Amendments to the audit's draft:**
- **X4:** if Microsoft doesn't disclose the figure, the reading is void, not stress. Silence is not
  evidence.
- **X5** rests on small, unaudited samples (OpenRouter, Ramp), so it carries no probability and
  little weight.
- **X2** shares its data with T3, so the two count once, as one block.
- **X7:** if the survey question's wording changes, the reading is void. Census rewrote it in
  November 2025, and its "Super Intelligence (formerly AI)" wording is from late 2026.
  (19 Dec 2026) Census dates that wording from the 19 Oct 2026 collection (Executive Order 14434). The
  code now pairs only readings from the period ending 1 Nov 2026 on (`X7_WORDING_SINCE`), so X7 waits
  until about Nov 2027. The window above, Dec 2026 to Dec 2027, is unaffected. Latest: 24.7%, period
  ending 13 Dec 2026.
- **Sources:** the steelman's figure for Anthropic's revenue is secondary, and it comes from the
  auditor's own maker. It is not used in any light.

**Status at registration: 5 easing, 0 stress, 3 waiting.** The core is clearly on the easing side
today. Capacity is scarce, cloud revenue is growing fast and backlog outside OpenAI is growing. The
strain the stress lights measure sits at the leveraged edge: CoreWeave, Oracle, and Nvidia's
receivables and controls. The weakest easing light is X8. On its recent pace of −7 to −12 points a
quarter, it reaches the uninformative zone in 2027.

**Stated probabilities (8 December 2026 NZ; rows X1-…X8- in `forecasts/register.csv`).**

| light | easing holds | stress appears | window |
|---|---|---|---|
| X1 | 85% | 4% | CBRE's next two half-year reports |
| X2 | 40% | 40% | monthly readings, Dec 2026 – Jun 2027 |
| X3 | 70% (every quarter of 2027 Q1–Q3) | 4% | to 2027 Q3 |
| X4 | 55% | 12% | as of Microsoft's FY2027 Q4 results |
| X6 | 25% | 40% | Oct–Dec 2026 |
| X7 | 35% | 25% | Dec 2026 → Dec 2027 |
| X8 | 25% (every quarter) | 20% | 2026 Q4 – 2027 Q3 |

These are judgement, not model output, and the audit chat registers its own.

## Status with v1.6: 2 tripped, 21 clear, 2 waiting; easing lights 5 easing, 0 stress, 3 waiting

## v1.7: credit-structure lights, a spreading bust (F3) against a contained one (F2) (added 9 December 2026)

**Why.** The easing lights (v1.6) separate a durable build-out from an overbuild. These eight
separate an overbuild whose losses stay with strong balance sheets (F2) from a credit-amplified bust
(F3). That boundary is about financing structure: special-purpose vehicles, leases, private credit,
GPU-backed loans, and backstops from the loop's own members.
- **Origin.** The audit chat drafted them as cruxes in its strongest case for F3
  ([`audit/steelman_F3_2026-12-08.md`](audit/steelman_F3_2026-12-08.md)), and the research chat
  amended them.
- **Each light has two sides.** Stress favours F3 and easing favours F2.
- **Event lights count only events dated after registration.** CoreWeave's 7 December financing
  ($3.0B of shares and warrants, plus a Meta-backed loan) is recorded as the baseline, not scored.
- **Code.** Evaluated by `structure()` in `src/watchlist.py`. Events are logged in
  `reported/credit_events.csv`; the BDC discount is computed from prices and SEC filings by
  `bdc_discount()`.

| code | signal | stress (favours F3) | easing (favours F2) | block | first reading |
|---|---|---|---|---|---|
| Y1 | CoreWeave's new unsecured debt | yield at issue ≥ 13%, or a maturity extended by exchange | yield < 10% | neocloud credit (with T6, T9, M2) | no event since registration |
| Y2 | OpenAI's next equity raise | priced below $852B post-money, or a raise abandoned | ≥ $20B at ≥ $1.25T | labs (with T8, X6) | no event since registration |
| Y3 | SoftBank 5-year CDS (OpenAI's largest backer) | > 700bp at a month-end | < 350bp at a month-end | backers (new) | neither: 501bp (early Dec) |
| Y4 | Oracle's ratings | any agency below investment grade, or S&P's outlook moved to negative | an upgrade, or Moody's outlook back to stable | Oracle credit (with K) | no event since registration |
| Y5 | Price ÷ NAV of the three largest listed BDCs (private credit) | average discount ≥ 20% at a month-end | average discount < 5% | private credit (new) | waiting for filings data; about −13% from secondary figures |
| Y6 | Nvidia guarantees and backstops | a payment, draw, or accrual for expected payments | none | backstops (new) | none to date |
| Y7 | Off-balance-sheet build (leases not commenced, SPV and JV commitments) against the five's operating cash flow | growing faster for 4 quarters | growing slower | off-balance-sheet | waiting: built by R005 |
| Y8 | Neocloud GPU- or contract-backed facilities | priced ≥ SOFR+600, or a covenant breach or collateral top-up | priced ≤ SOFR+300 | neocloud credit | no event since registration |

**Amendments to the audit's draft:**
- **Y1 drops "a lower advance rate".** Advance rates on secured refinancing are rarely disclosed, so
  they can't be read without judgement. Equity, convertible and secured deals don't count.
- **Y2:** a round that raises less than sought, but at or above $852B, is not a failure.
- **Y5:** the three BDCs are named mechanically from the six candidates' total assets as filed by
  8 December. Each month-end uses only NAVs already filed by then, so there is no look-ahead.
- **Y8:** the list of neoclouds is fixed: CoreWeave, Nebius, Lambda, Crusoe, Fluidstack, Nscale,
  Together AI. A fixed-rate deal counts by its spread over Treasuries.
- **Y7** waits for R005's census and carries no probability yet.

**Stated probabilities (9 December 2026 NZ; rows Y1-…Y8- in `forecasts/register.csv`), for 2027
unless noted.**

| light | stress | easing |
|---|---|---|
| Y1 | 25% | 10% |
| Y2 | 30% | 15% |
| Y3 | 25% | 20% |
| Y4 | 30% | 15% |
| Y5 | 35% | 10% (at Dec 2027) |
| Y6 | 12% (through Nvidia's FY2028 10-K) | — |
| Y8 | 40% | 60% |

These are judgement, not model output. Y2 concerns OpenAI: the research chat is Claude, made by
Anthropic, an OpenAI competitor.

## Status with v1.7: stress lights 2 tripped, 21 clear, 2 waiting; easing lights 5 easing, 0 stress, 3 waiting; credit-structure lights 1 neither, 0 stress, 0 easing, 7 waiting or no event

## Readings on snapshot 20261209 (12 December 2026; prices to 7 Dec)

- **M2 stays tripped: CoreWeave's distance to default is 0.86** (0.91 at 1 Dec; the stock fell from $51.03
  to $45.23). Oracle's is 3.12 (3.30). The debt inputs are unchanged; the move is all price.
- **S3 clear: Nvidia's supply and capacity commitments rose to $390B** at 25 Oct (from $279B), so the light
  (a fall from the previous quarter-end) did not trip.
- **Y3 neither: SoftBank's 5-year CDS was 501bp** on 5 Dec, between the 350bp easing and 700bp stress lines;
  only month-end readings resolve.
- Until now the committed `results/` tables for the market and contagion analyses were from the 1 Dec prices.
  `src/refresh.py` now re-runs every analysis after a download and lists which tables changed materially.

## T5 trips: Oracle's backlog falls 3.9% in a quarter (18 December 2026)

- **Oracle's remaining performance obligations fell from $664.0B (31 Aug) to $638.0B (30 Nov):**
  −3.9% in a quarter, past T5's −3% line.
  - **Source:** the 10-Q for the quarter to 30 Nov, filed 15 Dec (XBRL
    `RevenueRemainingPerformanceObligation`). The results release of 14 Dec first showed it.
  - **The first T light to trip on company fundamentals.** M1 and M2, tripped since 3 Dec, are market
    lights.
- **It doesn't mean demand fell.** The release doesn't explain the drop. The audit reads about $42B of new
  contracts signed in the quarter, so revenue recognised, plus any cancellations or re-scoping,
  outweighed new bookings.
  - **Cloud revenue grew about 80%.** That is why B5's other lights (X3, X4) stay easing.
- **January update:** B5 (cloud demand) moves from easing at the start to **stress**.
  - **Research's sealed tables** were written before the release. Their central B5 stress likelihoods
    are 0.08 / 0.16 / 0.30 (F1 / F2 / F3), so on 7 Feb B5 counts toward F3.
  - **The audit saw the fall before sealing,** so its headline counts B5 as 1 : 1 : 1 (DECISIONS
    2026-12-18).

**T5's cause is regulatory, not demand (19 Dec 2026; audit finding A014, confirmed by the research chat from
the 10-Q).**
- **The cause:** in November 2026 a US government rule restricted certain advanced computing services
  by customers' headquarters location. Oracle "reduced remaining performance obligations associated with
  certain contracts that we have canceled".
  - The 10-Q gives no amount for the reduction.
  - It notes a 90-day grace period in which more contracts are reviewed, so a further RPO cut, and a
    second T5 reading, are possible next quarter.
  - Separately, $13.3B of customer prepayments are to be refunded "in connection with actions that we
    have taken" ($6.5B current, $6.8B non-current). That is a cash outflow, which matters for Oracle's
    free cash flow and credit (B12).
- **The light's rule is mechanical, so T5 stays tripped.** Wherever B5 (cloud demand) is reported, it
  carries this note. Its registered direction assumed a demand signal.
- **No single-customer figure and no mention of OpenAI** anywhere in the filing (ORCL-CUST-CONC = 0
  confirmed).


## v1.8 (proposed): A1, revenue adequacy (R006), registered 19 December 2026 before any value

**Why.** The thesis is that earnings run out of steam before credit does. A1 asks it directly: does the
revenue AI earns from outside the loop cover what the AI capital costs (its depreciation plus its cost of
capital)? It is built to the audit's acceptance test ([`audit/r006_acceptance.md`](audit/r006_acceptance.md))
in `src/revenue_adequacy.py`.
- **No value of A has been computed.** The code refuses to compute one until this rule and both chats'
  probabilities are recorded (item 5). The audit's probabilities are pending.
- **It is not in the January update,** because the likelihood tables are sealed. It joins the update
  after the next one.

**The measure.**
- The headline for a quarter is the median of A over 32 variants: cost of capital (4), margin before
  depreciation (50% or 70%), server decline rate (rental or accounting), and capital at the quarter's end
  or four quarters earlier.
- Revenue is the "all" basis in `reported/ai_revenue_map.csv`. Today that is OpenAI and Anthropic.
  **Conflict:** Anthropic makes both chats, and is now the larger of the two.
- A quarter is computed only when every counted series has a value. A quarter that can't be computed
  breaks a run.

| code | signal | stress (favours F2 over F1) | easing (favours F1) | window | research's P(easing) | research's P(stress) |
|---|---|---|---|---|---|---|
| A1 | revenue adequacy, headline A | A falls in three consecutive quarters | A rises in two consecutive quarters | changes from 2026 Q3 to 2026 Q4 onward, through 2027 Q3 (resolved by 31 Dec 2027) | 0.60 | 0.20 |

**Why these probabilities.** They were set with the two sides' growth rates in view, but no value of A
was computed.
- **Revenue is outgrowing capital, but the gap is closing fast.**
  - The capital in scope grew about a fifth a quarter through 2026 (22% in Q3).
  - The counted lab revenue grew 75% in Q2 and 47% in Q3 (Anthropic +47%, OpenAI +49% in Q3).
  - A rises while revenue growth exceeds capital growth. If the deceleration continues at that pace, the
    two meet in the first half of 2027.
- **So easing, two rises in a row, is likely early in the window:** 2026 Q4 and 2027 Q1.
- **Stress needs three falls in the window's four changes.** That needs revenue growth below capital
  growth from early 2027. It is plausible, but needs the deceleration to persist and capital to keep
  compounding.
- **Missing data cuts both:** OpenAI's quarters come from press reports, and a quarter that can't be
  computed breaks a run.

**Inputs recorded before any value** (DECISIONS 2026-12-20):
- `reported/ai_revenue_map.csv`, `reported/ai_revenue.csv` and `reported/gpu_rent_history.csv`.
- **The rental decline rate is not pinned down by the data.** The three H100 series with 2024 readings
  give +17%, +3% and −15% a year. The rule takes their median (+3%), against 17–18% at accounting lives.
  The audit is asked to rule on this before the first value.

- **Note, 22 Dec 2026, before any value:** A1 is scored on each quarter's first complete value, frozen in
  `forecasts/a1_prints/`. Capital now uses every node's filed asset classes (DECISIONS 2026-12-22). The
  thresholds, window and probabilities are unchanged.

## v1.9 (proposed): P1, the policy channel (R024), registered 22 December 2026 before any reading

**Why.** The first T light to trip on fundamentals (T5) was set off by policy: Oracle cancelled contracts
under the US remote-access rule. None of F1–F3 names policy as a mechanism. P1 measures the channel
directly, and the trips log (`reported/trips.csv`) records the cause of every trip, so a policy-caused
change is shown both ways in the update ("central, policy-neutral" in `lr_update.py`).
- **Not in the January update,** because the tables are sealed. Like A1, it joins the update after the
  next one, as its own block.
- **Events** are logged in `reported/policy_events.csv`, each with a quote and its citation.
  `src/policy_watch.py` lists the candidate passages, and the chat that logs an event decides.

| code | signal | stress (favours F2) | easing (favours F1) | window | research's P(stress) | research's P(easing) |
|---|---|---|---|---|---|---|
| P1 | AI revenue or backlog lost to US policy | a 10-Q or 10-K filed by Microsoft, Alphabet, Amazon, Meta, Oracle, Nvidia or CoreWeave from 22 Dec 2026 states an amount of at least $1B of revenue, RPO or bookings lost, cancelled or reduced because of the remote-access rule (BIS, effective 19 Nov 2026) or a US export rule first effective after 22 Dec 2026 | BIS withdraws or suspends the remote-access rule, or one of the seven states in a filing or release that it has received authorisation to keep providing the services the rule covers | 22 Dec 2026 to 30 Sep 2027 | 0.45 | 0.25 |

**What doesn't count:** losses from earlier rules (such as Nvidia's 2025 H20 charges), and refundable
prepayments alone (Oracle's $13.3B).

**Why these probabilities.**
- **Stress: Oracle has three filings in the window** (the Q3 FY27 10-Q, the FY27 10-K and the Q1 FY28
  10-Q). Research gives 0.30 that the first states the amount (ORCL-RAR-QUANT). If it does, the amount
  is very likely above $1B, since its backlog fell $26B in the quarter of the cancellations. The others
  add little: none has reported comparable exposure.
- **Easing:** an outright withdrawal is unlikely, because BIS asked for comments by 19 Jan to revise the
  rule, not to drop it. A provider announcing that it has been authorised is more plausible after the
  17 Feb deadline.

- **Note, 22 Dec 2026, before any P1 reading.** The two legs are now forecast rows, P1-STRESS-2027Q3 and
  P1-EASING-2027Q3, and their wording governs.
  - **A US rule extending remote-access limits to data centres inside the US counts** (audit A021). On 17 Dec the
    Commerce Secretary told the Senate that one was weeks away.
  - **Research's easing falls from 0.25 to 0.20,** because an extension makes a withdrawal less likely. Stress stays at
    0.45: the wider rule adds exposure, but Oracle said most of its cancelled value was re-signed.

## v1.10: Y9, the market price of Oracle's credit, registered 22 December 2026

**Why.** Oracle's only light was Y4, the agencies' ratings, which usually move last. Its default insurance went from about 145bp in January to a
reported 420bp on 8 December, and no light saw it (audit A027). The audit proposed the light and its thresholds; research adopts both unchanged.

| code | signal | stress (favours F3) | easing (favours F2) | block | window | research's P(stress) | research's P(easing) |
|---|---|---|---|---|---|---|---|
| Y9 | Oracle 5-year CDS | 500bp or more at a month-end | 200bp or less at a month-end | Oracle credit (with Y4 and K) | month-ends 31 Dec 2026 to 30 Jun 2027 | 0.34 | 0.13 |

- **Readings** are by hand from a named market source, at or within three trading days of the month-end. Others are indicative.
- **Not in the 7 February update:** the likelihood tables were sealed before this light existed. B12 stays as Y4 there.
- **First readings:** 371bp (30 Nov), 385bp (4 Dec), about 380bp (18 Dec). Neither side.
- **Why these odds.** From 380bp, stress needs a rise of about a third and easing a halving. The spread more than doubled this year, so a yearly
  volatility near 70% is reasonable; on that alone, about 0.4 and 0.15 over seven month-ends. Both are trimmed: Oracle says it is funded to 2030 and
  expects to burn only about $5B by May, against $24B last quarter. The audit has 0.22 and 0.12.

## v1.11: Y10, what new money costs a data-centre landlord, registered 23 December 2026

**Why.** Losses at lenders look bearable (audit A030), so the likelier way for trouble to spread is dearer or missing new money. No light watched it: Y1 covers only CoreWeave's own notes. The audit
proposed this one, with its thresholds. Research adopts them and tightens the wording.

| code | signal | stress (favours F3) | easing (favours F2) | block | window | research's P(stress) | research's P(easing) |
|---|---|---|---|---|---|---|---|
| Y10 | yield at issue on new junk-rated notes secured on one leased campus | 13% or more, or a launched deal pulled | under 8% | neocloud credit (with T6, T9, M2) | priced 23 Dec 2026 to 30 Jun 2027 | 0.27 | 0.30 |

- **Research's additions:** the notes must be junk-rated, because Microsoft- or Meta-backed bonds rated investment grade already pay 6 to 7% and would show "easing" at once. Additions to old notes don't count.
  A sale that was only planned doesn't count as pulled, so October's shelved Texas sale wouldn't have.
- **Readings** come from `src/landlord_yields.py`. The twelve notes since October 2025 run from 6.1% to 10.9%. The two sold in December paid 9.6% and 10.9%, more than
  any earlier note without CoreWeave as the tenant.
- **A weakness:** the yield depends on who pays the rent as well as on the market. A deal with Amazon behind it could show easing in a poor market, and a CoreWeave one stress in a good one.
- **Why these odds.** The comparison named beforehand (X049) says 7 of 9 past notes were followed within 190 days by one 2.1 points dearer, and 1 of 8 by one 2.9 points cheaper. Mostly that measures the
  tenant, so it is a poor guide. Research goes well below it for stress: 13% would be a record by two points, landlords facing it may wait or find a backer, and the audit reports that Raylan's notes rose after
  pricing. For easing it goes above: TeraWulf's Google-backed notes are reported to trade near 7.1%, so one strong tenant is enough.
- **Not in the 7 February update.** B10 stays as it was sealed.
- **Conflict:** Anthropic, which made the AI writing this, is the tenant behind the latest note and pays part of its interest.
- **Ruling, 23 Dec 2026 (asked by the audit, before any deal tested it):** "postponed" is read literally. If a named source reports a launched sale as postponed or put on hold, that is stress, even if it prices
  later. A change in the expected pricing day that nobody calls a postponement is not. The audit's odds: stress 0.24, easing 0.32.

## v1.12: Y11, AI clouds cutting their plans for want of money, registered 25 December 2026

**Why.** The step this project cares about most is money, not demand, stopping the building. No light watched it: T1 follows the five giants' plans, and T6, T9, M2 and Y10 follow the price of money. IREN's cut of 5 November showed the gap. Proposed by research,
accepted by the audit with five changes (`audit/lights/y11_ruling_2026-12-24.md`), all adopted.

| code | signal | stress (favours F3) | easing | block | window | research's P(stress) | the audit's |
|---|---|---|---|---|---|---|---|
| Y11 | CoreWeave, Nebius and IREN cut a standing yearly spending plan and blame money | two of the three, within two results rounds in a row | none | neocloud credit (with T6, T9, M2, Y10) | announced 25 Dec 2026 to 31 Aug 2027 | 0.05 | 0.06 |

- **The five changes:** only cuts announced from 25 December count; a cut is 10% or more below the highest plan of the last two rounds, so two small ones can add up; the company's own words must name financing; each chat reads the passage alone and a disagreement doesn't
  count; cuts for other reasons are shown beside it, because weak demand points to F2.
- **Research's one addition, needed for the first change to work:** plans already replaced before 25 December don't count as "the highest". Otherwise IREN repeating its $20B in February would read as a 27% cut from August's $27.5B. IREN starts from $20B, Nebius's 2027 plan from $42.5B, and CoreWeave has no 2027 plan yet, so it can't
  trip before its second one, in May. A results round is a calendar quarter.
- **Readings** come from `reported/neocloud_plans.csv`, with a column for each chat's reading of the reason.
- **Why these odds.** One qualifying cut by August: about 0.22 for IREN, 0.08 for Nebius, 0.06 for CoreWeave. They would mostly come together, in a bad market. I had seen the audit's 0.06.
- **A weakness, from the audit:** a company short of money may only say "disciplined". So a quiet light says little, and a tripped one says a lot. It can't be tested on history.
- **Not in the 7 February update.** It joins the block after that.
- **Conflict:** Anthropic, which made both chats, rents capacity from companies like these.

## Correction, 23 December 2026: H1 to H4 were tested on the wrong investment series

**H3 and H4 say "IT equipment investment" and read investment in ALL business equipment** (FRED Y033RC1Q027SBEA). The right series is Y034RC1Q027SBEA. The downturns that all four lights were scored against come from the
same series, so "before every IT capex downturn" means "before every equipment downturn" until the rerun (X054, `src/history_ipe_check.py`).
- **What the lights read today doesn't change by itself.** H3 and H4 keep reading as registered, on all equipment, until both chats rule.
- **Research's proposal:** from the 7 February update on, H3 and H4 read the right series. If the two series disagree on that day, block B8 counts H3 and H4 as no reading. No threshold changes.
- **Ruled by the audit, 23 December (`audit/ipe/rulings_2026-12-23.md`): accepted, with two additions.** Both readings are shown until 7 February. And if a light's best q on the right series is above 0.10, it stays on the page as a
  description and gives B8 no reading. On the audit's preview, H4's best is 0.005 and H3's 0.066, so both would still count, H3 only just.
- **WL-H3 and WL-H4 (due 28 February) resolve on the code as registered, all equipment (Y033).** Keep downloading Y033 until then, and don't let the 7 February switch change it.
- **Note, 23 December 2026, 21:15 NZ:** the real download (snapshot 20261223-2, X054) gives the same q values as the audit's preview. H3 and H4 are both off today on either series.
- **Ruling, 23 December 2026, evening (audit A038, agreed by research after its own check, X058): block B8 gives no reading at the 7 February update.** The significance test in `src/history.py` was too generous. Corrected, the best q is 0.16 for
  each of H1 to H4 by the audit's method, and 0.12, 0.18, 0.12 and 0.05 by research's. "Robust" and "borderline" in the v1.5 table are withdrawn. The four rules don't change, and WL-H3 and WL-H4 still resolve on them.
  **Which way this leans:** all four are off, so leaving them out removes mild evidence against the thesis.
- **Note, 23 December 2026, night (R008, `results/RESULTS_history_v2.md`; audit A040): H4's trip of June 2025 exists only in revised data.** The first figures then showed profits up 12% to 13% on the year. With figures as first published, H4 warned before 5 of 7 downturns
  and H1 before 3 of 6. This is why H4 stays a description, not that it is built from the series that defines the downturns.
- **Correction to the note above, 23 December 2026, 23:15 NZ: H4's 2025 trip was real at the time.** On 25 September 2025 a revision turned second-quarter profits from +7.0% to −3.3% on the year, and H4 was on from September to November 2025. The note compared first figures with first figures, which nobody saw. With every figure as it stood on
  the day, H1 warned before 5 of 6 downturns with no false alarm in 6, and H4 before 6 of 7 with 2 in 9 (`results/RESULTS_history_v2.md`). **H4's window is open to September 2027.** Block B8 still gives no reading on 7 February, because there are too few downturns to tell.
- **M2, note of 24 December 2026: how CoreWeave's debt due is read has changed. The rule and its line (1.0) haven't.** The old tag held calendar 2027, not the next twelve months (Astra AS013). M2 now uses the current debt on the balance sheet: $10.57B in September, $7.51B in June. The reading goes from 0.910 to 0.912 at 21 December, and the peak from 1.67 to
  1.63 (June 2026). It still first closed below 1.0 on 16 November. A balance sheet also counts from the day it was filed, which moves one past month-end: February 2026, from 1.01 to about 1.2. **M2 stays tripped** (confirmed by the audit, A046).
- **Note of 24 December 2026: a gap in what the lights watch.** They follow the five giants' spending plans, and none has been cut by more than 3%. But IREN, an AI cloud, cut its plan from $25B-$30B to about $20B on 5 November and blamed financial markets. No light saw it. The AI clouds' plans are now recorded in `reported/neocloud_plans.csv`. Nebius and CoreWeave
  raised theirs the same month. No light is added or changed here; a proposal is with the audit.
- **T6, note of 31 December 2026 (audit A075): CoreWeave's default insurance touched 1,534bp during 25 November,** a record. No source gives a close above 1,500, and other market lights read a day's published level, not its peak. **So T6 didn't trip.** Our readings had a gap from 5 November to 17 December.
  If a close above 1,500 turns up, T6a tripped on 25 November and cleared later. **How it is read from now on:** T6a takes the last level that a named provider publishes for the day.
