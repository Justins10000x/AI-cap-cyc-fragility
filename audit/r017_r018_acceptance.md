# Acceptance tests for R017 (forecast calendar) and R018 (market-implied event baselines)

Written 12 Dec 2026 NZ, before the build. Audit-authored (R000 rule 1). The founder adopted R017–R022
on 12 Dec, to be built step by step in this order:
1. R017 + R018 (together: the calendar's questions need their baselines)
2. R019 cold read (the founder opens a fresh chat with `audit/COLD_READ_BRIEF.md`; nothing to build)
3. R020 funders of last resort
4. R021 contagion v2
5. R022 dashboard

The audit writes each later acceptance test before that step starts.

## R017: forecast calendar

| # | requirement |
|---|---|
| 1 | **`forecasts/calendar.csv`**, one row per scheduled release through 31 Mar 2027: release, expected date (UTC), source, originating chat, the qids planned, the baseline type for each. Rows are added as dates are announced; a release is never dropped for being awkward. |
| 2 | **Who originates.** Releases alternate between the chats (or by topic: research on companies, audit on macro and surveys), recorded in the calendar. The other chat counter-forecasts; the non-originator resolves (R000 rule 2). |
| 3 | **Timing.** Questions are registered **at least 24 hours before** the release's expected time. Counter-forecasts are due by 2 hours before it. Anything later is rejected by `forecasts.py check` (a new `deadline_utc` column per row). |
| 4 | **Question quality.** Each question is binary, resolves from a named line or figure without judgement, and has a **baseline named at registration**: base rate (`baseline()` or a stated historical frequency) or market-implied (R018). A question with neither is allowed only if labelled `baseline: none`; those are reported separately. |
| 5 | **No cherry-picking of easy questions.** Each release gets at least one question the originator puts between 25% and 75%, so the record isn't padded with near-certainties. `check` warns when a chat's share of such questions falls below a third. |
| 6 | **Reporting.** `score` reports per chat: n, Brier, log loss, the Brier skill score against each baseline, and the Murphy split once n ≥ 20; also by question type (company, macro, market). |
| 7 | **The target is stated now:** 50 or more resolved forecasts per chat by 30 Apr 2027. Missing it is reported, not hidden. |

## R018: market-implied event baselines

| # | requirement |
|---|---|
| 1 | **Which questions.** Any registered question about a price move over a window ending at a listed option expiry (or interpolable between two) gets a market-implied probability, computed from a chain snapshot taken **during US market hours on the last session before the event** (DECISIONS 2026-12-12). |
| 2 | **Method, fixed now.** The risk-neutral distribution from the chain's mid prices (Breeden–Litzenberger on a smoothed implied-volatility curve), for the first expiry after the event. P(move ≤ −x) and P(\|move\| ≥ x) are read from it. Options with zero bid, or a spread wider than 50% of mid, are excluded. If fewer than 8 strikes remain within ±30% of spot, the baseline is "unavailable", not forced. |
| 3 | **Event-only part.** Where the expiry is days after the event, the event-day distribution is isolated by the standard approximation: total implied variance minus normal daily variance (from the prior month's realised volatility) × the non-event days. The approximation is stated. |
| 4 | **Risk-neutral, labelled.** Risk-neutral probabilities overstate falls (investors pay for protection). The write-up says so and doesn't adjust for it, so the baseline stays a market price, not a model. |
| 5 | **Test.** On a synthetic chain priced from a known lognormal, the method recovers P(move ≤ −10%) within 1 percentage point. |
| 6 | **First use.** ORCL-POSTEARN-DROP10, if a download during US hours on 14 Dec exists. If not, it is "unavailable" for this question, and no later snapshot is used. |
