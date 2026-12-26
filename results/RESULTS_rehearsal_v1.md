# A rehearsal of the 7 February update (25 December 2026)

Made-up readings only. Research's own sealed table (hash checked first), research's prior; nothing here shows what the table says. Rules committed before the run (a17c978, X065). Code: `src/rehearsal.py`. It repeats the audit's A059 on the other table and measures one of its guesses.

**The update will sound surer than it should. When it gives one future 80% or more, it says about 90% and is right about 76% of the time, if the lights move together as much as prices suggest.** It multiplies the evidence as if every block were independent, and one bad month moves several at once.

| 60,000 worlds each | headline says | headline right | half weight says | half weight right | average penalty, headline | half weight | no update |
|---|---|---|---|---|---|---|---|
| blocks independent | 88% | 88% | 83% | 92% | **0.711** | 0.748 | 0.903 |
| a little together | 89% | 81% | 85% | 87% | 0.816 | **0.782** | 0.903 |
| together | 90% | 76% | 85% | 82% | 0.902 | **0.814** | 0.903 |
| credit link as measured (0.46; range 0.18 to 0.58) | 90% | 77% | 85% | 82% | 0.897 | **0.811** | 0.903 |

(Says and right: only worlds where that line gives a future 80% or more. A lower penalty is better.)

- **Agreed with the audit:** the registered headline stays, and a second line with every block's evidence at half weight is always shown beside it. My rule was fixed beforehand: agree if half weight wins in both linked cases. It does. `src/lr_update.py` prints it.
- **When blocks move together, the headline is worth almost nothing:** 0.902 against 0.903 for not updating at all. Half weight keeps about half of what the evidence would be worth if the blocks were independent.
- **How far do the credit blocks move together? About 0.46, and nine times in ten somewhere from 0.18 to 0.58** (the audit's redraw, A060; mine gives 0.19 to 0.57). Measured on 40-day changes in the junk-bond spread, six private lenders' shares, CoreWeave's shares and Oracle's shares since CoreWeave listed. The audit guessed 0.3 and 0.5.
  - CoreWeave and Oracle move together most (0.67). Private lenders move least with either (0.18 and 0.21).
  - It is a rough figure: only nine separate 40-day periods. It doesn't change the decision, because half weight also wins at 0.3. The three pairs without CoreWeave give 0.48 over 17 periods.
  - It leans high. Prices move with the market every day; a rating or a drawn guarantee doesn't.
- **Still a guess:** how far the other blocks move together (0.1 or 0.2). Capital spending and cloud growth come out once a quarter, so there is no history to measure.
- **As I expected** before the run: the same picture as A059, half weight better in both linked cases, and a link between 0.4 and 0.6.
