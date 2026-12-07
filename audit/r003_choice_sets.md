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
