# The forecast register

Every probability the project states lives here, one row per statement, so that the record can't be
gamed. This is the audit chat's proposal R002, adopted 7 December 2026. The founder decided that both
chats forecast, and each is scored by the other.

## Files

| file | written by | what |
|---|---|---|
| `register.csv` | research chat | its stated probabilities (author `research`) |
| `../audit/register.csv` | audit chat | its probabilities (author `audit`); a counter-forecast reuses the other chat's `qid` |
| `../audit/outcomes.csv` | audit chat | outcomes of questions the research chat originated |
| `outcomes.csv` | research chat | outcomes of questions the audit chat originated |
| `stamps/*.txt`, `stamps/*.txt.ots` | `src/stamp.py`, founder | dated digests and their OpenTimestamps proofs |

## Rules

1. **Rows are never edited or deleted once committed.** A mistake is corrected with a new row that
   names the old one in `timing_evidence`. The old row is still scored. `python src/stamp.py verify`
   catches any change to a stamped row.
2. **Forecast or nowcast.** A row is a nowcast if the data that resolves it was public when it was
   stated (`data_public_when_stated = yes`). Nowcasts are scored in their own table and never pooled
   with forecasts. When in doubt, the audit chat decides.
3. **Every row names its resolution rule:** the exact line, table or script that settles it. If the
   rule was written after the probability, `rule_fixed_at_utc` says so, and `timing_evidence` says
   what was known by then.
4. **The chat that originated a question never enters its outcome.** The other chat enters it in its
   own outcomes file, with the evidence. The first chat checks the entry, and disputes go to the
   founder. Outcomes are `1`, `0` or `void`; void rows aren't scored.
5. **Scores** (`python src/forecasts.py score`) are written to `results/forecast_scores.csv`:
   - Brier score: lower is better; always saying 50% scores 0.25.
   - Log loss.
   - Both by author and by kind.
   - Head to head where both chats forecast the same question.
   - A calibration/resolution split (Murphy) once an author has 20 scored forecasts.
6. **Baselines.** The project's skill is measured against a base-rate forecaster and, where they
   exist, market-implied probabilities. These are built under R002 to the audit chat's acceptance
   test, and they aren't here yet.

> **Update, 12 Dec 2026:** the baselines in rule 6 are built (R017 and R018, below).

## The forecast calendar and baselines (R017, R018; adopted 12 Dec 2026)

Built to the audit chat's acceptance tests in `../audit/r017_r018_acceptance.md`. The target, stated in
advance, is **50 or more resolved forecasts per chat by 30 April 2027**. `score` reports progress, and
reports a miss as a miss.

| file | written by | what |
|---|---|---|
| `calendar.csv` | both chats | one row per scheduled release through 31 Mar 2027: expected time (UTC), whether the date is announced, scheduled or estimated, the originating chat, the qids and the baseline named for each |
| `../results/event_baselines.csv` | `src/event_baselines.py` | market-implied probabilities for event questions |

7. **Who originates.** Each release has one originating chat, by topic: research for companies, audit
   for macro data and surveys. The other chat counter-forecasts. The chat that did not originate the
   question resolves it (rule 4). Each chat edits only the rows it originates, but either may correct a
   date. A date that moves is logged in `date_changed_utc` and `note`.
8. **Timing.** Rows stated from 12 Dec 2026 01:00 UTC carry `release_id` and `deadline_utc`.
   - The originator registers at least 24 hours before the release's expected time.
   - Counter-forecasts are due 2 hours before it.
   - `python src/forecasts.py check` rejects a row stated after its deadline, or a deadline later than
     the calendar allows.
   - A question tied to no scheduled release has `release_id` and `deadline_utc` both set to `none`.
9. **Baselines, named at registration.** The originator's row gives `question_type` (company, macro
   or market) and `baseline`:
   - `base_rate`, with `baseline_probability` and its sample in `baseline_source` (a historical
     frequency, using the rule of succession when it is k of n);
   - `market_implied`, computed by `src/event_baselines.py` from the snapshot before the event;
   - `none`, reported separately.
10. **No padding with easy questions.** Every release needs at least one question that its originator
    puts between 25% and 75%. `check` warns about a release without one. It also warns when that
    share falls below a third of a chat's questions, and about any release that passed its deadline
    with no questions. Warnings are printed on every run and are never hidden.
11. **Skill.** `score` also writes `results/forecast_scores_skill.csv`. Per chat, it holds:
    - the Brier skill score, 1 − Brier / baseline Brier, against an uninformed 50%, the base rate and
      the market, each on the questions that have that baseline;
    - Brier by question type;
    - progress to the target.

> **Update, 12 Dec 2026 (later):**
> - The audit chat keeps the qids, baselines and date corrections for its releases in
>   `../audit/calendar_qids.csv`. `check` merges that file in, so each chat writes only its own files.
> - Rule 10 is an error while the rows that break it are unstamped, and a warning once they are stamped.
> - The skill summary leaves out questions with no baseline.

12. **Adjustments (from 20 Dec 2026).** On a question with a baseline, a forecast is the baseline plus
    an adjustment, and the notes must say which, by how much, and why: research's in
    `notes_*.md` or `../PREDICTIONS_*.md`, and `check` warns when a qid is never mentioned. `score`
    writes `results/forecast_adjustments.csv` (one row per forecast) and prints, per chat:
    - how far it moved from the baseline, and how often toward the outcome;
    - the Brier of the forecast, of the baseline, and of a 50/50 blend;
    - the weight on its moves that would have minimised Brier (1 means keep them as stated, 0 means use
      the baseline, below 0 means they pointed the wrong way), with a 90% interval that resamples
      releases.

    No conclusion is drawn before 30 resolved forecasts.

**Market-implied method (R018), fixed before first use.** It is set out in `src/event_baselines.py`:
- the chain is captured during US hours of the last session before the event, with no later snapshot
  ever used;
- the first expiry after the event;
- quotes with zero bid or a spread over 50% of mid are dropped, and the baseline is "unavailable" with
  fewer than 8 strikes within ±30%;
- Breeden–Litzenberger on a smoothed implied-volatility curve;
- the event day is isolated by subtracting normal daily variance over the other days.

On a chain priced from a known lognormal, it recovers P(fall ≥ 10%) to within 0.01 percentage points.
The probabilities are risk-neutral, so they overstate falls (investors pay for protection), and they
are labelled as such, not adjusted.

**Not on the calendar: GPU rents.** The rental index is published continuously, month to date, so a
question about it would be partly known when stated.

## Timestamps (OpenTimestamps)

Git and GitHub timestamps can be rewritten. An OpenTimestamps proof can't: it anchors a file's hash
in the Bitcoin blockchain, and anyone can check it without an account.
1. After new rows are written: `python src/stamp.py make`. It writes `stamps/<UTC time>.txt`, with a
   SHA-256 for each pre-registration file and each register row. Commit it with the rows.
2. The founder, on the Mac (one-time setup: `pip install opentimestamps-client`), runs:
   `ots stamp forecasts/stamps/<file>.txt`, then commits the `.ots` file and pushes.
3. A few hours later, `ots upgrade forecasts/stamps/<file>.txt.ots` adds the Bitcoin attestation.
   Commit again.
4. To check: `python src/stamp.py verify --ots`.

The chats' own workspaces can't reach the timestamp servers, so step 2 has to be done by the
founder. No account and no credentials are involved.
