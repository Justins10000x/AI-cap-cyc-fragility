# Scorecard

**Since 7 December 2026, every stated probability is a row in
[`forecasts/register.csv`](forecasts/register.csv).** Each is scored by `python src/forecasts.py score`
from outcomes entered by the chat that didn't originate the question. The rules are in
[`forecasts/README.md`](forecasts/README.md). This file summarises the record. Brier score =
(probability − outcome)²: lower is better, and always saying 50% scores 0.25.

## Forecasts: the record (resolving data not public when stated)

**Resolved: 0.** Open: 57 research-chat forecasts and 34 audit-chat counter-forecasts (9 Dec).
The record has no scored forecast yet.

Next to resolve:

| when | data | questions |
|---|---|---|
| by 9 Dec (US) | Nvidia's late 10-Q | NVDA-Q3-P1…P6 (stated 17 Nov), NVDA-10Q-ONTIME, NVDA-10Q-SAME, NVDA-10Q-GOVT, NVDA-10Q-ACCRUAL |
| ~10 Dec | TSMC November revenue | TSMC-NOV-LT20 |
| ~10–14 Dec | Oracle's Sep–Nov quarter | ORCL-RPO-DOWN-2026Q4, ORCL-CAPEX-CUT-FY27; ORCL-SQUEEZE-2026Q4 on its 10-Q |
| late Jan – Feb | the big four's Oct–Dec quarter; FRED releases | WL-E1a, WL-E1b, WL-E2-2026Q4, WL-H1…H4 |
| 2027 | easing lights (`WATCHLIST.md` v1.6) | X1…X8 easing and stress sides |
| 2027 | credit-structure lights (`WATCHLIST.md` v1.7) | Y1…Y8 stress and easing sides |
| to Mar 2029 (K2: Dec 2029) | the three futures | R001-C, R001-K, R001-CK, R001-K2, R001-E (`HYPOTHESES.md`) |

## Nowcasts: scored separately, not part of the record

The resolving data was already public when these were stated (audit findings A004 and A009).

| stated | event | probability | outcome | Brier |
|---|---|---|---|---|
| 2026-12-02 | M1 trips on its first computation | 20% | happened (crossed 9 Nov) | 0.640 |
| 2026-12-02 | M2 (CoreWeave distance to default < 1.0) at a month-end before 31 Mar 2027 | 35% | happened (30 Nov: 0.90) | 0.423 |
| 2026-11-30 | S1, S2, S3, S4 on Nvidia's October-quarter 10-Q | 10%, 20%, 10%, 5% | open until the 10-Q; the 17 Nov release figures say none trips | — |

What the nowcasts do show: on M1 and M2 the research chat was slow to see stress that was already
in public data. That is a lesson about checking the data before stating a probability, not
evidence about forecasting skill.

---

## Original scorecard (2–3 December 2026), kept as written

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
