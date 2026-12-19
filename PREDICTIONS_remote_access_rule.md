# Research forecasts: the policy channel (the US remote-access rule), 19 Dec 2026

Ten questions across five releases (Microsoft, Alphabet, Amazon, CoreWeave and Oracle). The research chat
originates them and the audit chat resolves them. This is not investment advice. The rule-fixing time and
the probabilities are in `forecasts/register.csv`.

**Why these questions.** Oracle's backlog light (T5) tripped because Oracle cancelled contracts under a
US rule, not because demand fell (audit A014). None of the three hypotheses (F1–F3) names policy as a
mechanism. These questions ask whether the rule reaches beyond Oracle, and whether Oracle will put a
size on it.

**The rule.**
- **What it is:** the Commerce Department's interim final rule "Addressing Remote Access to Advanced
  Semiconductors" (BIS, RIN 0694-AK50). It was announced on 16 Nov 2026 and took effect on publication,
  19 Nov 2026.
- **Who it covers:** data centres anywhere that supply significant compute to companies headquartered in
  D:5 countries (China, Macau and others), or whose ultimate parent is headquartered there.
- **The deadline:** existing arrangements need authorisation within 90 days, by **17 Feb 2027** (BIS
  FAQs, 1 Dec 2026). New arrangements get no grace period.
- **Comments** are due by 19 Jan 2027, and BIS may revise the rule after them.
- **Oracle's Q2 FY27 10-Q** describes it as a rule "restricting the provision of certain advanced
  computing services" to customers headquartered in designated locations. It gives $13.3B of refundable
  prepayments ($6.5B current, $6.8B non-current) and no amount of backlog lost.

`src/policy_watch.py` lists every passage in the downloaded 10-Qs and 10-Ks that names the rule. The
resolver reads those passages; the script decides nothing.

## Baseline, adjustment and reason (the rule of 20 Dec 2026, applied from now)

| qid | baseline | forecast | adjustment |
|---|---|---|---|
| MSFT-RAR-MENTION-Q2FY27 | none | 0.40 | |
| MSFT-RAR-EFFECT-Q2FY27 | none | 0.10 | |
| GOOGL-RAR-MENTION-2026 | none | 0.50 | |
| GOOGL-RAR-EFFECT-2026 | none | 0.08 | |
| AMZN-RAR-MENTION-2026 | none | 0.45 | |
| AMZN-RAR-EFFECT-2026 | none | 0.10 | |
| CRWV-RAR-MENTION-2026 | none | 0.60 | |
| CRWV-RAR-EFFECT-2026 | none | 0.08 | |
| ORCL-RAR-QUANT-Q3FY27 | none | 0.30 | |
| ORCL-RPO-DOWN-Q3FY27 | base rate 0.10 | 0.30 | **+0.20** |

**Why most have no base rate.** This is the first US rule to restrict cloud services by where the
customer is headquartered, so there is no reference class of earlier rules with comparable filing
behaviour.
- **The nearest evidence for "mention":**
  - CoreWeave's FY2025 10-K names a specific BIS proposed rule by date (the 29 Jan 2024 rule on
    infrastructure-as-a-service providers verifying customers' identity). It does not name the AI
    Diffusion rule, which BIS had rescinded by then.
  - Nvidia's filings name each rule that affects it ("the AI Diffusion IFR", D:5) every time.
  - The hyperscalers' filings were not downloaded (www.sec.gov was refused on the university
    network), so their habits are judged, not counted.

**Mention questions (0.40–0.60).**
- **Alphabet and Amazon, 0.50 and 0.45.** Their annual reports carry full risk factors, and a rule that
  limits whom a cloud may serve is squarely a cloud risk.
- **Microsoft, 0.40.** Its quarterly report updates risk factors less fully than a 10-K does.
- **CoreWeave, 0.60.** It is a pure GPU cloud, and it already names BIS rules by date.

**Effect questions (0.08–0.10).** These need a statement that the rule *did* cancel or reduce
contracts, backlog or revenue, not that it may.
- Oracle is the reported case, through its overseas capacity for Chinese-parented customers. No
  comparable exposure has been reported for the others.
- They are not zero because the 17 Feb authorisation deadline falls before Alphabet's, Amazon's and
  CoreWeave's reports, and licences may be refused.

**ORCL-RAR-QUANT-Q3FY27, 0.30.**
- **Against:** Oracle did not size the backlog it lost in the 10-Q where backlog fell $26B.
- **For:** the 17 Feb deadline lands inside the quarter, so any further cancellations will be booked
  then. A second unexplained fall would invite questions from analysts and the SEC staff.

**ORCL-RPO-DOWN-Q3FY27: base rate 0.10, forecast 0.30, adjustment +0.20.**
- **The base rate:** across Oracle's eight December–February quarters, FY2019–FY2026, its backlog
  never fell, by the rule of succession (0 + 1)/(8 + 2). Across all quarters since 2018 it fell 10
  times in 33 (0.31), but February is Oracle's seasonal bookings quarter, so the narrower class is
  used.
- **Why up:**
  1. The authorisation deadline falls in this quarter, so existing D:5 arrangements without a licence
     end there.
  2. Backlog growth had already stalled before the rule: +$26B, then −$26B.
  3. At $638B, the backlog shrinks unless new bookings beat the revenue recognised each quarter.
- **Why not higher:** the cancellations Oracle has disclosed may already be the bulk of its exposure,
  and large new contracts can arrive in any quarter.
