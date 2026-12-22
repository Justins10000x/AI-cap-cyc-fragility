# CoreWeave | How much spending can rollover alone support?

Astra AS002 · 22 December 2026 NZ · Snapshot 20261218 · USD billions

**The first question for diligence is how much spending is unavoidable after committed project financing.** Even if all maturing debt is renewed at unchanged rates and trailing operating cash flow repeats, opening cash plus operations support $11.02B of spending, or 39.9% of the trailing pace. At unchanged spending, $16.59B must come from additional sources. A business funding long-lived assets with new capital can bridge this gap. The calculation alone says nothing about whether that capital is available.

This is a 12-month scenario starting at the 30 September 2026 balance sheet and ending 30 September 2027. The filing was released in November. It is neither a December cash estimate nor a backtest of a September forecast. A positive ending balance can conceal a cash shortage earlier in the year.

## What the filings support

CoreWeave had $4.122B cash and equivalents. Restricted balances of $2.282B are excluded. The debt principal due is $10.974B. Current finance lease liability adds a $0.296B principal proxy. The project's larger repricing estimate includes assumed new borrowing. Using that as debt already due would double count growth financing.

Trailing operating cash flow of $7.197B includes a $6.264B increase in customer contract liabilities. Removing that contribution leaves $0.933B. Net liability growth is a proxy for the working capital benefit, not gross customer advances. Zero repeat means no net growth, not a refund or a loss of contracted sales. Opening cash is spent down to zero in the limits below.

| Net contract liability growth repeated | Maximum capex at full rollover | At 25% of trailing capex | At 50% | At 100% |
|---|---:|---:|---:|---:|
| None | $4.76B | −$2.15B | −$9.05B | −$22.86B |
| Half | $7.89B | +$0.99B | −$5.92B | −$19.73B |
| All | $11.02B | +$4.12B | −$2.79B | −$16.59B |

The last three columns show closing cash before new money, with full rollover and unchanged rates. Negative values are additional financing requirements. Historical cash purchases of PP&E were $27.618B. Reducing spend while keeping receipts constant is an optimistic isolation exercise. Some contracts may require construction before customers pay.

## Which shock exhausts the buffer?

To isolate the channels, use a deliberately reduced spending example. Capex falls to one quarter of the trailing amount, half the contract liability increase repeats, all principal rolls and the cash buffer is $0.987B. These choices demonstrate the mechanics. They are not calibrated forecasts. Each row below varies one input from that example.

| Boundary | Break-even | Interpretation |
|---|---:|---|
| Minimum rollover | 91.01% | Maximum $0.987B principal repaid from cash |
| Minimum net advance growth retained | 34.25% | Share of trailing net increase |
| Minimum collection | 76.95% | Share of $4.280B starting receivables collected within the horizon, assuming full collection otherwise |
| Minimum relative activity | 66.73% | Half of $9.886B sales exposed to usage, 60% contribution on exposed sales |
| Maximum incremental annual spread | 17.98 percentage points | Only renewed principal reprices, for six months on average |
| Maximum collateral decline | 34.38% | Half the debt due is secured at 60% starting loan-to-value, 75% renewal limit |

No actual borrower covenant, GPU occupancy or loan terms are inferred. If all sales respond to usage, minimum activity rises to 83.37% of reference. If all debt due is secured under those terms, collateral tolerance falls to 27.19%. With no exposure the corresponding shock has no effect. Take-or-pay terms, acceleration rights, lender discretion and hedging could materially change these results.

### Joint stress, applied cumulatively

| Change | Closing cash |
|---|---:|
| Reduced spending example | +$987M |
| Add 400 bp on renewed principal | +$767M |
| Add 25% collateral decline | +$431M |
| Delay 10% of opening receivables beyond year-end | +$3M |
| Reduce relative activity by 10% | −$294M |

In this ordering, collections nearly exhaust cash and activity pushes it below zero. The order is illustrative. The combined shortfall could be closed by $294M net new funding or a reduction to 23.94% of trailing capex, if spending can be deferred without affecting receipts. No shock probabilities or timing of default are implied.

## Method and reproducibility

Cash equals opening unrestricted cash plus trailing operating cash flow adjusted for contract liability growth, plus net fresh funding, less capital spending, current finance lease principal, unrenewed debt, incremental interest, delayed collections, lost contribution and the chosen cash reserve. Historical cash interest and operating lease payments stay embedded in operating cash flow. The model does not credit interest savings on repaid debt. It omits other investing flows, distributions and fees unless explicitly netted against new funding.

The secured renewal fraction is the lesser of one and the new LTV limit times remaining collateral value divided by initial LTV. The overall renewal fraction is the lower of lender willingness and collateral capacity, avoiding two deductions for the same lost refinancing. Boundaries use bisection over [0,1], including a check for infeasibility. A result at an endpoint can reflect censoring.

Source is the project's data/crwv_companyfacts.json, matched by SHA-256 to data_manifests/20261218.json. First-reported FY2025 less nine months 2025 plus nine months 2026. Accessions 0001769628-26-000104, 0001769628-25-000062 and 0001769628-26-000465. The script checks results/census_minsky.csv and results/circular_crwv.csv to $1,000. These share a source. No external verification of contracts or subsequent events was performed.

From the repository root run `python3 -B astra/check_coreweave.py` and `python3 -B astra/coreweave.py`. Source revision 9c7fb85. The model reads only the pinned snapshot and the two comparison tables. Its assumptions can be varied through Case. Tests cover the cash bridge, closed-form boundaries, credit limits and joint effects.

**Next evidence request.** Obtain the September 10-Q notes and later financing disclosures. Match payable dates for non-cancellable construction to drawable facilities, milestones, repayment dates and advances for each borrower. Separate restricted project cash from parent liquidity. Until those dates and restrictions are known, a quarterly breach date or a firm-specific minimum utilisation would imply unsupported precision.
