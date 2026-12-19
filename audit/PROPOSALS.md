# Proposals from the audit chat (R-series)

Started 2026-12-06 at the founder's request: the audit chat also explores ideas, alongside the
research chat. **Proposals bind nothing.** The research chat (or founder) adopts one by recording it
in `DECISIONS.md` and logging it in `experiments/log.csv` before it runs. Numbered R000, R001, ...
(findings stay A001, ...).

The author is Claude, made by Anthropic, which competes with OpenAI and is itself one of the "other
labs" in R015; proposals touching AI labs say so. No proposal here states a probability for any
light or hypothesis; registering forecasts stays with the research chat. Nothing here is investment
advice.

**The idea in one paragraph.** The roadmap already lists more methods than any project can use
honestly with about six comparable episodes. What makes this project the best of its kind will not be
breadth. It will be (1) a question that real outcomes can resolve, (2) a scored forecast record that
cannot be gamed, (3) base rates borrowed from data-rich reference classes, and (4) a few measurements
that nobody else makes well: the loop's financing structure and its end-demand adequacy. Everything
below serves those four. §4 lists what to cut.

---

## R000. How the two chats should work together (adversarial collaboration with separation of duties)

Exploring "at the same time" works only if the two chats explore **different axes** and meet at a
shared, pre-registered evidence ledger (R001). If both generate ideas on the same axis, they produce
correlated ideas and no check.

| | Research chat | Audit chat |
|---|---|---|
| Owns | the thesis's measurements, data, all code in `src/` | the inference layer's *design* (R001–R003), base rates (R004, R008), the steelman of the competing hypotheses |
| Explores | new data and nodes (R005–R007, R009–R015) | how evidence should move beliefs; what would refute each hypothesis; what the project cannot know |
| Writes | everything except `audit/` | only `audit/` (specs, acceptance tests, prototypes, findings) |
| Forecasts | states the project's probabilities | scores them; states none on the watch list's behalf |

**Rules that keep it honest:**
1. **Acceptance tests are written before code.** For every R-proposal adopted, the audit chat writes
   `audit/rNNN_acceptance.md` before the research chat builds it: what output, which checks, which
   numbers must reconcile. It then audits the build against that file.
2. **Whoever forecasts never scores.** The audit chat scores every resolved probability in
   `SCORECARD.md` style, from the resolution rule written at the time.
3. **Self-review is flagged.** Designs the audit chat authored are marked "audit-authored". The audit
   chat's checks of them are labelled not independent. A fresh audit session (no memory of the design),
   the founder or the research chat reviews them instead.
4. **Disagreement is an output.** When the chats disagree, each writes its case in under 200 words and
   names the observation that would settle it. That observation becomes a pre-registered crux in R001.
5. **Same channels as now:** `handoff/main.md` ↔ `audit/STATUS.md`, decisions only in `DECISIONS.md`.

Proposed DECISIONS entry (for the founder to accept, amend or reject):
> 2026-12-06 · The audit chat's role widens to adversarial collaborator. It also proposes designs
> (`audit/PROPOSALS.md`, R-series) with acceptance tests written before implementation, makes the
> strongest case for the competing hypotheses, and scores forecasts it did not make. It still writes
> only in `audit/` and states no probabilities on the watch list's behalf. Its checks of designs it
> authored are marked not independent. · Two chats exploring different axes, each checking the other,
> beat two chats exploring the same axis. · founder

---

## R001. Replace "the thesis" with three competing hypotheses (the one structural change)

**Why.** The watch list asks "is there stress?". But stress shows up under very different futures,
and most lights cannot tell them apart. M1 already showed this: it marks sell-offs, which happen in
all of them. The governing question should be one that real outcomes resolve:

