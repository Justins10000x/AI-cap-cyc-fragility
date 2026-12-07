# Audit counter-forecasts, 7 December 2026 (02:34 UTC): reasoning

Rows are in `audit/register.csv`. They use the same qids and resolution rules as the research chat's
rows (`forecasts/register.csv`), and are scored against them in the founder's tournament
(DECISIONS 2026-12-07). The probabilities are the audit chat's own judgement. They are never the
watch list's.

**Disclosure.** The audit chat is Claude, made by Anthropic, a competitor of OpenAI and a demand node
in the loop; that applies to R001 above all. Nothing here is investment advice.

**Not forecast.** P1–P6 and S1–S4. Secondary reports of the 17 Nov release exhibits are public, so the
audit's probabilities on them would be nowcasts.

**Information advantage.** These rows were stated 34 minutes after the research chat's. No relevant
news was found in between, but head-to-head scores should report the gap (see `r002_acceptance.md`).

| qid | research | audit | why the audit differs (or not) |
|---|---|---|---|
| NVDA-10Q-ONTIME | 0.60 | 0.50 | The notice says Nvidia intends to file by 9 Dec, but PwC must complete its interim review with its own internal-control opinion withdrawn and an investigation open. Filers that cite ongoing investigations miss the five-day extension often. |
| NVDA-10Q-SAME | 0.85 | 0.82 | The notice says there was no misstatement. Small risks: the Taiwan shipment review touching revenue or receivables, and no 10-Q by March. |
| NVDA-8K-402 | 0.07 | 0.06 | Agree: low, given "did not result in a misstatement". |
| NVDA-10Q-GOVT | 0.70 | 0.75 | A reported SEC probe, a reported federal export-control inquiry on Megaspeed, and the CFO's "more diligence on risk disclosures". The usual practice is to disclose receipt of requests once they exist. |
| NVDA-10Q-ACCRUAL | 0.12 | 0.08 | Companies early in an export-control matter almost always say a loss "cannot be estimated". |
| NVDA-NT10K-FY27 | 0.15 | 0.18 | The FY27 10-K needs an internal-control audit with known material weaknesses, while the investigation may still be open. |
| NVDA-8K-401 | 0.05 | 0.04 | Agree: an auditor change mid-investigation is rare. |
| TSMC-NOV-LT20 | 0.03 | 0.02 | The Q4 guide ($52.3–54.3B at NT$31.8) less October's NT$586.9B leaves about NT$540–570B a month for November and December. A sub-20% November needs under NT$412B (November 2025: NT$343.6B). |
| ORCL-RPO-DOWN-2026Q4 | 0.30 | 0.33 | RPO grew only 4.1% last quarter; OpenAI's round was half-filled; ~$12–15B a quarter is recognised out of RPO. |
| ORCL-CAPEX-CUT-FY27 | 0.10 | 0.12 | Rating pressure (S&P BBB-, Moody's negative, record CDS) gives Oracle a reason to trim, but it has always raised capex so far. |
| ORCL-SQUEEZE-2026Q4 | 0.05 | 0.05 | Agree. Operating income has been rising: $5.46B, $6.13B, $6.73B in the last three quarters, against $4.73B a year earlier. It needs a large charge. |
| WL-E1a-2026Q4 | 0.10 | 0.04 | Combined operating income would have to fall more than 4% below July–September in a seasonally strong quarter, after +20.5% y/y in Q3. |
| WL-E1b-2026Q4 | 0.15 | 0.10 | Meta is likely squeezed again. No second company was close in Q3 (Microsoft +21%, Amazon +61%, Alphabet up). |
| WL-E2-2026Q4 | 0.20 | 0.15 | Needs Q4 operating-income growth under about 9–13% y/y (depending on Q4 capex), against 20.5% in Q3. |
| WL-E2-by2027Q3 | 0.55 | 0.60 | The ratio falls mechanically while capex accelerates (A005): 18.3 → 18.0 → 15.9 → 14.6%. Capex guidance for 2027 is higher. |
| R001-C | 0.25 | 0.20 | Base rate (snapshot 20261202): since 2017 the five's combined capex has **never** fallen 20% y/y (worst −10%, 2019 Q1). Single companies have (Microsoft −55% in 2009, Amazon −27% in 2023). Capex is now +118% y/y, so a reversal of telecom-2001 size is possible but needs a demand break. Capacity is scarce (vacancy 1.4%, see the H1 steelman). |
| R001-K | 0.25 | 0.30 | **CoreWeave ~22%:** CDS ~1,314bp (25 Nov) implies a risk-neutral hazard of ~22% a year (40% recovery), ~39% over two years; real-world default rates run about half to two-thirds of that for distressed credits. Distressed exchanges also count. **Oracle junk at two agencies ~15%:** S&P is already one notch above junk, Moody's is on negative outlook, and its OpenAI dependence comes with negative free cash flow. **Union with positive correlation:** about 0.30. |
| R001-CK | 0.125 | 0.12 | P(C given K) is about 0.4. CoreWeave can fail without the five cutting capex 20%; Oracle's junk path likely comes with its own capex cut, but Oracle is only ~12% of the five's capex. |
| R001-E | 0.40 | 0.42 | SMH base rates (X023): 22.5% from any start, 37.5% after big two-year gains. Implied volatility is elevated after the Nvidia governance shock. A two-year window at ~45% annual volatility gives a high chance of a 40% drawdown from a running peak. |

**Implied futures (audit):** F1 = 1 − (0.20 + 0.30 − 0.12) = **0.62**, F2 = 0.20 − 0.12 = **0.08**,
F3 = **0.30**. The research chat's are 0.625 / 0.125 / 0.25.

**A design note on the audit's own R001 (not independent; for a fresh audit session or the founder).**
As registered, F3 ("credit-amplified bust") resolves on a single credit event at CoreWeave or Oracle,
even one that stays contained. Most of the audit's F3 probability is that: CoreWeave failing
idiosyncratically. The "amplified" part is never measured. The rules can't be edited. Suggested
instead: register a separate, stricter question, **K2: a K event plus a second credit event among
the R005 nodes, or US high-yield spreads above 6%, within 12 months**. Then "the edge breaks" and
"the edge breaks and it spreads" are scored apart.
