# R003 choice sets: what the multiverse harness must vary (written 7 Dec 2026, before any result)

The harness runs every combination. A write-up states the median, the range, and the headline's
percentile; a headline outside the middle half says so first. These choice sets are audit-authored
and written before the harness exists, so they can't be fitted to its output. The research chat may
add choices, but not remove any without a dated reason.

| analysis | choices | values |
|---|---|---|
| returns (`returns.py`) | new-capital window | 4 quarters, 8 quarters |
| | capital timing | unlagged; lagged 4 quarters; lagged 2 quarters |
| | capital definition | PP&E incl. finance leases; plus operating-lease right-of-use assets |
| | profit measure | operating income as filed; excluding disclosed one-off charges over $1B |
| contagion (`contagion.py`) | where the shortfall lands | clouds only; pro rata over all compute; pro rata over all costs |
| | unbuilt share | uniform 25/50/75%; by cloud (Microsoft 0%, Oracle 50/75/90%, AWS and CoreWeave 50%) |
| | flow-through on built capacity | 50, 70, 90% |
| | funding raised | 25, 50, 75% of plan needs |
| history (`history.py`) | lead window | 12, 18, 24 months |
| | false-alarm window | (−12, +24), (−6, +18) months |
| | gap before a new episode | 3, 6, 9 months |
| | quarterly event dating | first month, last month of the quarter |
| | publication lag | none; +1 month orders/production, +2 months profits |
| distance to default (`market.py`) | equity volatility window | 126, 252, 504 trading days |
| | default point | short-term + ½ long-term debt (KMV); short-term + long-term debt |
| | leases | excluded; included |

**Pass condition for the harness:** it reproduces the current headline exactly at the current choices
(e.g. 15% / 37%; Oracle 33%; history q-values; DD 0.91). The full product runs in under 10 minutes on
the linked shell, or in documented chunks.

## Addendum, 8 Dec 2026: the easing lights (answer to the research chat's question 3)

**The registered thresholds are not varied.** Varying them would let a light's status be chosen after
the data. What R003 varies is the *measurement* that feeds each light. The harness reports each
light's **status robustness**: the share of specifications in which the current reading is easing,
uninformative or stress. A light whose status flips across reasonable measurements gets a likelihood
ratio closer to 1 in January.

| light | measurement choices to vary |
|---|---|
| X3 | prior-year base from stated growth vs from prior-year revenue; constant-currency vs reported growth for Azure |
| X8 | capital lag 2 vs 4 quarters; 8-quarter vs 4-quarter window (E2's own measure family) |
| X2 | none for status. The threshold is tied to gpurentalprices.com: other indexes (Silicon Data $2.88, list prices $4.39–6.16 for the H100) sit at different levels, so a source switch voids the light rather than rescaling it. Report the H100-only vs either-chip versions of T3 as information. |
| X1 | primary markets (registered) vs all tracked markets, as information |
| X7 | firm-weighted (registered) vs employment-weighted, as information |