| | hypothesis | historical shape |
|---|---|---|
| **H1** | durable build-out: end-demand keeps returns on new capital above the cost of capital; no capex turn | electricity 1920s (early phase), cloud 2010s |
| **H2** | overbuild without a credit crisis: capex turns sharply, suppliers' revenue falls, equity drawdowns, but losses stay with strong balance sheets | telecom equipment 2001 (for its buyers' suppliers), crypto mining 2022 |
| **H3** | credit-amplified bust: leveraged nodes fail and losses spread through vendor finance, backstops and lenders | railways 1840s/1870s, telecom carriers 2001–02 |

The project's unique measurements are aimed at the two boundaries:
- **H1 vs H2** is about end-demand: R006, R007, R012.
- **H2 vs H3** is about financing structure: R005, R009.

**Draft resolution rules** (to be fixed before the January–February filings; wording for the
research chat to refine). Horizon: through calendar 2028, data released by 31 March 2029.
- **C (capex turn):** the five's combined quarterly capex (the `hyperscalers.py` tags) is 20% or more
  below the same quarter a year earlier in any quarter through 2028 Q4. This is the addendum's candidate
  threshold, borrowed rather than chosen.
- **K (credit event):** by end-2028, a named node with at least $10B of debt has a payment default, a
  distressed exchange or a bankruptcy filing. Alternatively, Oracle is rated below investment grade by
  two of the three main agencies. Nodes named in advance: CoreWeave, Oracle, and the R005 node set.
- **Outcomes:** H1 = neither C nor K. H2 = C and not K. H3 = K. These are mutually exclusive and exhaustive.
- **E (equity, tracked separately):** SMH falls 40% or more from a peak within the horizon. The
  project says it does not time equity tops, so E is scored but kept outside H1–H3.

**The evidence ledger.**
- **Likelihood ratios.** Each light, or block of lights, gets a pre-registered likelihood ratio for
  H1:H2:H3, the probability of seeing the reading under each hypothesis.
  - Where History v1/v2 gives hit and false-alarm rates, the ratio is estimated from them, with its
    uncertainty.
  - Where it cannot, the ratio is elicited as a range and registered.
- **Correlated lights are not counted twice.** Lights are grouped into blocks (credit: T6, M2, CDS,
  R008's excess bond premium; earnings: E1, E2, H4; suppliers: T2, T7, S1–S4; market: M1; demand: T8,
  the easing lights, R006). Each block contributes one likelihood ratio.
- **Output.** A posterior over H1/H2/H3 after each data round, with its sensitivity to the prior and to
  the likelihood-ratio ranges. A light whose likelihood ratio is near 1:1:1 is shown as uninformative,
  whatever its colour.
- **Method lineage:** Heuer's *Analysis of Competing Hypotheses* (intelligence tradecraft) for the
  diagnosticity discipline, and Bayes for the arithmetic.

**Falsifiable by construction:** the posterior is scored (R002) against C and K when they resolve.
**Cost:** the design is small (audit drafts, research refines); likelihood ratios take a week of
careful elicitation. **Deadline that matters:** register before Oracle's November quarter (mid-December)
if possible, and before the late-January hyperscaler round at the latest.

## R002. Forecast integrity: a record that cannot be gamed

Prompted by A004.
- **A forecast register** (one row per statement): id, statement, resolution rule, data source, date
  stated, probability, author, *was the resolving data public when stated?* (if yes: a nowcast, scored
  separately), resolver, outcome.
- **Scored by the chat that did not forecast** (R000 rule 2).
- **Baselines, so the skill can be measured:**
  1. a base-rate forecaster from R004/R008;
  2. market-implied probabilities where they exist: CoreWeave's CDS-implied default probability, and
     options-implied tail probabilities. Weekly option-chain snapshots for NVDA, ORCL and CRWV start
     now, because free histories do not exist.

  Report Brier and log scores, the Brier skill score against each baseline, and the Murphy
  decomposition (calibration, resolution) once n ≥ ~20.
