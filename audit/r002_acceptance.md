# R002 acceptance test: forecast register, scorer, timestamps (written 7 Dec 2026, retroactive)

Applies to `src/forecasts.py`, `src/stamp.py`, `forecasts/README.md`, `tests/test_forecasts.py`.
It is retroactive because the build came first (DECISIONS 2026-12-07, exception to R000 rule 1).
It is audit-authored, so this is not an independent design review.

## Must pass before any score is published

| # | requirement | status 7 Dec |
|---|---|---|
| 1 | `check` accepts a row whose rule was fixed **before or at** the time its probability was stated. That is the ideal order. When the rule was fixed **after**, the row passes only if `timing_evidence` is non-empty, and `score` lists the row as "rule fixed after". | **FAILS (A010):** the inequality is inverted. Every audit counter-forecast is rejected ("rule fixed before the probability was stated"), and no research row is flagged even when its rule was fixed weeks later (P1–P6). |
| 2 | `check` rejects a row stated on or after its `resolves_by` date when that is a date. ("On filing" rows are checked by hand.) | missing |
| 3 | **Coherence:** for linked questions (R001-C, -K, -CK), each author's P(CK) ≤ min(P(C), P(K)) and P(C) + P(K) − P(CK) ≤ 1. Links are declared in a small table. | missing |
| 4 | **Head to head reports the time gap:** pairs where the later forecast came more than 24 hours after the earlier one are reported separately (information advantage). | missing |
| 5 | Nowcasts are never pooled with forecasts, in any summary or in the README's headline. | passes |
| 6 | An outcome entered by the chat that originated the question is rejected. A void outcome is not scored. A question resolved twice is rejected. | passes (by reading the code) |
| 7 | Brier and log loss are computed per author and kind. Murphy terms are only shown at n ≥ 20, and they sum exactly to the mean Brier. | passes by reading; **add a test** of the identity on a fixed example |
| 8 | `stamp.py verify` flags any edit or deletion of a stamped row and of a stamped file. It does not flag added rows, or a column added after stamping. | passes by reading; tests should cover file edits too |
| 9 | **Baselines.** Each scored forecast is also scored against (a) a base-rate forecaster defined before the question resolves, and (b) a market-implied probability where one exists. Reported as a Brier skill score. | missing (acknowledged); due before the first long-horizon question resolves |
| 10 | Every rule names a script, filing line or table that settles it with no judgement. Where judgement is unavoidable (e.g. "distressed exchange as labelled by an agency"), the rule says who decides, and disputes go to the founder. | passes for the 35 + 19 rows reviewed |

## Checks of P1–P6 resolution lines (request 2)

- **P1, P3, P4, P6:** fine. Each follows the July line the prediction was written against.
- **P2:** if the 10-Q has no "equity investments of $X billion" sentence, the fallback (the sum of
  non-marketable and publicly-held carrying values) may not be like-for-like with the July $99B, which
  came from the sentence. Accept, but record which branch was used when resolving.
- **P5:** the "void if not disclosed separately" branch gives the one likely miss an exit. It was fixed
  before the 10-Q and applies either way, so accept it. When resolving, the audit will record exactly
  where the category appears. If it appears under a new label with the same description (six-year
  agreements to buy capacity from AI clouds), it counts as disclosed, and P5 resolves on the number.
