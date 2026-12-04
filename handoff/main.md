# Research chat status (written only by the research chat)

Updated 2026-12-05 (session after the 2026-12-04 audit). Read `HANDOFF.md` first.

## What the project is

A statistically careful measurement of fragility in the AI / data-centre capital cycle: the
circular flow of money between AI labs, hyperscalers, neoclouds and Nvidia. The aim is not to time
a top, but to know how close dot-com-style conditions are, through measured fragility and
pre-registered warning lights. Nothing here is investment advice.

## Where things stand (data snapshot 20261202)

- **Watch list:** 2 tripped (M1, M2), 21 clear, 2 waiting for data (`WATCHLIST.md`, v1–v1.5).
  - M1 (AI stocks suddenly moving as one) marks the November sell-off. Its back-test says it
    follows falls; it does not predict them.
  - M2 (CoreWeave's distance to default 0.91, or 0.82 with leases) comes from its new debt.
- **The pressure points:**
  - The hyperscalers add capital far faster than revenue (revenue per dollar of capital −53%
    since 2021, margins up).
  - The return on new capital is at most 15%, near a 10–12% hurdle.
  - Locked-in depreciation is +$82B next year at flat capex.
- **The weak joint:** Oracle, with ~$332B of OpenAI backlog (4.6× its revenue) and new capital
  earning at most 6% before tax. CoreWeave is already below a distance to default of 1, with 79%
  of its $47.5B debt repricing within a year.
- **Evidence against the thesis:**
  - OpenAI's Q3 revenue was ~$10B (+49%), and its 2026 plan is within reach.
  - Every economy-wide signal (orders, IT investment, profits, credit) is accelerating, not
    turning.
  - But all of those were also off in the year before the 2000 peak (History v1).
- **Nvidia:** its guidance needs ~$1.4T of 2027 hyperscaler capex against $1.1–1.2T forecasts. It
  shows late-boom signs (cash conversion 0.80, receivables, accruals, commitments $279B), but no
  bust signs yet.
- **Forecast record** (`SCORECARD.md`): Brier 0.53, n = 2; both misses under-estimated stress.

## Waiting on data (scheduled)

- **Nvidia's Q3 FY2027 10-Q** (legal deadline 4 Dec 2026; not filed as of the 4 Dec check).
  When it lands:
  1. The founder runs `fetch_data.py`, which now saves a snapshot automatically.
  2. Update the `filing_notes.py` patterns.
  3. Add the new supply-commitment figure to `reported/watchlist_readings.csv`.
  4. Run `seller_quality.py` and `watchlist.py`.
  5. Score P1–P6 and S1–S4 in a new file (`PREDICTIONS_nvda_q3fy27_SCORED.md`) and in
     `SCORECARD.md`.
- **TSMC's November revenue** (~10 Dec) goes into `reported/watchlist_readings.csv`.
- **Oracle's November quarter** (mid-Dec) is the first Oct–Dec reading for E1b.
- **Microsoft, Alphabet, Amazon and Meta** (late Jan to early Feb): E1a, E2 and H3/H4. Then score
  the E1/E2/H probabilities.

## Next research (in order; log each in `experiments/log.csv` before running)

1. **Easing lights.** Pre-registered evidence *against* the thesis: OpenAI hitting $13.6B in the
   December quarter, return on new capital rising, Nvidia cash conversion back ≥ 0.9, CoreWeave
   distance to default back above 1.5. All 25 lights now detect stress only (audit bias check).
2. **Oracle's funding cost against its return on new capital.** Its November notes carry 7–8.65%
   coupons, against at most 6% pre-tax on new capital (18% lagged). That is negative carry at the
   weakest joint.
3. **OpenAI's payments to suppliers ÷ its revenue,** each quarter. Microsoft alone booked ~$10B
   from OpenAI against ~$10B of OpenAI revenue in Q3.
4. Used-GPU prices (a test of six-year lives).
5. Power constraints.
6. The AI share of US GDP growth.
7. Token price deflation against usage.
8. Retail speculation gauges.
9. Hidden leverage (leases not commenced, data-centre joint ventures).

## Questions for Audit

Opening agenda (2026-12-05); the audit chat answers in `audit/STATUS.md` under "For Research":
1. **Reproduce independently.** Starting from snapshot 20261202 (`python src/snapshot.py verify
   20261202`), re-run the tests and every script, and compare with `results/`.
2. **Pre-registration integrity.** Check that no threshold, stated probability or prediction was
   changed after its data was seen (git history of `WATCHLIST.md`, `src/watchlist.py`,
   `PREDICTIONS_nvda_q3fy27.md`, `SCORECARD.md`).
3. **Review the designs most open to bias:**
   - `history.py`: event definitions, scoring windows, the circular-shift null, the
     trial-count honesty in X015
   - `contagion.py`: anchoring of the shock, built vs unbuilt capacity, Oracle's 50% OpenAI share
   - `returns.py`: the upper-bound reading, the hurdle band
4. **Look for claims in `results/RESULTS_*.md` that no script produces.**
5. **Say what the project is missing** that would change the conclusion either way.

## How data gets in

The research chat's workspace cannot reach Yahoo, the SEC or FRED. The founder runs, on the Mac:

    conda activate quant
    cd ~/Desktop/AI-capital-cycle-fragility
    python src/fetch_data.py --sec-contact "Name email"

This fills `data/` (git-ignored) and saves a frozen copy in `data/snapshots/<date>/`, with its
manifest in `data_manifests/` (tracked; commit it with the next push). The research chat reads the
data through the connected folder, commits locally as Justins10000x, and moves stale
`.git/*.lock` files aside. The founder runs `git push`.

## Working rules

- A number goes in a write-up only if a script in `src/` produces it. Simulation and
  data-handling claims are enforced by `tests/` (`pytest -q`).
- Quarterly SEC figures are derived from year-to-date filings and reconciled to the 10-K totals
  on every run. "n/t" means not tagged, never zero.
- Thresholds and predictions are stated before the data is examined. State limits next to every
  result. Every result names its data snapshot.

## Known loose ends

- `src/bubble_detection_demo.png` is an untracked stray copy; safe to delete.
- Hyperscaler debt tags differ by company; compare each with its own past only.
- The hyperscalers' 9–10 Nov 2026 data files were not preserved (snapshot 20261109-partial has
  Nvidia and CoreWeave only).

