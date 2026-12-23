# R008 acceptance test and fixed rules: History v2 (written 12 Dec 2026 NZ, before its data exists)

History v2 re-tests the long-history lights with the data that was known at the time, with
decoupled events, negative controls, and a stronger credit measure. The rules below are fixed now,
before the excess-bond-premium and first-release files have been downloaded. Audit-authored (R000
rule 1), so this is not an independent design review. History v1's numbers and rules stay as
published; v2 sits beside them.

## Fixed rules

1. **Real-time inputs.** For orders (NEWORDER, A34SNO), IT investment (Y033RC1Q027SBEA), profits (CP)
   and chip production (IPG3344S), each value enters at its **first-release date**, the
   `realtime_start` that FRED returns with `output_type=4`, not at its reference period.
   - **When a signal is on.** At month-end *t*, a signal uses only values whose first release is on or
     before *t*.
   - **This replaces fixed publication lags,** so no lag is assumed by hand.
2. **The approximation is stated, not hidden.** First prints compared with first prints (e.g. y/y
   growth) are not exactly what was known on the day, because the year-ago value had been revised by
   then. Write-ups say so. If all-vintage data (`output_type=2`) can be fetched within the API limits,
   the vintage-as-of-*t* version is computed too, as a pre-registered check. The two are reported side
   by side, and neither is chosen after seeing results.
3. **Events stay on today's revised data.** The events are what actually happened. v1's capex,
   supplier and equity event rules and dates are unchanged.
4. **Decoupling (A007).** H3 (`capex_decel`) and H4 (`earnings_squeeze`) are built from the series
   that defines capex events.
   - **v2's main multiple-testing family** excludes those two signals × capex events.
   - **Those two pairs** are reported in a separate table labelled "mechanically coupled; not a test".
5. **Credit analogue added: the excess bond premium** (Federal Reserve file, monthly). Two rules, both
   fixed now and not tuned:
   - **A7a:** EBP above zero, the level Gilchrist–Zakrajšek read as investors pricing more risk than
     default expectations justify;
   - **A7b:** EBP at least 0.5 points above its 12-month low (A4's Baa rule at half the step).

   The EBP is not revised in the way the macro series are, so it is used as published.
6. **Scoring is unchanged from v1:** windows of 24, 12 and (−12, +24) months, a 6-month gap, 2,000
   circular shifts of at least 24 months, BH across the v2 family. R003's choice sets apply as a
   multiverse around it, reported, not chosen from.
7. **Negative controls, defined mechanically:**
   - **A "hot but safe" quarter:** IT-investment y/y growth of 10% or more (final data) for four or
     more consecutive quarters, with **no** capex event in the 24 months that follow.
   - **What is reported:** each light's share of months on, and the episodes it starts, inside those
     windows, against its rate outside them.
   - **What it means:** a light that fires as often in hot-but-safe booms as before downturns has no
     skill at telling a boom from a bust, whatever its q.
   - **Named periods:** dates such as 2010–11 or 2017–18 may be named only after the rule has found them.
8. **Leave-one-event-out.** Each pair's skill and q are recomputed with each event dropped in turn.
   "Robust" in v2 means q ≤ 0.10 in **every** leave-one-out run. Otherwise a pair is "borderline" or
   "no skill", as in v1.

## Must pass

| # | requirement |
|---|---|
| 1 | Rules 1–8 implemented as written. Any departure is logged in `experiments/log.csv` before the run, with its reason. |
| 2 | **Same-data check:** with real-time inputs turned off, v2 reproduces v1's `history_scores.csv` exactly on snapshot 20261202. That isolates the effect of real-time data. |
| 3 | **Real-time sample stated:** the first month each first-release series covers. If it starts after 1986, the real-time results cover the shorter sample, reported beside v1 on that same subsample, and **never spliced** with revised data. |
| 4 | **Trial count:** v1's 23, plus the rules above (A7a, A7b, the real-time variant, and the all-vintage check if fetched), logged before running. |
| 5 | **The watch-list H1–H4 rules are not changed.** v2 feeds January's likelihood ratios only. Should a v2 result undercut an H-light, that goes in a dated note, as with M1. |
| 6 | **The FRED key** never appears in any file, log or output (fetch_data's masking is tested). |
| 7 | **Data snapshot named;** EBP and first-release files included in its manifest. |

## Not included, and why

- **Credit-market sentiment in the López-Salido–Stein–Zakrajšek sense** needs issuance data by
  credit quality, which free sources don't carry. It is dropped rather than approximated badly.

## Amendments, 23 December 2026 (asked by research; written before any real-time result was seen)

1. **Y033 becomes Y034** in rule 1, and wherever these rules say "IT investment": the capex events in rule 3 (now X054's dates) and the hot-but-safe windows in rule 7. The old series is used once more, in must-pass 2, because
   that test only checks that the code reproduces v1.
2. **Build the real-time version only where it can teach something** (`history2/a036b_power.py`, `a038_null_test.py`):
   - **Yes:** H1 (orders, NEWORDER): real time from May 1998, six downturns. The two excess-bond-premium rules, as planned. H4 with **profits in real time and investment revised**, from 1986, labelled "half real-time" and kept in rule 4's "not a test" table.
   - **No:** H3, a fully real-time H4, A34SNO and chip production. They would cover one to three downturns. Even a light that warned before each one and was never wrong couldn't get p below about 0.15.
   - **For those four, report only** how often the first figure and today's figure give a different on/off reading, over the months both exist. That says how far to trust the reading on the day. It is a description, with no p value.
3. **Rule 6: the p value must be calibrated** (A038). Report, beside the published one, the share of all slides, including those under 24 months, that would earn a published p at least as small. The q values use the calibrated p. "Robust" in rule 8 means that q.

4. **"Robust" rests on random spells (X058's method), added 23 December 2026, evening** (`history2/a043_ruling.md`, `a042_check_v2.py`). Report the calibrated slides beside them. Reason: both tests are honest, but slides can't reach the small p values
   that 28 pairs need, even for a light that works. It changes no verdict in v2.

5. **Two changes for FUTURE tests only, added 24 December 2026** (Astra AS012; `history2/a049_output.txt`).
   - **Leaving a downturn out must leave its warnings out too.** The old way drops the downturn but keeps the light's warning of it, which then counts as a false alarm. That asks "what if it had never happened?" The question is "what if we hadn't looked at it?" So warnings whose only downturn was dropped aren't judged, for the real light and the random ones alike.
   - **A warning counts only if it comes at least one month ahead.** A light that comes on in the same month as the downturn is not a warning.
   - **Written after seeing what each does to H1 and H4, so neither can change their verdict.** The first helps them (worst p 0.028 and 0.034, against 0.077 and 0.092). The second hurts them (0.050 and 0.046 with every downturn in). Together the worst p is 0.092 and 0.106, so they would still fail. Both stay "borderline".
