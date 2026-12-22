"""A027, part 2: a better starting chance for Oracle, and whether its downgrade could take junk spreads to K2's 6%. Read-only.
    python -B audit/a027b_oracle_anchor.py    -> audit/a027b_output.txt
Outside inputs (read 22 Dec 2026):
  1,908 and 2,770 firm-quarters: all of bond, equity and CDS ratings at least two notches below Moody's, then downgraded / not downgraded by
    Moody's within four quarters (Hasan and others, 'Market-implied ratings and their divergence', US firms 2002-2014, Table 1 panel D).
  Oracle's weight in the junk index if cut: 6.1% (FT Alphaville and Yahoo, 10 Dec) to 8.5% (press estimate, 20 Dec). Junk spread 3.55% (FRED, 4 Dec).
  Oracle's spread, 3.5% to 6%: an assumption around its 5-year CDS (3.7-4.2%) and its 2046 bond (4.1 points over Treasuries).
The second-agency step (20% to 50%) is audit judgement, not data."""
import sys; sys.path.insert(0, "audit"); import io, contextlib, itertools
with contextlib.redirect_stdout(io.StringIO()): import a025b_contagion_check as c
out = []; P = lambda s="": (out.append(s), print(s))
q = 1908 / (1908 + 2770)
P(f"1. When all three markets sat two or more notches below Moody's, Moody's cut within a year {q:.0%} of the time (any size of cut)")
P("   S&P is at BBB-, so any cut there is junk. K also needs Moody's or Fitch to fall two notches.")
for s in (.2, .3, .4, .5): P(f"      if a second agency follows by two notches {s:.0%} of the time: {q*s:.0%} for two-agency junk")
P("2. R021 at those starting chances (correlation only, tau 0.5)")
for p in (.07, .10, .15, .20): P(f"      Oracle alone {p:.0%}: follows CoreWeave {c.second('crwv','orcl',p0=p)[0]:.0%}; CoreWeave follows Oracle {c.second('orcl','crwv',p0=p)[0]:.0%}")
P("3. What Oracle joining the junk index does to its spread, before any selling pressure on other bonds")
now, line = 3.55, 6.0
for w, s in itertools.product((.061, .085), (3.5, 4.5, 6.0)):
    P(f"      weight {w:.1%}, Oracle at {s:.1f}%: index {(1-w)*now+w*s:.2f}%; every other junk bond would need to widen {(line-w*s)/(1-w)-now:+.2f} points to reach 6%")
P("4. ICE's index uses the average of the three ratings (BBB- = 10, BB+ = 11). Junk when the average rounds to 11 (rounding rule from memory)")
name = {8: "BBB+", 9: "BBB", 10: "BBB-", 11: "BB+", 12: "BB", 13: "BB-"}
for t in ((10, 9, 9), (11, 9, 9), (11, 10, 10), (12, 10, 10), (11, 11, 9), (11, 11, 10)):
    a = sum(t) / 3; two = sum(x >= 11 for x in t) >= 2; P(f"      {' / '.join(name[x] for x in t):22s} average {a:.2f}: {'junk index' if a >= 10.5 else 'stays'}; K {'yes' if two else 'no'}")
open("audit/a027b_output.txt", "w").write("\n".join(out) + "\n")
