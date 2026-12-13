# R023: the blind forecaster (T3). Acceptance test, written 14 Dec 2026 NZ

**Purpose.** A control arm. T3 forecasts every open question from public information only, without
the project's analyses, so the project can measure whether its machinery adds forecasting skill. The
founder approved it on 14 Dec. Audit-authored.

**Setup (done by the audit and the founder):**
- The pack is in `audit/blind_pack/`: `BRIEF.md`, `GLOSSARY.md`, `questions_open.csv`
  (`audit/a023_blind_pack.py` rebuilds it), and `register_template.csv`.
- T3 runs in a separate chat linked **only** to a folder outside the repo (e.g.
  `~/Desktop/AI-ccf-blind/`).

## What T1 builds

| # | requirement |
|---|---|
| 1 | **Import:** `src/forecasts.py` accepts a third register, `blind/register.csv` (author `blind`), with columns `qid, author, stated_at_utc, probability, sources, notes`. A row whose qid isn't in either main register is rejected. A row stated after the question's `deadline_utc` (2h before the release), or after the release itself for questions with no deadline, is rejected. Only the first valid row per qid is scored. |
| 2 | **The copy step:** a script copies T3's `register.csv` from its folder into `blind/register.csv`, and the stamp digest includes it (`stamp.py` WATCHED). The founder runs it after each T3 session, before the release. |
| 3 | **Resolution:** T3 never resolves. Outcomes already entered (by T2 for research questions, by T1 for audit questions) apply to its rows. |
| 4 | **Scoring:** `score` adds `blind` beside `research` and `audit`: per author, by kind and question type; head-to-head three ways on common questions; the time gap per pair; pairs more than 24h apart reported separately, as now. |
| 5 | **The evaluation, fixed now, before any T3 forecast:** on questions all three answered and that resolved (forecasts only, gaps ≤ 7 days), compute each chat's mean Brier difference against T3. "The machinery adds skill" for a chat means its mean difference is below zero, and a 90% interval from a bootstrap that resamples **releases** (not questions, since questions within a release are correlated) excludes zero. This is reported at n ≥ 30 common resolved questions, then at 50. Below 30, report the raw numbers only, with no conclusion. |
| 6 | **The pack stays blind:** a test that `questions_open.csv` contains no column or text from `probability`, `timing_evidence`, `baseline*` or `origin`, and that counter-forecast rows are excluded. |

## The limits, stated in every report

- **The same model:** all three chats are Claude, so the control is blind to the analyses, not to the
  model's own priors. The comparison measures the machinery's value, not independent judgement.
- **Blindness is enforced by folder separation and the honour system.**
- **Timing:** T3 often states later than T1/T2 and may know more. The time gaps are reported.
