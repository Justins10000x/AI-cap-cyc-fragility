# Handoff: where this project stands (4 Dec 2026)

Read this first if you are picking the project up in a new session.

## What the project is

A statistically careful attempt to measure fragility in the AI / data-center capital cycle.
Governing rule: characterise a regime with a stated error rate; never claim to time a top.
Nothing here is investment advice.

## What has been established (each with a write-up in `results/`)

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

## Working rules (keep these)

- A number goes in a write-up only if a script in `src/` produces it; simulation and
  data-handling claims are enforced by `tests/` (82 tests, `pytest -q`).
- Quarterly SEC figures are derived from year-to-date filings and reconciled to the 10-K
  totals on every run (`circular_funding.reconcile`).
- "n/t" means not tagged in the SEC data, never zero.
- Detection code is frozen at v3; predictions are stated before data is examined.
- State limits next to every result.

## How data gets in

The assistant's workspace cannot reach Yahoo, the SEC or FRED. The user runs, on their Mac:

    conda activate quant
    cd ~/Desktop/AI-capital-cycle-fragility
    python src/fetch_data.py --sec-contact "Name email"

which fills `data/` (git-ignored). The assistant reads it through the connected folder.
Commits are made locally as Justins10000x; the user runs `git push`.
After a commit made through the linked shell, stale `.git/*.lock` files must be moved aside.

## Next steps, in order (updated 24 Nov 2026)

**Scheduled readings (do these when the data lands):**
- Nvidia's October-quarter 10-Q (legal deadline ~4 Dec): re-run the fetch, `circular_funding.py`,
  `filing_notes.py` (patterns will need updating), then score `PREDICTIONS_nvda_q3fy27.md` in a
  separate file.
- TSMC November revenue (~10 Dec) into `reported/watchlist_readings.csv`.
- Oracle's November quarter (mid-Dec): the first Oct-Dec data point for E1b; E1a and E2 need all
  five (early Feb). In February, score the E1/E2 probabilities in a separate file.

**Research, in order:**
1. **Market-implied fragility** (cheap, daily): how tightly AI stocks move together (absorption
   ratio), equal-weight vs cap-weight breadth (RSP/SPY, already downloaded), and distance to
   default for Oracle and CoreWeave. Needs more tickers in `fetch_data.py`.
2. **Test the lights on past booms**: do the analogues of our lights (supplier shipments,
   credit spreads, profits vs capital) lead the 2000 telecom/tech capex peak and later
   semiconductor busts, and how often do they false-alarm? Free FRED/BEA/Census series back to
   the 1990s. Needs new series in `fetch_data.py`.
3. **How a shock spreads**: exposure map between Nvidia, OpenAI, Oracle, CoreWeave, Microsoft,
   SoftBank, AMD; simulate an OpenAI funding shortfall through backlogs and revenue.
4. **Hidden leverage**: leases signed but not started, data-centre joint ventures (filing text).
5. **Speculation gauges**: share of loss-making IPOs (Ritter), margin debt, leveraged single-stock
   ETFs, insider selling. Then faster supply-chain data (Korea chip exports) and a running
   Brier scorecard across all stated probabilities.

## Known loose ends

- `src/bubble_detection_demo.png` is an untracked stray copy; safe to delete.
- Hyperscaler debt tags differ by company; compare each with its own past only.
