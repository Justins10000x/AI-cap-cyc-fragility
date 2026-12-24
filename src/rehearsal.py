"""
rehearsal.py -- the 7 February update rehearsed on made-up readings, with research's own table (the audit's A059, repeated as it asked), and one of its guesses measured.

A059 found the update too sure of itself when the blocks move together, and proposes a second line with every block's evidence at half weight. How far they move together was a
guess there. Rules fixed before the first run (experiments/log.csv X065), after reading A059 and Astra's AS031:

  A  The test. Research's sealed table (sha256 in forecasts/lr_tables_research.sha256, checked before use) and prior. Worlds are drawn in which each block has exactly the table's
     chances given the future, tied by a common factor and a credit factor, as in A059: links 0 and 0; 0.1 and 0.3 for credit; 0.2 and 0.5. B8 gives no reading. 60,000 worlds each.
     Scored: average penalty (minus the log of the chance given to the true future), and how often it is right when it gives a future 80% or more.
     Weights 100%, 70%, 50%, 30%, and the three strongest blocks. RESEARCH AGREES to the half-weight line if it beats the headline in both linked cases.
  B  The measurement. Four credit blocks have a daily price behind them: broad credit (the US junk spread, B11), private credit (six listed lenders' average price, B14), neocloud
     credit (CoreWeave's shares, B10) and Oracle credit (Oracle's shares, B12). 40-trading-day changes, about the length from the start to the update, each turned so that up is
     worse, ranked and turned to normal scores. The link is the average correlation over the six pairs, from CoreWeave's listing (28 March 2025) on; the three pairs without
     CoreWeave also from December 2023. Then A is run once more with the measured credit link and 0.2 elsewhere.
     It leans high: a price moves with the market every day, a rating or a drawn guarantee doesn't. And prices that move together because the bust has begun are evidence, not noise.
Nothing printed shows what the table says about any block. No real reading is used.

    python3 src/rehearsal.py link                        -> results/rehearsal_link.csv      (needs data/)
    python3 src/rehearsal.py test <research's table>     -> results/rehearsal_test.csv
"""
