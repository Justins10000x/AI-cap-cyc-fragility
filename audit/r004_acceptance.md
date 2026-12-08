# R004 acceptance test: base rates from industry run-ups (written 8 Dec 2026, before any build)

R004 replicates Greenwood, Shleifer & You (2019, *JFE*, "Bubbles for Fama") and uses it as (a) an
external base rate for E and (b) the base-rate forecaster in R002. This test is audit-authored and
written before the build.

## Answer to "which industry definitions?"

- **Estimation sample:** the paper's own US industry classification, unchanged. As the audit
  recalls, that is the Fama–French 49 value-weighted industry portfolios from Ken French's library;
  confirm from the paper's data section and use whatever it says.
- **"Chips":** the industry labelled `Chips` in that file (electronic equipment, including
  semiconductors). Also report `Hardw` and `Softw` as pre-registered secondary readings. **Nothing
  else is added after seeing results.**
- **The AI basket is not used for estimation.** Its 12 names were chosen *because* they are today's AI
  winners, so their history is selected on the outcome (look-ahead in the constituents).
  - It, and SMH, may be shown only as the **current case** scored by the fitted model, labelled
    "constituents chosen in 2026".
  - If a value-weighted basket return can't be built without shares-outstanding history, use SMH as the
    current-case proxy and say so.
- **Definitions are taken from the paper verbatim:**
  - run-up: a 2-year value-weighted return above 100%, raw *and* net of the market;
  - crash: a 40% drawdown within the next 2 years;
  - the characteristics the paper uses that can be built from free data.

  The project's own SMH screen (+94% on 1 Dec) must not be substituted for the paper's definition.

## Must pass

| # | requirement |
|---|---|
| 1 | **Replication.** The number of run-up episodes and the crash share among them are within ±15% (relative) of the paper's reported values for its US sample period. The research chat quotes the paper's numbers from the paper itself, with page or table, *before* running. If it fails, report it and stop before any use. |
| 2 | **No overlapping double-counting.** An episode starts in the first month the run-up condition holds; later months within 2 years of that start are the same episode. Standard errors are clustered by calendar time or by episode. |
| 3 | **Out of sample.** The logistic (crash on characteristics) is validated leave-one-decade-out. Report the out-of-sample Brier score against the unconditional crash share. |
| 4 | **Point-in-time data.** Characteristics at month t use only data through t. French's files are revised as the CRSP universe changes; record the download date as part of the snapshot. |
| 5 | **The current case.** Chips (and SMH, labelled) are scored as of the latest month, with a 90% interval from the out-of-sample model. If the run-up condition is **not** met, the output says "no run-up by the paper's definition", and the unconditional rate is the base rate. The threshold is not relaxed to make the case qualify. |
| 6 | **The baseline forecaster for R002.** A function returning the base-rate probability for E (and any later equity question), fixed in code before the question it scores is registered. |
| 7 | **Trial count** in `experiments/log.csv`: 1 replication + the pre-registered secondary industries (Hardw, Softw) + any failed attempt. |