## History of results (chronological; each has a write-up in `results/`)

1. **Price tests alone are unreliable** (`docs/REFEREE_REPORT_v2.md`, `RESULTS_v3.md`). The
   v2 monitor was withdrawn: its null over-rejected and it tested price, not valuation.
2. **Nvidia shows no valuation bubble relative to revenue** (`RESULTS_v31.md`): no explosive
   episode in price / trailing revenue since 2012 (p = 0.20). A pre-registered out-of-sample
   replay through the 5 Nov 2026 sell-off passed. The price-only verdict flips with the
   sample start date and should not be trusted.
3. **So the question moved to the revenue** (`RESULTS_circular_v1.md`): Nvidia's stakes plus
   guarantees rose from ~2% to 66% of a year's revenue in twelve months; investment gains
   were 23% of pre-tax profit in the April 2026 quarter; CoreWeave funds ~3/4 of its capex
   externally.
4. **The hyperscalers now outspend their cash flow** (`RESULTS_hyperscalers_v1.md`): combined
   capex 116% of operating cash flow in 2026 Q3; four of five above 100%.
5. **But they pre-funded it** (`RESULTS_runway_v1.md`): ~$563B liquid vs a ~$30B/quarter gap;
   Alphabet and Meta stopped buybacks; Amazon (~5 quarters) and Oracle (~7) are tightest.

6. **The filing notes corrected item 3** (`RESULTS_filing_notes_v1.md`): $105B of the
   guarantees is for an OpenAI affiliate and not in force until fiscal 2029; deployed
   exposure is ~33% of revenue. Nvidia now commits to buy capacity from AI clouds that buy
   its products ($36B).

7. **The demand end** (`RESULTS_labs_openai_v1.md`): on OpenAI's reported plan, compute
   exceeds all revenue and $156B more must be raised even on plan; slower growth means
   hundreds of billions more, or lost revenue for its suppliers. Reported data lives in
   `reported/` with sources, never mixed with filed data.
8. Predictions for Nvidia's Q3 FY2027 10-Q are pre-registered in
   `PREDICTIONS_nvda_q3fy27.md`; score them in a separate file, never edit the original.

9. **Rate stress** (`RESULTS_rate_stress_v1.md`): rates are a stress setting, not the thesis;
   they bite only where earnings don't cover interest (CoreWeave, then Oracle).
10. Nvidia's Q3 FY27 10-Q was delayed after Jensen Huang's resignation (12 Nov); score the
   predictions once it is filed (legal deadline ~4 Dec). Watch days-sales-outstanding: 45 → 60
   → 64 days over the last three quarters.

11. **Watch list** (`WATCHLIST.md`, `src/watchlist.py`): 12 pre-registered warning lights.
   Update `reported/watchlist_readings.csv` and `reported/capex_guidance.csv` as readings arrive
   (each with source and grade), then run the script. Never edit thresholds; add a dated version.
   Next readings: Nvidia 10-Q (~4 Dec), TSMC November revenue (~10 Dec), Oracle (mid-Dec),
   Microsoft/Meta/Alphabet/Amazon (late Jan to early Feb).
   **v1.1 (21 Nov 2026)** added E1a/E1b, the earnings squeeze (operating income down y/y while
   depreciation rises), computed from SEC data. Stated probabilities for the Oct-Dec 2026
   quarter (E1a 10%, E1b 15%) are in WATCHLIST.md; score them in a separate file in February.
   **v1.2 (24 Nov 2026)** added E2: the five's return on the last year's new capital below 12%
   (14.6% now). Stated probabilities: 20% on the Oct-Dec quarter, 55% by Jul-Sep 2027.

