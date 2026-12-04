# Experiment log

`log.csv` records every analysis and every test. **Add a row with status `planned` before running
anything new**, with the question written before any results are seen. Afterwards, update
`status` and `result`, failures included. An analysis that isn't logged doesn't count, whatever
it found.

Columns:
- `id`: X001, X002, … in order. Watch-list versions are `W-v1`, `W-v1.1`, …
- `family`: the line of inquiry (e.g. `history`, `returns`). Variants of one idea share a family.
- `question`: one sentence, written before the results.
- `test`: what is measured, and the pass condition if there is one ("descriptive" otherwise).
- `data_snapshot`: the `data_manifests/` label used (e.g. `20261202`). Earlier work says
  `pre-snapshot`.
- `trials_so_far_in_family`: how many variants of this idea have now been scored, including
  discarded ones. Used to raise the bar for significance as tries accumulate.
- `logged_before_run`: `yes`, or `no (retro)` for rows backfilled on 2026-12-04.
- `status`: planned / done / open (awaiting data) / abandoned.
- `result`, `notes`.

Rows X001–X017 and the `W-` rows were backfilled on 2026-12-04 from the git history and the
write-ups. The `W-` rows say `yes` because those lights were pre-registered in `WATCHLIST.md` at
the time, even though their log rows were written later. A retro row cannot show what was looked
at before the test was defined.
