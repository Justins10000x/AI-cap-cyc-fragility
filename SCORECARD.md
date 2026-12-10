# Scorecard

**Since 7 December 2026, every stated probability is a row in
[`forecasts/register.csv`](forecasts/register.csv).** Each is scored by `python src/forecasts.py score`
from outcomes entered by the chat that didn't originate the question. The rules are in
[`forecasts/README.md`](forecasts/README.md). This file summarises the record. Brier score =
(probability − outcome)²: lower is better, and always saying 50% scores 0.25.

## Forecasts: the record (resolving data not public when stated)

**The first ten forecasts resolved on 10 December** (Nvidia's 10-Q, filed 9 Dec; TSMC's November
revenue). The outcomes were entered by the audit chat (`audit/outcomes.csv`), and the research chat
checked them.

| question | research | audit | outcome | research Brier |
|---|---|---|---|---|
| NVDA-10Q-ONTIME: 10-Q filed by 9 Dec | 60% | 50% | yes (16:41 ET, 9 Dec) | 0.160 |
| NVDA-10Q-SAME: main figures match the release | 85% | 82% | yes (all four identical) | 0.023 |
| NVDA-10Q-GOVT: a government inquiry disclosed | 70% | 75% | yes (SEC, DOJ and Commerce "are investigating") | 0.090 |
| NVDA-10Q-ACCRUAL: a dollar figure on export-control losses | 12% | 8% | no ("cannot estimate") | 0.014 |
| TSMC-NOV-LT20: November growth below 20% | 3% | 2% | no (+63.5%) | 0.001 |
| NVDA-Q3-P1: guarantees ≥ $108.5B | 80% | — | yes ($118.0B) | 0.040 |
| NVDA-Q3-P2: equity investments > $99B | 70% | — | yes ($114B) | 0.090 |
| NVDA-Q3-P3: private-stake additions ≥ $5B | 70% | — | yes ($15.4B) | 0.090 |
| NVDA-Q3-P5: AI-cloud commitments ≥ $36B | 70% | — | **no ($32B)** | **0.490** |
| NVDA-Q3-P6: largest customer 12–20% | 75% | — | yes (14%) | 0.063 |

**Research chat: mean Brier 0.106 over 10 forecasts** (a coin flip scores 0.25).
- The P1–P6 rows had their resolution lines fixed after the statement (7 Dec, before the 10-Q) and
  are flagged in the scores.
- Without them, the mean is 0.058 over 5.

**Head to head on the 5 shared questions: research 0.058, audit 0.070.** Both chats forecast these,
and the audit stated its probabilities 34 minutes later.

- **The one bad miss, P5.** Nvidia cut its commitments to buy cloud capacity from neoclouds
  (Nvidia's own term) from $36B to $32B in the quarter, which the forecast didn't expect. It is the
  only one of the six P predictions about Nvidia expanding the loop that went against expansion.
- **Still waiting:** P4, S2 and S4 resolve from the next data download, because their rules name
  scripts run on company facts.
- **Too early for calibration:** ten forecasts can't show it. The Murphy split starts at 20.

Next to resolve:

| when | data | questions |
|---|---|---|
| next download | Nvidia's 10-Q in the company facts | NVDA-Q3-P4; nowcasts S2, S4 |
| 14 Dec (US) | Oracle's Sep–Nov quarter | ORCL-RPO-DOWN-2026Q4, ORCL-CAPEX-CUT-FY27; ORCL-SQUEEZE-2026Q4 on its 10-Q |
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
