# Market v1: fragility read from prices (2–3 December 2026)

> **Update, 24 December 2026.** CoreWeave's debt due within a year is $10.6B in September and $7.5B in June, not the $11.0B and $6.2B below, which came from a tag that covers calendar 2027 (Astra AS013, audit A046). Distance to default at 21 December is 0.912, and its June peak is 1.63, not 1.67. It still fell below 1.0 on 16 November.

**What this adds.** Filings arrive quarterly and late; prices move daily. This adds three standard
measures of fragility read from market prices. Data: Yahoo Finance prices to 1 Dec 2026 (via
`fetch_data.py`), SEC filings including CoreWeave's September-quarter 10-Q (filed 12 Nov). Code:
`src/market.py`, figure `src/make_figure_market.py`, tests `tests/test_market.py` (6).

![market v1](market_v1.png)

## 1. How tightly AI stocks move together (absorption ratio)

The basket is 12 AI names: Nvidia, AMD, Broadcom, TSMC, Micron, ASML, Applied Materials,
Microsoft, Alphabet, Amazon, Meta and Oracle. The measure is the share of their daily price
moves explained by the two strongest common factors, over a 500-day window weighted toward
recent days (Kritzman, Li, Page & Rigobon 2011).

- **Level: 0.69**, the 43rd percentile since 2016 (range 0.63–0.79). Unremarkable on its own.
- **Sudden shift: +2.78** standard deviations (the last 15 days against the last year). That is in
  the top 1% of days since 2017; only March 2020 was higher (3.75). The shift rose steadily from
  about 0 on 28 Oct to +1.0 on 9 Nov, and to +2.78 by 1 Dec. **Warning light M1 tripped.**

**Back-test of M1 on this basket.** The shift was at or above +1.0 on 22% of days since 2017. It
first crossed the line seven times:

| first crossed | chip stocks (SMH), month before | 1 month after | 3 months after | 6 months after |
|---|---|---|---|---|
| Feb 2018 | −1% | +10% | +5% | +2% |
| Apr 2018 | −7% | +2% | +1% | −8% |
| Jan 2019 | −10% | +19% | +35% | +34% |
| Mar 2020 | −27% | +16% | +33% | +53% |
| Jun 2022 | −9% | +9% | −4% | +1% |
| Apr 2025 | −15% | +26% | +49% | +80% |
| **Nov 2026** | **−20%** | — | — | — |

The average from any day: +2.6% one month later, +8.3% at three months, +17.9% at six.

**In this basket, the light has marked sell-offs that have already happened, not tops to come.**
Every trip followed a fall, and chip stocks did better than average afterwards (n = 6, a small
sample). The published claim is that shifts precede further drawdowns in broad markets; here, on
this history, they did not. M1 stays on the watch list as written (thresholds are never edited
after the fact), with this result recorded next to it. Its trip says the November sell-off hit
the AI complex as one block. It does not say a top is near.

## 2. CoreWeave's distance to default

Merton's model treats the shares as an option on the company's assets. From the share price,
equity volatility and debt, it gives how many standard deviations the asset value sits above the
default point (debt due within a year plus half of the rest).

| | 6 Nov 2026 (June balance sheet) | 1 Dec 2026 (September balance sheet) |
|---|---|---|
| share price | $46.40 | $51.03 |
| equity value | $25.6B | $28.5B |
| equity volatility, last year | 97% | 102% |
| debt / due within 12 months | $35.6B / $6.2B | **$47.5B / $11.0B** |
| default point | $20.9B | $29.2B |
| **distance to default** | 1.10 | **0.91** (model probability 18% over one year) |

**Warning light M2 tripped (below 1.0).** Counting leases as debt (audit, 4 Dec: $19.3B of lease liabilities), the distance is **0.82**. M2's registered rule leaves leases out and is unchanged. The trip comes from the balance sheet, not the share
price: the price rose, but debt grew $12B in one quarter and debt due within a year nearly
doubled. With June's debt at today's price, the distance would be 1.03.

Month-end history, using debt as filed at the time: 1.45 (Oct 2025), 1.10 (Nov 2025), 1.01
(Feb 2026), 1.67 (Jun), 1.19 (Oct), **0.90 (Nov 2026)**. So it has been near 1 before. This is a
new low rather than a new regime.

**CoreWeave's September quarter:**
- Revenue $3.7B, up 42% on the quarter.
- A small operating profit, $0.21B, the first since the September 2025 quarter.
- Backlog $132B, up 28%.
- Capex $9.4B against $2.0B of operating cash flow, so 79% is funded from outside.
- Interest 21% of revenue.

Fast growth paid for with fast-rising debt: the model reads the second, the backlog argues for
the first.

**Cross-check:** CoreWeave's 5-year CDS (1,268bp on 5 Nov) implies about 21% a year default
intensity at 40% recovery. Its shares and its credit price it as a distressed borrower.

## 3. Oracle's distance to default

| 1 Dec 2026 | |
|---|---|
| share price / equity value | $109.23 / $330B (3,024M shares) |
| equity volatility | 61% |
| debt / due within 12 months | $124.9B / $7.2B |
| **distance to default** | **3.30** (simpler variant 2.19) |
| with leases counted as debt ($43.8B; audit, 4 Dec) | **2.99** |

That is investment-grade territory. Oracle's risk is the return on its new capital (Returns v1),
not near-term default. Its share count rose 5% in one quarter (2,880M at May to 3,024M at
August 2026), which suggests it is issuing shares to help fund the build-out.

## 4. Breadth: equal-weight vs cap-weight S&P 500

- **The ratio is 24.5% below its 2015 peak**, after narrowing by 10%, 10% and 6% in 2023–25.
- **It turned up in 2026** (+6% for the year, +7.2% over six months).

A broadening market is healthier, but in 2000 the equal-weight index also began to beat the
cap-weight one after the March peak, as the leaders fell. It is ambiguous, so it gets no warning
light.

## Limits

- **Merton's probabilities are not calibrated default rates.** The distance and its trend are
  the informative part.
- **CoreWeave's share count** is its latest quarterly weighted average.
- **Balance sheets are point-in-time** under an assumed 45-day filing lag.
- **The absorption-ratio back-test** has six past episodes in one basket over nine years.
- Nothing here is investment advice.
