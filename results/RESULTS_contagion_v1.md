# Contagion v1: how a shortfall at OpenAI would spread (4 December 2026)

> **Update, 7 December 2026 (audit finding A006).** The original text below is unchanged; the
> disclosure below applies to this note too.
> - **Where the headline sits.** The anchor scenario puts the whole shortfall on cloud payments and
>   treats half of every cloud's OpenAI capacity as unbuilt. Both choices push Oracle's hit to the
>   top of its range.
> - **The alternatives.** The shortfall can instead be spread over all of OpenAI's planned compute
>   or costs (φ of 12–16% rather than 25%). Each cloud's unbuilt share can be set separately:
>   Microsoft's ~$40B a year is mostly built, while Oracle's ~$60B a year starts in 2027.
> - **The range.** Across these choices, Oracle's hit is **13–33%** of a year's operating income
>   and Nvidia's second-round loss **$13–29B**. The 33% and $28B in the anchor column are the top of
>   that range.
> - **What holds in every variant:** Oracle is the weak joint. Its hit, as a share of operating
>   income, is 6–11 times Microsoft's.
>
> Audit script: `audit/a006_contagion_sensitivity.py`.

**Disclosure.** This analysis was built by Claude, an AI model made by Anthropic, which competes
with OpenAI. The inputs about OpenAI are reported figures with their sources. The model is
arithmetic that anyone can re-run with different numbers.

**Question.** Each earlier result looked at one company. The risk is the chain. If OpenAI cannot
raise what its plan needs, who loses what, and does the loss stay contained?

**Data.**
- Reported OpenAI exposures and commitments: `reported/openai_exposures.csv`, each with its
  source and grade.
- Filed profits, revenue, debt and capital: SEC company facts, including CoreWeave's September
  10-Q.
- Prices to 1 Dec 2026.

Code: `src/contagion.py`, figure `src/make_figure_contagion.py`, tests `tests/test_contagion.py`
(4). This is scenario arithmetic, not a forecast.

![contagion v1](contagion_v1.png)

## 1. The exposure map

| | OpenAI-related backlog or commitments | ÷ last-4-quarter revenue | ÷ operating income | basis |
|---|---|---|---|---|
| **Oracle** | **$332B** | **4.6x** | **14x** | S&P estimate: "about half" of its $664B backlog |
| CoreWeave | $22B | 2.3x | (no operating profit) | its 2025 OpenAI contracts; at least 17% of its $132B backlog |
| Microsoft | at least $218B | 0.6x | 1.3x | implied by its CFO: backlog grew 25% "excluding OpenAI", so OpenAI is at least $678B − 1.25 × $368B |
| Amazon | $38B | 0.05x | 0.4x | AWS deal, 2025–31 |

**Microsoft's filed OpenAI revenue was $10.0B in the September quarter**, 11% of its total.

On the chip side:
- **Commitments:** Broadcom $350B, Nvidia $100B, AMD $90B (a November 2025 tally of public deals).
- **Nvidia also guarantees up to $105B** for an OpenAI affiliate's data-centre leases. This is
  filed, but not in force until the leases start.

**Oracle is the concentration.** Its estimated OpenAI backlog is nearly five years of its current
revenue. OpenAI's commitment to Oracle runs at about $60B a year from 2027, close to Oracle's
entire revenue today ($72B).

## 2. The shock, anchored to OpenAI's own plan

OpenAI's reported plan burns $278B of cash over 2026–30, about $56B a year. Its commitments imply
about $110B a year of payments to the four clouds in 2027–28: Oracle $60B, Microsoft $40B (its
filed run-rate), AWS $5B and CoreWeave $4B.

**If OpenAI raises only half of what its plan needs for two years, it is $56B short. That equals
paying the clouds 25% less than committed.** For context, its current round had raised $15B of a
$30B target by 12 November (CNBC, via tikr.com).

The four clouds receive about 64% of the ~$171B a year OpenAI plans to spend on compute. The rest
goes to its own sites, mostly chips from Nvidia, AMD and Broadcom. That part is not in the model,
so **the chip makers' losses below are understated.**

## 3. Who loses what

**Assumptions** (each varied, and ranges shown):
- **Built capacity:** 70% of the lost revenue hits operating profit (range 50–90%), because
  depreciation, leases and interest stay.
- **Unbuilt capacity:** half of OpenAI's capacity is not yet built (range 25–75%). There the costs
  are avoided and only a 30% margin is lost.