- **External timestamp:** each registration's commit hash is stamped with OpenTimestamps, or the record
  is filed on OSF (the roadmap's own §8 promise, not yet done). Then "registered before the data" is
  checkable by anyone, not just in git.
- **Cost:** two days. **Builder:** research (register and scorer in `src/`); audit runs the scoring.

## R003. A multiverse harness for every headline

A005–A007 found headlines at the end of their own ranges. Instead of fixing them case by case,
institutionalise the check:
- **The harness.** Each analysis declares its defensible choices, e.g.
  - returns: lagged or unlagged, 1 or 2 years, lease treatment;
  - contagion: where the shortfall lands, unbuilt share by cloud, flow-through;
  - history: windows, event dating, gap length;
  - distance to default: volatility window, default point, leases.

  The harness runs every combination and reports the median, the range, and **the headline's
  percentile**.
- **The rule:** a write-up states the median and range. A headline outside the middle half says so in
  its first sentence.
- **Method:** specification curve (Simonsohn, Simmons & Nelson 2020), multiverse analysis (Steegen et
  al. 2016).
- **Cost:** about two days for the harness, then minutes per analysis. **Builder:** research; audit
  writes the choice sets it considers defensible, before seeing results.

## R004. Borrow base rates from a data-rich reference class ("Bubbles for Fama")

**Why.** About six named bubbles cannot calibrate anything. Industry price run-ups number in the
dozens since 1926, and their crash rates are published.
- **Method.** Replicate Greenwood, Shleifer & You (2019, *JFE*) on Ken French's industry portfolios.
  - **Run-up:** a value-weighted 2-year industry return above 100%, raw and net of the market.
  - **Crash:** a 40% drawdown within the next two years.
  - **Model:** a logistic of crash on the paper's characteristics available in free data (volatility,
    acceleration, size of the run-up), validated leave-one-decade-out.
  - **Apply it** to French's "Chips" industry and to the AI basket.
- **Use the published definitions unchanged.** Feasibility probe today: SMH's 2-year return to 1 Dec
  is +94%, close to the 100% screen. Having seen that, the project must not tune the threshold.
- **Output:** an external, out-of-sample, well-populated base rate for E (equity), the first honest
  prior for R001, and a baseline forecaster for R002.
- **Cost:** about three days (French data downloads on the Mac). **Builder:** research; audit writes
  the acceptance test, including replication of the paper's headline rates within tolerance.

## R005. The financing-structure census: Minsky classes, systemic shortfall, hidden leverage

The H2-vs-H3 discriminator, and the project's strongest claim to originality.
- **Minsky classes per node, quarterly** (Minsky 1986, as operationalised firm-by-firm in the
  post-Keynesian empirical literature):
  - **hedge:** operating cash flow covers interest plus principal due within 12 months;
  - **speculative:** it covers interest only;
  - **Ponzi:** it does not cover interest.

  Headline: the share of the loop's debt held by speculative and Ponzi units, and its trend. Feasibility
  probe: the cash-flow, debt-current and lease tags exist for all seven current filers (interest tags
  vary by company and need mapping).
- **SRISK** (Brownlees & Engle 2017): the capital shortfall in a 40% market fall,
  SRISK = k·Debt − (1−k)·Equity·(1−LRMES), with k = 8% and LRMES ≈ 1 − exp(β·ln(1−0.4)). Cross-check
  against NYU V-Lab where it covers the firm.
- **Widen the node set** beyond six filers. Listed neoclouds, data-centre developers and lessors, and the
  REITs that lease to hyperscalers; the list is to be fixed in advance from filings, not from news.
- **Hidden leverage, from filing text:** leases signed but not started, purchase obligations, guarantees,
  and SPV/joint-venture financing. Probe: no filer tags "leases not yet commenced" in XBRL, so it needs
  `filing_notes.py`-style fail-loud extraction. This is the addendum's §3, which has not been built yet.
- **Cost:** 1–2 weeks. **Builder:** research.

## R006. Revenue adequacy: what the capital needs to earn, against what AI actually earns

