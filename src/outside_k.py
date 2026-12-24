"""
outside_k.py -- what do outside prices say about event K (CoreWeave or Oracle in serious credit trouble by the end of 2028)? A check of audit A052.

A052 says 0.31 to 0.39. Its upper end rests on one step: on Polymarket "any default by end-2027" costs CoreWeave twice what "bankruptcy" does.
Rules fixed before the first run (experiments/log.csv X063), after reading A052 and both markets' prices:

  1  The comparison group. A052 takes the floor from the safest names (Microsoft, Meta ...; about 0.055). CoreWeave is not a safe name to that crowd. So the floor is
     also taken from AI companies on the same market that sell software or models and are not known for debt: Safe Superintelligence, Cohere, Mistral AI, Thinking Machines,
     Reflection, Cognition, Physical Intelligence, Runway, Midjourney, Perplexity, Fireworks AI, Figure AI, Recursion, Poolside. Their true chance is set at 2% for the year.
     Both floors are removed as A052 does: chance = 1 - (1 - price) / (1 - floor).
  2  The ratio of default to bankruptcy for CoreWeave at end-2027 is redone with each.
  3  To the end of 2028: (a) the ratio of the two hazards stays the same; (b) the gap in points stays the same.
  4  K counts only part of the extra defaults (missed payments and labelled exchanges, not covenant breaches or default ratings): 25%, 50% or 75% of the gap.
  5  Oracle and the link as in A052: 0.08, 0.13, 0.20; correlation 0.3, 0.5, 0.7. Middle and middle half over all cases, each group apart.
  6  A second source: CoreWeave's 5-year default insurance (reported/watchlist_readings.csv, newest). Yearly rate = spread / (1 - recovery), recovery 30% or 40%, held flat
     to the end of 2028, divided by 1.2, 1.5 or 2.0, because insurance costs more than the average loss. (The range is from memory of Hull, Predescu and White, 2005, for B and
     weaker names; I could not open the paper.) It pays on bankruptcy and missed payments at the parent, so it is a little narrower than K.

WHICH WAY I LEAN: my registered 0.25 is below all of this, so a lower outside figure suits me. No odds move before 7 February.

    python3 src/outside_k.py      -> results/outside_k.csv
"""
