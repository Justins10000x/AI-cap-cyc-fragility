# Which model wrote the research chat's forecasts

The research chat's model can change mid-project, which confounds the tournament and R023, so it is logged
here (proposed by the audit, 22 Dec 2026; its own log is `../audit/model_log.md`).

| from (UTC) | model | basis |
|---|---|---|
| before 2026-12-22T01:17Z | see each commit's `Co-Authored-By` line (Claude Opus 5.5 since at least the December forecasts) | git history |
| 2026-12-22T01:17Z | Claude Opus 5.6 | switched by the founder |

- **Every research forecast row to date** was stated before the switch.
- **The sealed January tables** (`lr_tables_research.sha256`) were written before the switch and are not revised.
