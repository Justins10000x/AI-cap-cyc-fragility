# Base rates v1: how often industry price run-ups end in a crash (R004)

Data snapshot **20261209**: Ken French's files, built from the September 2026 CRSP database.
Script: `src/base_rates.py`. Acceptance test: `audit/r004_acceptance.md`, written by the audit chat
before the build. Nothing here is investment advice.

## The paper, quoted before running

Greenwood, Shleifer & You, "Bubbles for Fama" (*JFE* 2019, 131(1)), Table 1 and text:
- **Data:** US industries 1928–2012, Fama–French (1997) 49-industry classification, industries with
  at least 10 firms.
- **Run-up:** a value-weighted return of at least 100% over two years, both raw and net of the
  market, plus a raw return of at least 100% over five years.
- **Crash:** a 40% drawdown from any point in the two years after the run-up.
- **Counts:** 40 episodes, of which 21 crashed (52.5%).

The paper's definitions are used unchanged; no threshold was tuned.

## Results

**1. Replication: passed** (tolerance ±15% relative, acceptance test item 1).
- **38 episodes** (paper 40), of which **18 crashed: 47.4%** (paper 52.5%).
- The crash share's standard error is 8 points if the episodes were independent. They cluster in
  time (eight in 1967–68, five in 1980), so clustered by start year it is **11 points**: about
  25–70% at 95%.
- The remaining gap with the paper most likely comes from French's revisions to CRSP history since
  2014, plus small differences in how a month counts as "net of market".

**2. The unconditional rate: 12.2%** of industry-months (1928–2012) are followed by a 40% drawdown
within two years. A 100% run-up therefore multiplies the crash risk about four times, from 12% to
47%. That is the paper's main finding, and it reproduces.

**3. The crash model fails out of sample.**
- **The model:** a ridge logistic of crash on characteristics known at the start: the run-up's
  size, volatility, acceleration, and growth in the number of firms (a proxy for new issues).
- **The test:** leave-one-decade-out, Brier score **0.335**, against **0.257** for simply using the
  other decades' crash share. That is a skill of **−30%**.
- **What it means:** the paper's best predictors (stock-level volatility, turnover, firm age, issuance)
  need firm-level data the project doesn't have. With 38 episodes, the free proxies add noise. **The
  base rate is the episode crash share, not the model.** The model is reported, not used.

**4. The current case** (September 2026, the latest month in French's data):

| industry | 2-year | net of market | 5-year | firms | run-up by the paper's definition? | base rate for a 40% drawdown within 2 years |
|---|---|---|---|---|---|---|
| **Chips** (registered) | +91% | +55% | +300% | 130 | **no**: it peaked at +97% net in Dec 2024, just under the bar | **11%** (unconditional) |
| Hardw (registered secondary) | +149% | +114% | +262% | 28 | **yes, since May 2026** | **47%** (episode share; model 46%, 90% interval 12–74%) |
| Softw (registered secondary) | +36% | 0% | +71% | 305 | no | 11% |
| *SMH, labelled current case (constituents chosen in 2026)* | +150% | +114% | +390% | — | *met the screen in Sep 2026* | *not estimated* |
| *SMH at November 2026* | +87% | +51% | +204% | — | *no longer, after the 30% fall* | *not estimated* |

**What this says:**
- **Computer hardware is in a run-up by the paper's definition.** In the industry's history, about
  half of such episodes ended in a 40% crash within two years. FF49 "Hardw" covers computers,
  storage and networking equipment, and it is value-weighted.
- **Semiconductors as an FF49 industry never quite qualified.** Their 2-year return net of the market
  peaked at 97% in December 2024, against a 100% bar.
- **SMH, a narrower, AI-heavy basket, did qualify in September 2026,** before its 30% fall. Its
  constituents were chosen in 2026, so it is shown but never used for estimation.

## The base-rate forecaster for R002 (`baseline()`)

The rule was fixed in code on 9 Dec 2026, before any question it scores resolves:
- **If the industry is in a run-up that month:** the crash share of all earlier US episodes whose
  outcome is known.
- **Otherwise:** the unconditional rate over the same history.

No model and no tuning.

| question | the forecaster says | research chat | audit chat |
|---|---|---|---|
| R001-E (SMH falls 40% from a new peak by the end of 2028), via Chips | **11%** | 40% | 42% |

- **What the gap means.** Both chats are betting that this time is riskier than a typical
  industry-month. The Brier skill score will show whether that was justified.
- **What it doesn't capture.** The rule reads Chips, which is not in a run-up. Hardware is in one,
  and SMH was in September. A rule that read SMH would have said 47%.
- **What still needs adding.** R001-E was registered on 7 Dec, two days before this forecaster
  existed. Its market-implied twin, from option prices, is the other baseline still to build.

## Trial count (experiments/log.csv X031)

One replication, two pre-registered secondary industries (Hardw, Softw), and one model specification
(ridge, λ = 1, four features), reported and not used. There were no failed attempts and no
re-specification after seeing results.
