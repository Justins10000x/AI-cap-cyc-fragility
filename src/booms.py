"""
booms.py -- how often does a spending boom end in a cut of 20% or more? A check on event C, which both chats priced by judgement (research 0.25, audit 0.20).

C: the five's combined quarterly capex is 20% or more below the same quarter a year earlier, in any quarter from 2027 Q1 to 2028 Q4 (HYPOTHESES.md).
Rules fixed on 28 December 2026 (experiments/log.csv X067, X068), before part 1 was run and BEFORE THE DATA FOR PART 2 EXISTED HERE.

PART 1, on data we hold. The giants' own history: a floor, because it holds no bust.
  a  Combined capex of the five by calendar quarter since all five report it. Whole years of quarter-to-quarter growth are redrawn (so seasons stay in place), 50,000 paths from the latest
     quarter to 2028 Q4. Average growth set four ways: as in history; to analysts' path (reported/capex_forecasts.csv: 1,100 in 2027, then +6% and +12% in 2028); none after 2026.
     Shown: the share of paths where C happens.
  b  The five one at a time: every quarter whose last four quarters are 1.5 times or more those of two years before; did any of the next eight quarters fall 20% or more on the year?
     Quarters in a row are one episode.
  c  How far below analysts' 2028 path spending would have to be for C to happen in the middle of 2028.

PART 2, on data to be downloaded (python3 src/fetch_data.py --only booms --sec-contact ...). No company or series is picked by hand.
  d  Companies. Every US filer's yearly capital spending, 2009 to 2025 (SEC frames; PaymentsToAcquirePropertyPlantAndEquipment, or PaymentsToAcquireProductiveAssets for a filer that never uses the
     first). BOOM: 1bn or more in the year, and at least twice the year two years before. CUT: 20% or more below the year before, in either of the next two years. Boom years 2011 to 2023.
     Every boom year counts; errors are clustered by company. Shown beside it: cuts of 10% or more; booms of 3 times; 10bn or more; booms two years running, as now; the same rate without a
     boom; and companies that vanish before two years are up, as a line of their own.
  e  Groups of five. C is about five companies added up, and one can offset another. 20,000 random groups of five from the same boom year, spending added up, same test.
     Random companies share less than five rivals in one race do, so (e) is a low guess for C and (d) a high one. THE OUTSIDE RANGE FOR C IS (e) TO (d).
  f  Types of investment. Every quarterly, current-dollar, seasonally adjusted series for a type of US private nonresidential fixed investment in FRED's GDP release, chosen by its title, lowest level
     only. BOOM: the last four quarters 1.5 times or more those of two years before. CUT: as in C, any of the next eight quarters 20% or more below a year earlier. A run of boom quarters is one
     episode, dated at its start; a new one needs eight quarters without a boom. Also at 2 times, and from 1985 on (the 1970s booms are partly inflation).
  Yearly data hide short cuts: a quarter 20% down can sit in a year 10% down. So the 10% line in (d) and (e) is shown beside the 20% line, and (f) is on C's own terms.

WHAT IT CAN AND CAN'T DO. It gives the outside view: what happened to spending like this, not to this spending. No odds move before 7 February. If 0.25 lies outside the range, the next registered
forecast of C needs a stated reason.

    python3 src/booms.py own       -> results/booms_own.csv        (part 1)
    python3 src/booms.py outside   -> results/booms_outside.csv    (part 2, needs data/booms/)
"""
