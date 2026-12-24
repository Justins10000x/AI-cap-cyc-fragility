"""
small_builders.py -- if new money stopped for a year, how far could the smaller data-centre builders get on their own?

closed_window.py asked this of the six big spenders. The companies whose lenders have already hesitated are smaller: they build for the giants,
CoreWeave and the labs, mostly on borrowed money. Rules fixed before the first run (experiments/log.csv X061).

  who        Applied Digital, Cipher, Core Scientific, IREN, TeraWulf: every candidate in reported/census_nodes.csv that builds for AI tenants and
             files quarterly with the SEC in its data feed. Nebius is left out: its quarterly figures aren't in the feed.
  control    Digital Realty and Equinix, long-established landlords. If they look just as weak, a low number is what a landlord looks like, not a warning.
  own money  a year's operating cash flow + 75% of free cash + ALL restricted cash - debt due within a year - a year's dividends
             Restricted cash counts in full because most of it is bond money set aside to finish a building. (Leans against the thesis: some of it is a
             reserve for interest.) closed_window.py doesn't count it; the variants show both.
  spending   the latest quarter's capital spending x 4
  covered    own money / spending, never below 0. 12 x covered = months of building already paid for
  grid       cash flow: last four quarters, or last two x 2; spending: latest x 4, or last four; free cash kept 0/25/50%; restricted cash counted or not;
             debt rolled over 0/100% (48 variants)
  due        debt shown as current on the balance sheet; 0 if the balance sheet has no such line (read by hand, reported/small_builders.csv)
  promised   signed commitments to spend, from the filing's own words (same file). own money / promised is shown beside covered
  since      a second reading adds money raised after the balance date and debt from it that falls due within a year (same file)

A test of dependence, not a forecast. Companies would slow down before running out, and tenants may step in.

    python3 src/small_builders.py      -> results/small_builders.csv, small_builders_grid.csv
"""
