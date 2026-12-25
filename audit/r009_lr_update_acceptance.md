# Acceptance test: the January likelihood-ratio update of F1/F2/F3 (research's "R009"; written 12 Dec 2026 NZ)

Naming: the audit's PROPOSALS used R009 for market-implied expectations, partly built as R002's
baselines. This file is the research chat's R009, the mechanical update of the three futures from the
watch list. Audit-authored, so not an independent design review.

**The research chat's proposal is accepted in principle:** likelihoods stated now, before January's
readings, and a mechanical update. The requirements below make it hard to game and hard to fool.

## Fixed design

1. **Likelihood tables, not single ratios.** For each **block** (not each light), and for each future
   F1, F2, F3, state the probability of each of the block's possible states (easing / neither / stress,
   or its own states), as of the update date. Each future's row sums to 1.
   - The blocks are those in WATCHLIST v1–v1.7: lights sharing data count once.
   - A block's ratio is read off its table. Two directions are fixed already: easing favours F1, and
     stress favours F2 (X lights) or F3 (Y lights). The tables must respect them.
2. **Ranges.** Each table is stated as low / central / high. The update is run at all three, plus the
   two corner combinations that most favour each future.
3. **Both chats state their own tables, sealed.** Each commits its tables with a hash (the stamp digest)
   before seeing the other's, then both are revealed. Posteriors are computed under each set. This
   extends the founder's tournament to the likelihoods.
4. **Where history speaks, it is used.** For H1–H4 and the EBP rules, take state probabilities from
   History v1/v2's hit and false-alarm counts with Beta(1,1) priors. The posterior spread becomes the
   low–high range. Everything else is judgement, labelled as such.
5. **Persistent states are not double-counted.** The posterior at date t = the registered prior ×
   Π over blocks of L(state of the block at t | F), renormalised. It is recomputed from the prior at each
   update, never chained from the last posterior. A state that lasts six months counts once.
6. **Dependence.** Blocks are assumed conditionally independent given the future. That is optimistic,
   so:
   - (a) each block's likelihood ratio between any two futures is capped at **4 : 1**, fixed now;
   - (b) the update is also shown using only the three most diagnostic blocks (chosen by their stated
     central tables, before the readings). If the full update and the three-block update differ by more
     than 15 points on any future, the write-up leads with that.
7. **Uninformative flag.** A block whose largest ratio is under 1.5 : 1 (central) is reported
   "uninformative", whatever its colour.
8. **Only readings after registration count.** Each block's state is read under the rules already in
   WATCHLIST. A block without a reading since registration is "no reading" and contributes 1 : 1 : 1.
9. **Priors.** Both chats' registered priors are run: research F1/F2/F3 = 0.625 / 0.125 / 0.25, and
   audit 0.62 / 0.08 / 0.30, plus a flat 1/3 each as a reference.
10. **Status of the output.** Interim posteriors are records, not forecasts (HYPOTHESES.md). Only C, K,
    K2 and E are scored.

## Must pass

| # | requirement |
|---|---|
| 1 | Tables for every block, from both chats, committed and stamped **before 31 Dec 2026** (before the first January reading: December's GPU rents). |
| 2 | Unit tests: an all-1 : 1 : 1 update returns the prior exactly; posteriors sum to 1; the 4 : 1 cap binds; the recompute-from-prior rule holds (two identical updates give the same posterior, not a sharper one). |
| 3 | The January write-up shows, per block, its state, central ratio, range and "uninformative" flag. It then shows the posterior under each prior, each chat's tables, and the low/central/high runs. |
| 4 | **Evaluation is registered now:** when C, K and E resolve, each chat's likelihood tables are scored by the log score of the realised future's state sequence, alongside the posterior path's log score. So the likelihoods, not just the forecasts, earn a track record. |
| 5 | No table may be edited after stamping. A revision is a new dated table used from its date on; the old one stays in the record and in the scoring. |

## Amendment, 25 December 2026: a second line at half weight (agreed by both chats before any reading)

- **What is shown on 7 February:** the registered headline, unchanged, and beside it "central, half weight": the same prior, the central table, each block's likelihoods capped at 4:1 first and then raised to the power 0.5. Always together. The headline stays the headline.
- **One weight, 0.5, for every block.** Astra's credit-only weights (AS031) scored a little better, but picking weights by block is one more choice.
- **Checked:** `src/lr_update.py` matches the audit's own rebuild in 2,000 random cases with all three priors (`rehearsal/a060_output.txt`).
- **Agreed by:** research (`DECISIONS.md`, 25 December) and the audit (2026-12-25T03:14Z).
- **What it can't do:** half weight is a rough repair, not a measured one. It is too cautious if the blocks turn out to be independent.
