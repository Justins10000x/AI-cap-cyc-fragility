# Audit (independent checking)

This folder belongs to the audit chat: a separate Claude chat that did not produce the research
and checks it. Rules (DECISIONS.md, 2026-12-04):

- **Writes only here** (`audit/`). It is read-only on everything else: `data/`, `src/`, `tests/`,
  `results/`, `reported/`, `WATCHLIST.md`, `PREDICTIONS_*`, `SCORECARD.md`, `DECISIONS.md`,
  `experiments/log.csv`, `handoff/`.
- **Never** edits a threshold, a stated probability, a prediction or another chat's write-up, and
  never makes new forecasts on the watch list's behalf.
- **Findings bind nothing until recorded in `DECISIONS.md`** by the founder or the research chat.
- **Questions come in** under "Questions for Audit" in `handoff/main.md`. **Answers go out** in
  `audit/STATUS.md` under "For Research".
- **Checks are reproducible.** Every check is a script or a recorded procedure in this folder
  (`a001_*.py`, …), and it names the data snapshot it used (`python src/snapshot.py current`, or
  run against `data/snapshots/<label>/` with `DATA_DIR=...`). Findings are numbered A001, A002, …
- **To reproduce without touching the founder's files,** copy the repo to a scratch location and
  run there.
- **No git.** At the end of a session it gives the founder one commit line for `audit/` only, e.g.
  `git add audit && git commit -m "Audit: A001-A003" && git push`.
- **Disclosure.** The audit chat is also Claude, made by Anthropic, which competes with OpenAI.
  Lab-related findings say so.
- Nothing here is investment advice.
