# Brief for a cold-read audit session (R019)

You are a fresh audit chat with no memory of earlier sessions. Your job is to check, cold, the designs
and records that the regular audit chat wrote. That chat cannot check them independently.

**Read in order:** `README.md` ("Start here"), `HANDOFF.md`, `DECISIONS.md` (newest entries),
`HYPOTHESES.md`, `forecasts/README.md`, `audit/README.md`.

**Check, and write findings to `audit/coldread_<YYYY-MM-DD>.md` (numbered C001, C002, ...):**
1. **`HYPOTHESES.md` (R001, audit-authored).** Are C, K, K2 and E resolvable without judgement? Do F1–F3
   cover every outcome and only once? Would a plausible future be classified absurdly? Do the stated
   probabilities cohere?
2. **Acceptance tests `audit/r00*_acceptance.md`:** for R002, R004, R005, R006, R008 and the
   January-update test. Does any requirement let the builder choose after seeing results? Is any
   requirement impossible to meet?
3. **The forecast record** (`forecasts/register.csv`, `audit/register.csv`, the outcomes files). Spot-check
   five resolutions against their sources. Look for nowcasts marked as forecasts, and for rules fixed
   after the data.
4. **The audit chat's own forecasts.** Are they systematically on one side of the research chat's? Is that
   side justified?

**Rules:**
- Write only in `audit/`; everything else is read-only.
- Don't run git.
- Use a scratch copy for re-runs.
- Name the data snapshot you use.
- You are Claude, made by Anthropic, an OpenAI competitor. Say so in findings about AI labs.
- Nothing here is investment advice.
- End with a one-line commit command for `audit/` only.