- **Second round:** the clouds cancel capex for the unbuilt part at 3.9 dollars of capital per
  dollar of annual revenue (CoreWeave's filed ratio). Nvidia's revenue falls at 0.53 times that
  capex (Sellers v1).

| OpenAI pays… | 10% less | **25% less (raises half its needs)** | 50% less |
|---|---|---|---|
| lost to the four clouds over two years | $22B | **$55B** | $110B |
| **Oracle**: yearly profit hit, % of current operating income | 13% (9–20%) | **33% (23–49%)** | 65% (46–98%) |
| Microsoft | 1% | 3% (2–5%) | 6% (4–9%) |
| Amazon | 0% | 1% | 1% (1–2%) |
| CoreWeave: distance to default (now 0.91) | 0.90 | **0.88** (0.83 if permanent, at worst) | 0.84 (0.74 if permanent, at worst) |
| Oracle: distance to default (now 3.30) | 3.27 | 3.22 (3.10 if permanent) | 3.14 (2.88 if permanent) |
| **Second round: Nvidia revenue lost** | $11B ($6–17B) | **$28B ($14–42B)** | $56B ($28–85B) |

## 4. What this means for the bubble question

**The shock does not stay contained, but it concentrates.**
- **Microsoft and Amazon absorb it.** Their exposure is real (at least $218B of Microsoft's
  backlog), but small against their profits.
- **Oracle takes the hit.** In the anchor scenario, its yearly loss equals about a third of its
  current operating profit. Oracle is also where the return on new capital is lowest (at most 6%,
  Returns v1) and where the share count is rising to fund the build. Its distance to default barely
  moves, because the model values Oracle's assets at about $394B, which includes its software
  business. That is the limit of a structural model: a market re-rating of Oracle would move faster
  than its asset value does in this arithmetic.
- **CoreWeave's direct OpenAI exposure is modest.** But it is already below a distance to default
  of 1. Its largest customer is 36% of its revenue (71% a year earlier), and the filings do not name
  it. If that customer is a hyperscaler serving OpenAI on rented capacity, a second path runs
  through CoreWeave that this model does not include.
- **Nvidia loses about $28B of revenue** in the anchor scenario, around 7% of a year, before the
  own-site chip purchases are counted. The larger channel to Nvidia is the accelerator (Sellers v1):
  its guidance already needs more capex than any forecast.

The loop's weakest joint is not Nvidia or the hyperscalers. It is **Oracle's dependence on one
customer whose own funding is half-raised**, with CoreWeave already at the edge on leverage.

## 5. Limits

- **The shares are estimates.** Oracle's OpenAI share is an S&P estimate, Microsoft's a lower
  bound, and CoreWeave's is its 2025 contract total.
- **Commitments are a November 2025 tally** of public deals, and their timing is approximate.
- **Contracts may allow deferral rather than cancellation**, and capacity can be re-let to other
  customers. Flow-through below 100% stands for that, roughly.
- **Not modelled:**
  - OpenAI's own-site chip purchases (36% of its compute plan)
  - knock-on effects between companies, such as a cloud cutting rented capacity, or lenders
    reacting
  - who else might buy cancelled capacity
- **Distances to default** use one year of equity volatility, and they move only through lost
  operating profit.
- Nothing here is investment advice.

## Reproduce

```bash
python src/fetch_data.py --sec-contact "Your Name you@example.com"
python src/contagion.py; python src/make_figure_contagion.py
pytest -q
```

## Sources (reported figures)

- Oracle backlog and OpenAI share (S&P), OpenAI's latest round and loss: [tikr.com, Nov 2026](https://www.tikr.com/blog/oracles-backlog-is-about-half-openai-which-could-only-scrape-together-11bn)
- Microsoft backlog and "25% excluding OpenAI": [Webull/Benzinga](https://www.webull.com/news/15317720163771392)
- Microsoft's OpenAI revenue ($10.0B, Sep quarter 10-Q): [TheNextWeb, 29 Oct 2026](https://thenextweb.com/news/microsoft-openai-revenue-10bn-quarter)
- OpenAI commitments by vendor: [Tomasz Tunguz, 3 Nov 2025](https://tomtunguz.com/openai-hardware-spending-2025-2035/)
- CoreWeave's OpenAI contracts: [tikr.com](https://www.tikr.com/blog/coreweave-has-22-4-billion-in-openai-contracts-could-openais-cash-burn-threaten-its-growth)
