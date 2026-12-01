# Market v1: fragility read from prices (2 December 2026) — first part

**What this adds.** Filings arrive quarterly and late. Prices move daily. This adds three standard
measures of fragility read from market prices. Two run on data already downloaded; the third
needs the AI-basket prices that `fetch_data.py` now downloads. Code: `src/market.py`, tests
`tests/test_market.py` (6).

## 1. Breadth: equal-weight vs cap-weight S&P 500

The ratio of the equal-weight index (RSP) to the cap-weight index (SPY):
- It is **24.5% below its April 2015 peak**, after narrowing by about 10%, 10% and 6% in 2023,
  2024 and 2025: a handful of giants carried the index.
- **In 2026 it has turned up** (+6% for the year, +6.6% over six months).

That cuts both ways. A broadening market is healthier. But in 2000 the equal-weight index also
began to beat the cap-weight one **after** the March peak, as the leaders fell. Breadth alone
cannot tell which this is, so it gets no warning light. (RSP starts in 2003, so 2000 cannot be
measured with this pair; the Nasdaq history now in the download allows a longer comparison.)

## 2. CoreWeave's distance to default

Merton's model treats a company's shares as an option on its assets. From the share price,
equity volatility and debt, it estimates how many standard deviations the asset value is above
the default point. The default point is debt due within a year plus half of the rest.

| 6 Nov 2026 | |
|---|---|
| equity value (551M shares × price) | $25.6B |
| equity volatility, last year | 97% |
| debt / due within 12 months | $35.6B / $6.2B |
| default point | $20.9B |
| **distance to default (Merton)** | **1.10** (model probability 13.6% over one year) |
| simpler variant (Bharath–Shumway) | −0.03 (the past year's share-price fall drags it down) |
| CDS cross-check | 1,268bp ≈ 21% a year implied default intensity |

Investment-grade companies typically sit at a distance of 3 or more. At about 1, CoreWeave is
priced as a distressed borrower in both its shares and its credit.

The distance was 1.67 in June 2026 and has fallen since (1.41 in July, 1.19 in October). That
trend uses debt and share counts as they were filed at the time.

The model's probabilities are not calibrated default rates. The distance and its trend are the
informative part.

**Side note:** Oracle's share count rose 5% in one quarter (2,880M at May 2026 to 3,024M at August
2026), so it looks to be issuing new shares to help pay for the build-out. Its distance to
default will be computed once its prices are downloaded.

## 3. Absorption ratio (pending data)

The absorption ratio (Kritzman, Li, Page & Rigobon 2011) is the share of a basket's day-to-day
movement explained by its top components. Here the basket is 12 AI names and k = 2. A rise means
the names move as one, so shocks spread. Its sudden increases have preceded market drawdowns in
the published tests. **The warning light M1 was registered before these prices were downloaded.**

## Limits

- CoreWeave's share count is its latest quarterly weighted average.
- Merton's model assumes a single debt maturity and lognormal assets.
- One year of equity volatility is a noisy input.
- Nothing here is investment advice.

## Next

Run `fetch_data.py`, then `python src/market.py` and `python src/watchlist.py`. That gives the
absorption ratio, the M1 reading, Oracle's distance to default, and the long FRED histories for
testing the lights on past booms.