12. **Depreciation** (`RESULTS_depreciation_v1.md`, `src/depreciation.py`): stated server
   lives are not what props up hyperscaler profit (a 4-year life costs 3-8% of operating
   income), but Oracle (~a fifth) and CoreWeave (loss deepens to ~-$2.8B) are exposed. The
   pressure is timing: at flat capex, depreciation rises ~$82B next year, about all of last
   year's $91B profit growth. Re-run after each round of filings; the "capex flat" projection
   is the model's first out-of-sample test. Stated lives are in `reported/useful_lives.csv`.

13. **Returns on capital** (`RESULTS_returns_v1.md`, `src/returns.py`): the five's pre-tax
   return on physical capital fell from 74% (2021) to 41%; on the last year's new capital at
   most 15% (upper bound), just above an assumed 10-12% hurdle and falling for eight quarters.
   Next year at flat capex needs $69-82B of profit growth (last year $91B). Oracle (6%) and
   CoreWeave (negative) are below the hurdle. Candidate light v1.2: that 1-year figure below 12%.

14. **Sellers** (`RESULTS_sellers_v1.md`): the returns decline is all capital outrunning revenue
   (margins rose). Nvidia's revenue tracks the five's capex at a stable 0.49-0.55; its FY2028
   guide needs ~$1.4T of 2027 capex vs $1.1-1.2T forecast. Late-boom signs at Nvidia (cash
   conversion, receivables, accruals, commitments $279B); no bust signs yet. Watch list v1.3 adds
   S1-S4 (probabilities for the Oct-quarter 10-Q in WATCHLIST.md). When the 10-Q lands: add the
   new supply-commitment figure to `reported/watchlist_readings.csv`, re-run the fetch, then
   `seller_quality.py` and `watchlist.py`, and score S1-S4 with the Q3 FY27 predictions.

15. **Market v1** (`RESULTS_market_v1.md`, `src/market.py`): CoreWeave's Merton distance to
   default 1.10 (peak 1.67 in June); breadth narrowed 2023-25 and turned up in 2026. Watch list
   v1.4 adds M1 (AI-basket absorption ratio shift >= +1, registered before the data was ever
   downloaded) and M2 (CoreWeave distance < 1.0). `fetch_data.py` now also downloads the 11-name
   AI basket and long FRED histories (`data/hist_*.csv`; IDs not live-checked) for testing the
   lights on past booms, which is the next research step.

16. **First market readings (3 Dec 2026):** M1 and M2 tripped (watch list 2 tripped, 17 clear,
   2 waiting). M1's back-test says it follows sell-offs in this basket; M2 is driven by
   CoreWeave's new debt. `SCORECARD.md` scores every stated probability when it resolves; add
   rows there, never edit the original statements.

17. **History v1** (`RESULTS_history_v1.md`, `src/history.py`): six light analogues tested on US
   data since 1986 against a circular-shift null with BH correction. Core capital-goods orders are
   robust (q = 0.01); credit, IT-investment deceleration and the profit squeeze are borderline;
   the chip-production (T2) analogue has no skill. All were off in the year before the 2000 peak,
   as now. Watch list v1.5 adds H1-H4 (2 tripped, 21 clear, 2 waiting). Next research: how a shock
   spreads through the loop (exposure map + OpenAI funding-shortfall simulation).

18. **Contagion v1** (`RESULTS_contagion_v1.md`, `src/contagion.py`): OpenAI exposure map and
   shortfall scenarios. Oracle is the concentration (~$332B OpenAI backlog, 4.6x revenue); raising
   half of the plan's needs = paying clouds 25% less = Oracle profit hit ~1/3 of operating income;
   Nvidia second round ~$28B. Exposures are reported (`reported/openai_exposures.csv`); update them
   as companies disclose. Not modelled: OpenAI's own-site chip purchases, behavioural knock-ons.
   Remaining research ideas: hidden leverage (leases not commenced, data-centre JVs), speculation
   gauges (loss-making IPOs, margin debt), Korea chip exports, Anthropic/xAI demand side.

19. **Audit (4 Dec 2026)** (`AUDIT_2026-12-04.md`): 82 tests pass on the repo's code; all scripts
   re-run on the 2 Dec data. Fixed pandas gap-filling (`fill_method=None`). Dated updates added for
   CoreWeave's September quarter. Lease-inclusive distance to default added. OpenAI Q3 revenue
   ($10B) added. Gap found: all lights detect stress; add pre-registered easing lights next.
   To reproduce the audit: copy the repo, create a venv with requirements.txt, run pytest and every
   `src/*.py`, then compare `results/*.csv`.