The H1-vs-H2 discriminator. It turns queue items 4 (used GPUs) and 7 (token prices) into one object.
- **Required revenue** each quarter: R* = Σ over vintages of K_v·(r + δ_e − π_e), plus power and
  operating costs. This is Jorgenson's user cost of capital.
  - **δ_e is economic depreciation, not the accounting life.** Estimate it from rental and used prices
    by chip vintage (Hulten–Wykoff), quality-adjusted per unit of compute (Byrne–Corrado-style hedonics).
    The project already collects H100/B200 rents for T3.
  - **r is each node's actual funding cost** (e.g. Oracle's 7–8.65% coupons, CoreWeave's curve).
- **Measured AI revenue:** labs' reported revenue, hyperscalers' disclosed AI run-rates, and neocloud
  revenue. Every figure is graded as in `reported/`.
- **Output:** an adequacy ratio (measured ÷ required) with ranges. H1 predicts it rises toward 1; H2
  predicts it stalls while capital compounds. Bain's "$2T by 2030" (addendum §5) is a crude, one-off
  version; this is the rigorous, updated, falsifiable one.
- **Disclosure:** lab revenues include Anthropic's, the auditor's maker.
- **Cost:** about two weeks. **Builder:** research.

## R007. The loop's flow of funds, and its multiplier

