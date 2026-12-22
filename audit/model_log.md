# Which model wrote the audit's forecasts

The audit chat's model can change mid-project. A change is a confounder in the tournament and in R023, so it is logged here.

| from (UTC) | model | basis |
|---|---|---|
| before 2026-12-13 | not recorded | no log was kept in sessions 1-12 |
| 2026-12-13 | Claude Opus 5.5 | the session's own environment notice |
| 2026-12-22T01:18Z | Claude Opus 5.6 | switched by the founder |

- **Rows on either side:** every audit row stated before 2026-12-22T01:18Z predates Opus 5.6. The two A1 counter rows were entered
  after the switch, but their probabilities were set before it (session 17).
- **The sealed January tables** (`lr_tables_audit.sha256`) were written on 17 Dec, before the switch. They are not revised.

**The other chats, as reported by the founder on 22 Dec 2026 (2026-12-22T02:47Z):** research, the audit and T3 all run Claude Opus 5.6. Research's switch is in
`forecasts/model_log.md`. T3's 65 rows were stated on 13 Dec, before the switch, so T3's record also splits there. Astra is an OpenAI model.
