# A026: which US funds hold CoreWeave's and Oracle's debt (audit, 22 Dec 2026)

Source: the SEC's Form N-PORT data set for 2026 Q3 (each fund's report dated end-May to end-July 2026; SHA-256 in `a026_meta.json`). Reader: `a026_nport.py`.
Analysis: `a026_analysis.py`, output in `a026_output.txt`. **Written without looking at research's reader or results.** Not investment advice.

## Result

| | funds holding it | face value | share of all its debt then | median share of a holder's assets | loss at 40 cents recovery |
|---|---|---|---|---|---|
| CoreWeave | 689 | $5.1B | 14% | 0.27% | $3.0B |
| Oracle | 1,165 | $29.1B | 23% | 0.40% | $14.5B |

- **A default at either would not break US mutual funds.** The holdings are spread thinly. One fund in 1,554 has more than 5% of its assets in either name. If both
  failed and recovered 40 cents, six funds would lose more than 2% of their assets and none more than 5%.
- **300 funds hold both,** 44% of CoreWeave's holders. The largest combined position is 5.8% (John Hancock Investors Trust).
- **Managers:** CoreWeave is held most by BlackRock ($1.1B), Fidelity and PIMCO; Oracle by Vanguard ($6.6B), Capital Group ($4.5B) and BlackRock.
- **The other 77 to 86% is still unseen:** about $31B of CoreWeave's debt and $99B of Oracle's, with insurers, pension funds, banks, private credit, hedge funds and
  foreign investors. So this clears one channel, not all of them.

## The channel this points to: a downgrade, not a default
- **At least $10.7B of the funds' Oracle debt (41%) is in index funds and ETFs, judged by name,** mostly tracking investment-grade indexes. Many must sell bonds that leave
  their index. The exact trigger depends on the index (see the correction below).
- **Press reports put Oracle at 6 to 8.5% of the junk-bond market if it is cut,** more than three times the next-largest borrower (FT Alphaville via Sina and GuruFocus, 10 Dec;
  BigGo Finance, Dec).
- **Corrected 22 Dec (session 24): this is unlikely to reach K2's 6% line by itself.** Joining the index adds about 0.2 points at most to a 3.55% spread. All other junk bonds would
  have to widen about 2.5 points. An earlier version said R021's 33% was "likely low" for this reason. That was wrong. Workings: `../a027b_output.txt`.
- **The index rule, checked:** the ICE index in K2 uses the average of the three agencies, so it doesn't match event K exactly.

## A year earlier (N-PORT 2025 Q3)
Oracle: 869 funds and $13.2B, now 1,165 and $29.1B. CoreWeave: 326 funds and $1.3B, now 689 and $5.1B. See `a026_year_ago_output.txt`.

## Limits
- Holdings are five to seven months old: before Oracle's November notes and much of CoreWeave's third-quarter borrowing.
- **A selection flaw, found by research, is fixed.** Re-run on the shared file: the holdings are identical.
- Fund styles and managers are assigned by name, which is rough.
