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
