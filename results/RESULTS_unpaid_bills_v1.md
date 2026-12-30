# Equipment received but not paid for: an early sign of a spending cut? (29 December 2026)

Code: `src/unpaid_bills.py` (X071). Rules committed before the run (f3d0180). Rebuilt separately by the audit (A073). Not advice.

**A small one, for one company, one quarter ahead. Not good enough for a warning light. Today it doesn't point to a cut.**

The idea: when a company stops ordering, deliveries stop first, while cash still goes out for what has already come. So the pile of unpaid equipment should shrink before spending does.

| | link with next quarter's change in spending growth | quarters |
|---|---|---|
| **Meta, one quarter ahead (main line)** | **0.39** (chance 4%, the lowest this test can give) | 31 |
| the same, with this quarter's growth held fixed | 0.34 (audit's version 0.27) | 31 |
| Meta, two and four quarters ahead | 0.27 and 0.22 | 30, 28 |
| a pile that never changes (no information) | 0.13 | 31 |
| Oracle, one quarter ahead | 0.48, but 0.25 with growth held fixed | 10 |

- **I expected about 0.3 one quarter ahead, and got 0.39.** I expected nothing at four quarters, and 0.22 isn't quite nothing.
- **It fails its own rule for a light:** the sign had to hold in two more companies, and only Oracle has enough quarters.
- **The one cut it covers:** Meta's spending fell 30% in the third quarter of 2023. The pile was down 15% on the year one quarter earlier. One case.
- **Part of it is arithmetic,** because spending is on both sides. That is worth 0.05 to 0.12 of the link.

## Where the piles stand

| | unpaid, $B | a year before | weeks of spending |
|---|---|---|---|
| **Amazon** *(added 31 December)* | 48.5 | 21.7 | 8 |
| Alphabet | 35.9 | 14.6 | 9 |
| Meta | 21.1 | 9.1 | 8 |
| **CoreWeave** | 11.8 | 4.8 | **16** |
| SpaceX | 11.8 | 3.6 | 8 |
| Oracle | 6.8 | 6.9 | 3 |
| IREN | 2.5 | 0.1 | 15 |

- **These companies, IREN aside, owe suppliers $136B for equipment already delivered, 2.2 times a year ago.** (On 29 December this said $87B, without Amazon.) Amazon's, Alphabet's and Meta's piles are growing with their spending, so nothing here says they are about to cut.
- **Oracle's hasn't grown while its spending went up 2.6 times.** That fits its own plan: about half the pace over the next two quarters (`RESULTS_yardsticks_v1.md`).
- **CoreWeave owes its suppliers more than a full quarter's spending,** on top of $47.5B of debt. If it failed, they would lose too. Added to `reported/contagion_edges.csv`.

## On the way
- Until 2019 Meta used the same label for the *change* in the pile. The script stopped on a negative figure, and those years are left out: 31 pairs, not 50. That choice was made before any link was computed.
- Amazon's quarterly figures are changes in the pile and its yearly ones the pile itself. I first left it out for not adding up; together they do. Microsoft reports none.
- A first check on fewer quarters gave 0.51 to 0.62 with the controls. It used 27 quarters because one control needs a longer run-up. The table has the full sample.
