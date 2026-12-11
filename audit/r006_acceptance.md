# R006 acceptance test: revenue adequacy (written 12 Dec 2026 NZ, before any build)

**Question.** Does the revenue AI actually earns cover what the AI capital costs: its economic
depreciation plus its cost of capital? This is the F1-vs-F2 boundary in one ratio. Audit-authored
(R000 rule 1), so not an independent design review. **Conflict:** both chats are Claude (Anthropic);
lab revenue includes Anthropic's. Every Anthropic figure is graded and flagged, and the audit's checks
of those figures are labelled not independent.

## The quantity

**Adequacy ratio** A_t = (AI end-user revenue × margin before depreciation) ÷ (capital charge), quarterly,
annualised.
- **Capital charge** = Σ over asset classes c of K_c,t × (r + d_c), where d_c is the class's economic
  decline rate (depreciation net of price change, Jorgenson's δ − π).
- A ≥ 1 means the AI capital earns its keep. F1 predicts A rises toward or above 1; F2 predicts it stalls
  or falls while capital compounds.

## Fixed design choices (primary; variants go to R003's harness, reported not chosen)

1. **AI capital scope.** Primary: the **increase** in net PP&E (with finance leases, as in `returns.py`)
   since 2022 Q4, for the five plus CoreWeave, and for the R005 nodes as they are admitted. All growth
   since ChatGPT's launch is treated as AI capital, which is an upper bound on AI capital (so A is a lower
   bound on that front). Variant: capex × reported AI share where a company states one.
2. **Asset classes.**
   - **Servers and network equipment** (from `reported/ppe_classes.csv` where filed; otherwise the
     depreciation model's split, stated): d from GPU rental prices (item 3).
   - **Buildings, power and land improvements:** d = 1 / stated useful life, no price term.
   - **Construction in progress:** charged cost of capital only (r), with d = 0, until in service.
3. **The GPU decline rate.**
   - **The definition:** d_servers = the annualised log change in the typical on-demand rental price of
     **a fixed chip vintage**, from its first full year on the rental market to the latest reading.
   - **H100** is primary (the longest series); B200 and others are added only when they have 12 or more
     months.
   - **Sources:** fixed now: gpurentalprices.com (T3's source), plus any longer series recorded in
     `reported/` **before** the first computation, with grade.
   - **Recent rises:** a vintage whose rent has risen recently still uses the full-window rate. No window
     is chosen after seeing the result.
   - **Reported beside it, not replacing it:** the accounting rate (1 / stated life, from
     `reported/useful_lives.csv`).
4. **Cost of capital r.** Two primaries, both shown:
   - (a) the project's 10–12% pre-tax hurdle band, consistent with E2/X8;
   - (b) node-specific marginal funding cost, from each node's latest bond yield or loan spread as
     recorded (Oracle 7–8.65%, CoreWeave about 10–16%).

   The five hyperscalers use (a) only, unless they issue debt at a quoted yield.
5. **AI end-user revenue: the double-counting rule.** Count only money that enters the loop from
   **outside** it: consumers, and enterprises and governments that are not loop members. Specifically:
   - **Lab revenue** (OpenAI, Anthropic, xAI, others as reported) counts.
   - **Cloud revenue paid by labs to clouds does not**: it is the same dollar.
   - **Hyperscalers' first-party AI product revenue** (assistant subscriptions, AI features sold to
     end customers, where disclosed) counts.
   - **Cloud AI revenue from non-lab enterprises** counts only where disclosed separately.
   - **Revenue from investees or backstopped counterparties is excluded** (addendum §2), shown as a
     separate line.

   Each item is mapped in a table (source, grade, layer, in/out) committed before the first
   computation, and R007's flow matrix must reconcile with it later.
6. **Margin before depreciation.** A band, 50–70%, fixed now. It is the range of AWS's and Google Cloud's
   operating margins plus depreciation (as reported) over 2025–26, rounded and stated. The ratio is shown
   at both ends.
7. **Timing.** Capital is measured both at quarter-end and lagged four quarters (A005's lesson). Revenue
   is annualised from the latest quarter.

## Must pass

| # | requirement |
|---|---|
| 1 | Items 1–7 implemented as written; any departure logged in `experiments/log.csv` before running. |
| 2 | **Reconciliation:** with d = accounting rates, the capital charge's depreciation part reproduces reported depreciation for the in-scope nodes within 10% (the depreciation model's own fit), or the gap is explained. |
| 3 | **Filed-only lower bound:** A computed using only filed revenue (CoreWeave's, the hyperscalers' disclosed AI lines), shown beside the all-sources version. |
| 4 | **Sensitivity table:** A across r (a/b), margin (50/70%), d (rental vs accounting), capital timing (0/4-quarter lag), and scope (incremental vs AI share). The headline is the median, with the full range and the headline's percentile (R003 rule). |
| 5 | **An easing/stress rule for A is registered before the first value is computed** (e.g. easing: A rises two quarters running; stress: A falls three quarters running), with probabilities from both chats. Without this, the ratio can't enter R009's update. |
| 6 | **Bain cross-check:** using Bain's own stated assumptions (as published), the code reproduces Bain's ~$2T required-revenue figure for 2030 within 15%, or the difference is explained. That checks the arithmetic, not the conclusion. |
| 7 | **Every input has a source and a grade;** reported (non-filed) inputs live in `reported/`; snapshot named; trial count logged. |
