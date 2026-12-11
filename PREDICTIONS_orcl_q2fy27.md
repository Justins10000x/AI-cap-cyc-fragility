# Pre-registered predictions: Oracle, quarter ended 30 November 2026 (Q2 FY2027)

**Written 11 December 2026, 15:03 UTC (12 Dec NZ), before Oracle's results (due after the US close on
14 December, 21:00 UTC at the earliest) and before its 10-Q.** The rows are in `forecasts/register.csv`
with their resolution rules; the commit, its push and the OpenTimestamps proof of the next stamp
digest are the timestamp. Nothing here is edited after the results. Scores are kept separately, and
the audit chat resolves them.

These nine questions join the three registered on 7 Dec (RPO lower than $664B, 30%; FY27 capex cut by
10% or more, 10%; an earnings squeeze, 5%). Oracle is the node where the thesis is most exposed: it
holds the largest OpenAI backlog, it funds its build-out with debt, and it is one notch from junk at S&P.

**Disclosure:** the research chat is Claude, made by Anthropic, an OpenAI competitor. OpenAI's
demand drives several of these questions. Not investment advice.

## Baseline

| | Sep-Nov 2025 (Q2 FY26) | Jun-Aug 2026 (Q1 FY27) |
|---|---|---|
| Total revenue | $16.058B (+14%) | $19.345B (+30%) |
| OCI (IaaS) revenue | $4.1B (+68%) | $7.4B (+121%) |
| Operating cash flow | $2.1B | $23.1B (mostly customer prepayments) |
| Capex (cash) | $12.0B | $28.5B |
| Free cash flow | -$10.0B | -$5.4B |
| RPO at quarter end | $523B | $664B |

**Guidance given 10 Sep 2026:** Q2 revenue +30% to +34%, cloud revenue +65% to +71% (USD), non-GAAP EPS
$1.85-1.93. FY27 revenue at least $90B, non-GAAP EPS $8.10, capex $90-95B with net cash capex of no more
than $70B. Consensus Q2 revenue is about $21.3B (+32.7%).

**Since then:**
- **28 Oct, Investor Day:** positive free cash flow in the second half of FY28, $30B+ in FY29; new
  capital raises through FY30 capped at $20B ($10B equity, $10B debt).
- **4 Nov:** $10B of stock at $116 and $10B of notes at 7.00-8.65% were sold.
- **4 Dec:** the WSJ reported that OpenAI ended November at about $50B of annualised revenue, roughly
  20% under its internal target. Oracle fell 9.4% and its CDS hit a new peak. It closed at $94.80 on
  7 Dec, about half its January level.

## Predictions

| qid | Statement | Probability |
|---|---|---|
| ORCL-REV-LOW-Q2FY27 | Revenue below the guidance range (under $20.875B, +30%) | 8% |
| ORCL-REV-MID-Q2FY27 | Revenue at or above the guidance midpoint ($21.197B, +32%) | 55% |
| ORCL-CLOUD-LOW-Q2FY27 | Total cloud revenue grows less than 65% in USD | 15% |
| ORCL-FCF-LT10-Q2FY27 | Quarterly free cash flow worse than -$10B | 45% |
| ORCL-CAPEX-RAISE-FY27 | FY27 capex guidance midpoint raised to $97.125B or more (+5%) | 25% |
| ORCL-FY27-REV-CUT | FY27 revenue outlook lowered below $90B, or withdrawn | 6% |
| ORCL-RPO-GE700-2026Q4 | RPO at 30 Nov of $700B or more | 20% |
| ORCL-POSTEARN-DROP10 | The stock closes 10% or more lower on the first session after the results | 22% |
| ORCL-CUST-CONC-Q2FY27 | The 10-Q puts a number on one customer's share of backlog, revenue or receivables | 12% |

## Reasoning, briefly

- **Revenue (8%, 55%).** Revenue depends on capacity delivered, which is contracted and billed
  whatever OpenAI's own sales do this quarter. Oracle beat the top of its Q1 range (29.6% against
  27-29%) but came in at the bottom in Q2 FY26 (14%). Missing its own range is rare.
- **Cloud (15%).** This is the conversion test: whether new capacity turns into revenue on schedule.
  Abilene was 75% delivered by September. The first Vera Rubin systems ship this quarter, and a delay
  there is the main way to miss.
- **Free cash flow (45%).** It depends on two unknowns. Prepayments are lumpy: Q1's $23.1B of operating
  cash flow will not repeat. And "net cash capex of no more than $70B" could mean that cash capex for
  the rest of the year is at most $41.5B (about $14B a quarter, which gives free cash flow of about
  -$8B). Or it could mean that gross capex runs at $21B a quarter (about -$14B). Near even.
- **Capex raise (25%) and cut (10%, 7 Dec).** Memory and storage prices are rising, and Oracle raised
  capex by $15B at this point last year. The $20B funding cap and the credit market push the other
  way, and vendor financing lets gross capex rise without cash.
- **Revenue outlook cut (6%).** It was reaffirmed on 28 Oct, and most of FY27 revenue is already
  contracted.
- **RPO of $700B or more (20%).** It needs a net $36B or more of new contracts. RPO has risen by $26-85B a
  quarter, but the OpenAI news makes new bookings from that source unlikely. This is the upper tail
  next to RPO-DOWN (30%).
- **A 10% drop (22%).** Two of the last 12 reports were followed by a fall of 10% or more (Dec 2023,
  Dec 2025), and 8 of 12 moved 10% or more either way. With the stock down 50% this year, both tails
  are fatter.
- **Customer concentration (12%).** Oracle has never named OpenAI or put a number on its share. The
  10-K says only that Oracle is "more concentrated" in certain OCI offerings.
