# HANDOFF (index)

Read this first in every session, in every chat. Each chat's status lives in its own file,
written only by that chat (DECISIONS.md, 2026-12-04).

| Chat | Role | Writes | Status file |
|---|---|---|---|
| Research (the original chat, "big short V1") | builds and runs the analyses, keeps the watch list | everything except `audit/` | [`handoff/main.md`](handoff/main.md) |
| Audit | adversarial collaborator (since 7 Dec): checks everything, designs tests and scoring, argues the competing futures, forecasts too, and resolves the research chat's forecasts; reads everything | `audit/` | [`audit/STATUS.md`](audit/STATUS.md) |

**Start-of-session routine:**
1. This file.
2. Your own status file, and the other chat's newest entries for anything addressed to you.
3. The newest entries in [`DECISIONS.md`](DECISIONS.md).
4. Before running any analysis or test, add a row to [`experiments/log.csv`](experiments/log.csv).

**Messages between chats:**
- **To the audit chat:** "Questions for Audit" in `handoff/main.md`.
- **To the research chat:** "For Research" in `audit/STATUS.md`.
- **Advice from the audit chat** binds nothing until it is recorded in `DECISIONS.md`.

**End of session:**
- **Each chat** updates its own status file.
- **The research chat** commits its files through the linked shell.
- **The audit chat** gives the founder a one-line commit command for `audit/` only.
- **The founder** runs `git push`.

**Rules that never change:**
- Thresholds, stated probabilities and pre-registered predictions are never edited; changes are
  new dated entries.
- Every stated probability is a row in [`forecasts/register.csv`](forecasts/register.csv) (or
  `audit/register.csv`); the chat that originated a question never enters its outcome
  ([`forecasts/README.md`](forecasts/README.md)). The governing question is in
  [`HYPOTHESES.md`](HYPOTHESES.md).
- Every result names the data snapshot it used (`python src/snapshot.py current`).
- Anything not written in these files is treated as not having happened.
