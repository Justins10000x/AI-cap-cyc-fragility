# Scorecard: every stated probability, scored when it resolves

Rule: a probability is written down, with its date, before the data. When it resolves, it is
scored here and never edited where it was first stated. Brier score = (probability − outcome)²,
where the outcome is 1 if the event happened and 0 if not. Lower is better; always saying 50%
scores 0.25.

| stated on | event | probability | resolved on | outcome | Brier |
|---|---|---|---|---|---|
| 2026-12-02 | M1 trips on its first computation | 20% | 2026-12-03 | happened | 0.640 |
| 2026-12-02 | M2 (CoreWeave distance to default < 1.0) trips at a month-end before 31 Mar 2027 | 35% | 2026-12-03 (Nov month-end 0.90) | happened | 0.423 |

**Running mean Brier: 0.531 (n = 2).** Worse than a coin flip so far. Both misses were
under-estimates of stress:
- **M1:** the November sell-off was already under way when it was registered, and the AI-basket
  data had not been looked at.
- **M2:** the probability did not allow for CoreWeave's next 10-Q adding $12B of debt.

**Still open:**
- the six Nvidia Q3 FY27 predictions (`PREDICTIONS_nvda_q3fy27.md`)
- E1a 10%, E1b 15% and E2 20% on the Oct–Dec 2026 quarter, and E2 55% by Jul–Sep 2027
- S1 10%, S2 20%, S3 10% and S4 5% on Nvidia's October-quarter 10-Q