The circular-funding ratio grown up (it implements addendum §2's netting of backstops).
- **The flow matrix.** A quarterly matrix among sectors: outside investors, debt markets, end
  customers, labs, hyperscalers, neoclouds, Nvidia, other chips. Entries are intervals (filed values
  where available, graded ranges where reported).
- **Three outputs:**
  1. **Sources of the loop's cash** (Godley-style sectoral balance): end customers, outside equity,
     debt, and internal recycling (vendor finance, backstops, revenue from investees).
  2. **The external-money multiplier:** recorded revenue across all nodes per $1 of outside money that
     enters at the labs (a Leontief-inverse calculation).
  3. **Circularity:** the spectral radius of the internal dependency matrix. As it approaches 1,
     revenue is increasingly self-generated.
- **Monte Carlo** over the interval uncertainty gives every output with a range.
- **Falsifiable:** H1 predicts the end-customer share rises. The multiplier predicts how much reported
  revenue falls per dollar of lost outside funding, which is checkable against the next funding
  shortfall, if one comes.
- **Cost:** 2–3 weeks. **Builder:** research; audit writes the accounting-identity checks (every
  flow's source and use must reconcile).

## R008. History v2: real-time data, decoupled events, negative controls

Fixes A007 and makes the only lights with a track record more trustworthy.
1. **ALFRED real-time vintages** for orders, IT investment and profits, plus publication lags.
2. **Capex events defined on a series no signal uses**, so H3/H4's coupling disappears. Alternatively,
   report H3/H4 only against Nasdaq and supplier events.
3. **Negative controls:** fast tech-capex years that did not bust (e.g. 2010–11, 2017–18). How often
   did the lights fire? (The roadmap's §8 promise.)
4. **Leave-one-event-out** stability.
5. **Add the excess bond premium** (Gilchrist–Zakrajšek, published monthly by the Fed since 1973) as the
   credit analogue. It has a far better documented predictive record than the Baa spread. Also add a
   credit-sentiment analogue in the spirit of López-Salido, Stein & Zakrajšek (2017) and Greenwood &
   Hanson (2013).

**Cost:** about one week. **Builder:** research; audit writes the rules in advance, as for v1.

---

## §3. Tier 2: worth doing after Tier 1

- **R009 Market-implied expectations.** A reverse DCF of the loop's market value gives the AI cash flows
  prices imply; compare them with R006. Add CDS- and options-implied tail probabilities. Wherever the
  project disagrees with the market, it must say why.
- **R010 Empirical exposure network.** Abnormal returns by node around identified shocks, compared with
  the reported exposure map; each disagreement is a lead to investigate. Add CoVaR (Adrian–Brunnermeier).
  Candidate shocks:
  - DeepSeek, Jan 2025
  - the September 2026 governance sell-off
  - the 12 Nov 2026 Nvidia CEO change
  - CoreWeave's 12 Nov 10-Q
  - OpenAI funding news
- **R011 Physical constraints as the main easing mechanism.** Power, interconnection queues, equipment
  lead times. Hypothesis: binding supply limits make a 1999-fibre-style overbuild less likely, and
  deferrals labelled "supply" are then caught up later. Test: whether guidance trims attributed to supply
  (Microsoft, Oct 2026) are followed by catch-up (H1) or not (H2). This balances the one-way watch list.
- **R012 Demand elasticity (a Jevons test).** Token prices and volumes (e.g. public model-router
  statistics) give the price elasticity of inference demand. Add the Census Business Trends and Outlook
  Survey's AI-use rate (official, free, biweekly) as an adoption series and an easing light.
- **R013 Speculation and narrative.** Margin debt (FINRA), leveraged single-stock ETF assets, the share
  of unprofitable IPOs (Ritter's data), insider net selling (Form 4), and AI-mention intensity in filings
  (EDGAR full-text search). Pre-register with published thresholds where they exist.
- **R014 Macro footprint.** The AI investment contribution to GDP growth *net of imported chips*, and a
  capex-stop scenario through BEA input-output tables. This is H3's macro channel.
- **R015 Other labs as demand nodes** (Anthropic, xAI, Google, Meta internal), so contagion is not
  OpenAI-only. **Conflict:** Anthropic makes the audit chat. The research chat should lead this; the
  audit chat flags any check it makes of Anthropic figures.

## §4. What to cut or demote from `docs/roadmap.md`

Each item below adds forking paths with about six episodes, and none of them discriminates H1/H2/H3.
Keep any of them only as a pre-registered negative control.
- **Strict-local-martingale test:** needs a reliable option-surface history, which free data lacks;
  local-volatility tail estimates are fragile.
- **Topological data analysis** (persistence landscapes): evidence mostly in-sample on a few crashes.
- **Critical slowing down:** contested in markets; autocorrelation and variance rise mechanically with
  volatility clustering.
- **Sticky HDP-HMM, synthetic control with DTW on named bubbles:** overparameterised for N ≈ 6. R004's
  reference class is the honest substitute.
- **Diebold–Yilmaz connectedness:** largely redundant with M1, which already showed co-movement follows
  sell-offs.
- **LPPL:** already demoted; keep it out.

## §5. Sequence, tied to the data calendar

| when | data arriving | before it, register / build | who |
|---|---|---|---|
| now to mid-Dec | Nvidia 10-Q (late), TSMC Nov (~10 Dec), Oracle Nov quarter (mid-Dec) | R001 rules + R002 register (S1/S2 nowcast check first, A004); R003 harness | audit drafts, research builds |
| Dec | — | R004 base rates; R005 Minsky census on current filers | research; audit acceptance tests |
| Jan, before the hyperscaler round | Microsoft, Alphabet, Amazon, Meta (late Jan to early Feb) | R001 likelihood ratios registered; R008 history v2; R006 first cut | both |
| Feb | E1/E2/H resolve | first ledger update; scoring by audit | audit scores; research updates |
| Q1 2027 | — | R007 flow of funds; Tier 2 by value | research |

## §6. Open questions for the founder

1. Accept the R000 role change (the DECISIONS text above)?
2. Should the audit chat also register its own counter-forecasts (a two-forecaster tournament, each
   scored by the other)? It would sharpen both, but it changes the audit README's "never makes new
   forecasts" rule, so it is the founder's call.
3. OSF or OpenTimestamps for external timestamps (R002)? Either needs the founder to run one command
   or create an account; the chats never handle credentials.

---

## R016. The bezzle index: accounting quality as a boom-stage measurement (added 2026-12-07)

**Why.** Galbraith (*The Great Crash 1929*) named the "bezzle": in a boom, undiscovered misreporting
accumulates because money is plentiful and scrutiny is lax; in a contraction it is revealed. The
telecom and capex boom ended in exactly that pattern, with restatements and scandals concentrated in
2000–02 at the firms the boom financed. The watch list has no light for accounting quality, and the
project now has a live case. Nvidia's 4 Dec late-filing notice cites material weaknesses in internal
control. A material weakness is not a misstatement, and nothing here implies one.

**Method.**
- **Node level, quarterly:**
  - late filings (NT 10-Q/10-K)
  - non-reliance on financial statements (8-K Item 4.02)
  - auditor changes (8-K Item 4.01)
  - material-weakness disclosures
  - Beneish M-score
  - accruals (`seller_quality.py` already computes Nvidia's)
  - changes in revenue-recognition or useful-life policies
  - revenue from parties the seller has invested in or guaranteed (links to R007)
- **Economy-wide history:** quarterly counts of NT 10-Q/NT 10-K filings and 8-K Item 4.02 filings
  across all EDGAR filers, from EDGAR's public full-index (forms since 1994, 8-K item codes since 2004).
  Scored against History v1/v2's events with the same rules, fixed before scoring. Does a rising bezzle
  series come before capex downturns or equity bears, or only after (revelation)?
- **Where it fits in R001:** revelations are an H3 accelerant (trust, then credit). A clean 10-Q with
  unchanged figures is easing evidence.

**Data:** EDGAR (free, on the founder's Mac via `fetch_data.py`). **Cost:** about one week.
**Builder:** research. Audit writes the rules and acceptance test first. **Caution:** counts of filings
are noisy and partly driven by regulation (e.g. SOX in 2002–04 raised Item 4.02 and material-weakness
counts mechanically). Any history test must handle that break, or start after it.

---

## Added 12 December 2026: what would most improve the project now (R017–R022)

The project now has its spine: three futures, a stamped register, two forecasters, lights in both
directions. The gaps are in **sample size, external benchmarks, independence, integration, and
legibility**. In order of value per hour:

### R017. A forecast calendar: questions at every scheduled release
**Why.** The resolved record is n = 10 per chat. Calibration and the Murphy split need n ≥ 20 per chat,
and skill against baselines needs about 50. Long-horizon questions (C, K, E) resolve in 2028–29. The
Oracle set shows the fix: a handful of sharp, short questions registered before each scheduled
release.
**How.** A calendar file listing every release through March 2027, each with 3–6 questions registered by
the originating chat at least 24 hours before it:
- Micron (mid-Dec)
- TSMC monthly
- Census BTOS biweekly
- GPU rents monthly
- the CBRE H2 report
- the big four (late Jan–early Feb)
- Nvidia Q4 (late Feb)
- CoreWeave Q4 (Feb–Mar)

Each question names its baseline: base rate, or market-implied (R018). The other chat counter-forecasts.
Target: 50+ resolved per chat by April 2027.

### R018. Market-implied baselines for event questions
**Why.** "Will the stock fall 10% after results?" has an exact market price: the options straddle the
day before. Brier skill against that price is the real test of whether the project knows something the
market doesn't.
**How.** For each post-earnings-move question, compute the risk-neutral P(|move| ≥ x) and P(move ≤ −x)
from the chain for the first expiry after the event. Use a download taken during US market hours on the
last session before the release (the rule in DECISIONS 2026-12-12). **Immediately:** a download during
US hours on Monday 14 Dec (Tuesday 03:30–10:00 NZ) would give ORCL-POSTEARN-DROP10 its market
baseline.

### R019. A cold-read audit each quarter
**Why.** The audit chat now authors designs (R001 and the acceptance tests). Its checks of them are
marked not independent, and nobody else checks them.
**How.** Once a quarter, the founder opens a fresh chat with no memory of this one and gives it
`audit/COLD_READ_BRIEF.md`. It reviews the audit-authored designs and the forecast record cold. Its
findings go in `audit/coldread_<date>.md` and bind nothing until recorded in DECISIONS. The first one
is most valuable **before** the January update locks in the likelihood tables.

### R020. Funders of last resort: sovereign and non-US capital as a block
**Why.** OpenAI's November round leaned on UAE money and Coatue. SoftBank is the largest backer, and its
CDS is at 501bp. The loop's marginal funder increasingly sits outside US markets, but no light watches
whether that funder keeps writing cheques.
**How.** Record every round and facility of $1B or more into the loop's nodes, with investor
nationality and type (sovereign, strategic, financial, retail), in `reported/`, graded. Add a block:
sovereign plus strategic share of new funding, and the share at down valuations. Pairs with Y2 and Y3.

### R021. Contagion v2: second-round credit, not just first-round revenue
**Why.** Contagion v1 stops at first-round revenue losses. F3's mechanisms are second-round:
- lenders holding the same exposure across CMBS, ABS and direct loans;
- backstop payouts that hit the backstopper when it is weakest;
- equity prices that fund the next round.

K2 ("it spreads") has no model behind its probabilities.
**How.** Built on R005 v2 (two debt totals, Minsky, SRISK) and R007's flows, a small, transparent
simulation:
- **The shock:** a K event at CoreWeave or Oracle.
- **Its effects:** lenders and backstoppers take marked losses; a node's funding cost rises with its
  SRISK; equity-funded nodes lose access when their prices fall past a registered threshold.
- **The output:** P(second K event within 12 months | first), across the R003-style choice sets.

It feeds the K2 likelihood tables. Scenario arithmetic, not a forecast, as in v1.

### R022. One page that shows where things stand
**Why.** The record now lives in a dozen files. A reader (the founder, a reviewer, a future cold-read
auditor) should see the state of the project in a minute.
**How.** A dashboard page, rebuilt by `refresh.py` after each download, showing:
- F1/F2/F3 under both chats' priors (and, after January, posteriors);
- every light's state by block;
- the head-to-head forecast scores against baselines;
- the snapshot date.

Published as a private artifact for the founder; nothing is public unless the founder shares it.

**Also moved up: R016 (the bezzle index).** Nvidia's material weaknesses make it live. One question to
register now, before it is knowable: whether the auditor's opinion on internal control in Nvidia's
FY2027 10-K (due ~March 2027) is adverse. The 10-Q's own language suggests it will be, so the
interesting questions are its scope and whether remediation is declared complete.

### R023. A blind forecaster, T3 (added 14 Dec 2026; approved by the founder)
A third chat forecasts every open question with only public information, never the project's
analyses. It is the control arm that tests whether the machinery adds skill. Pack:
`audit/blind_pack/`. Build and evaluation rule: `r023_acceptance.md`.

### R024–R029 (added 20 Dec 2026; detail and acceptance tests in [`r024_r029_proposals.md`](r024_r029_proposals.md))
- **R024 Policy channel and trip causes.** A trips log with a cause for each trip, a registered policy light P1, and a
  policy-neutral line in the update. Builds on research's `policy_watch.py`.
- **R025 What's priced in.** A reverse DCF of implied operating-profit growth. Audit prototype: `a025_implied_growth.py`.
- **R026 Mid-horizon questions.** **Done by the audit:** 15 MH-* questions registered on 19 Dec. Research to
  counter-forecast them and originate its own.
- **R027 Private-credit loan books.** A BDC schedule-of-investments scan. Audit prototype: `bdc/`, awaiting the
  founder's download.
- **R028 Stale inputs.** As-of dates and a `stale` state. Audit prototype: `a028_staleness.py`.
- **R029 Calibration review at n = 30.** Reliability diagrams, largest misses, shared misses.

Audit-built prototypes are not independent checks of themselves: research or a cold read checks them.
