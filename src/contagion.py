"""
contagion.py -- how a shortfall at OpenAI would spread through the loop.

Scenario arithmetic, not a forecast. OpenAI is private; its commitments and the suppliers' OpenAI
shares are REPORTED figures (reported/openai_exposures.csv), the suppliers' profits, debt and
capital are FILED (SEC company facts). Every assumption is a named parameter with a range.

1. Exposure map: OpenAI-related backlog (or commitments) for each supplier, against its backlog,
   its last-4-quarter revenue and operating income, and its equity value.
   Microsoft's OpenAI backlog is bounded from its CFO's statement that commercial backlog grew 25%
   excluding OpenAI: OpenAI_FY26 >= RPO_FY26 - 1.25 x RPO_FY25 (equality if OpenAI had none in FY25).
2. The shock: OpenAI pays a fraction phi less than its commitments imply for the next two years
   (2027-28), to its four clouds (Oracle, Microsoft, AWS, CoreWeave). Near-term payments come from the
   commitments' annual rates (Oracle $60B/yr from 2027; Microsoft its filed run-rate of OpenAI revenue;
   AWS and CoreWeave commitment / years).
   phi is anchored to OpenAI's own plan: raising only half of what the plan needs for two years.
3. First round: each cloud loses phi x payments of revenue. On capacity already built, FLOW_THROUGH of
   it reaches operating income (depreciation, leases and interest do not shrink with revenue); on the
   UNBUILT share, the costs are avoided and only MARGIN_UNBUILT (the margin it would have earned) is lost.
   For Oracle and CoreWeave, the Merton asset value falls by the two years of lost operating profit
   and the distance to default is recomputed at the same asset volatility and default point.
4. Second round: the clouds cancel the capex for capacity not yet built: K_PER_REV dollars of capital
   per dollar of annual revenue x UNBUILT share x lost annual revenue. Nvidia's revenue falls by the
   observed 0.53 x that capex (accelerator.py's ratio of Nvidia revenue to the five's capex).

Limits: the OpenAI shares of Oracle's and CoreWeave's backlogs are estimates; contracts may allow
OpenAI to defer rather than cancel, and capacity can be re-let to others (a FLOW_THROUGH below 1 and
an UNBUILT share below 1 stand for that); the second round ignores who else buys the cancelled
capacity; one counterparty's distress could change others' behaviour (not modelled). Not advice.
"""
from __future__ import annotations
import os
import numpy as np, pandas as pd
import circular_funding as cf
import market as mk
import returns as rt

DATA = os.environ.get("DATA_DIR", "data")
REPORTED = os.environ.get("REPORTED_DIR", "reported")
FLOW_THROUGH = {"low": 0.5, "central": 0.7, "high": 0.9}     # share of lost revenue reaching operating income
UNBUILT = {"low": 0.25, "central": 0.5, "high": 0.75}        # share of OpenAI capacity not yet built
MARGIN_UNBUILT = 0.30         # operating margin forgone on capacity never built (its costs are avoided); assumption
NVDA_RATIO = 0.53                                             # accelerator.py, mean since 2024Q1
YEARS = 2
REMAINING_YEARS = {"Oracle": 5, "CoreWeave": 3}   # contract years left from 2027 (Oracle 2027-31; CoreWeave to ~2029)


def exposures(path=None) -> dict:
    d = pd.read_csv(path or os.path.join(REPORTED, "openai_exposures.csv")).set_index("item")
    return {k: float(v) for k, v in d.value.items()}


def msft_openai_backlog_floor(rpo25: float, rpo26: float, growth_ex: float) -> float:
    """Lower bound on OpenAI's share of the FY26 backlog implied by 'grew X% excluding OpenAI'."""
    return rpo26 - (1 + growth_ex) * rpo25


def near_term_payments(x: dict) -> dict:
    """Annual payments OpenAI's commitments imply for 2027-28, $B a year, by cloud."""
    return {"Oracle": x["commit_oracle"] / x["commit_oracle_years"],
            "Microsoft": 4 * x["msft_openai_revenue_q"],
            "Amazon": x["commit_aws"] / x["commit_aws_years"],
            "CoreWeave": x["commit_coreweave"] / x["commit_coreweave_years"]}


def anchor_phi(plan_fcf_cum: float, payments_per_year: float, raised_share: float = 0.5) -> float:
    """The phi at which lost payments equal the funding OpenAI misses if it raises only `raised_share`
    of what its plan's cash burn needs for two years (plan: cumulative 2026-30 free cash flow)."""
    need_per_year = -plan_fcf_cum / 5
    return (1 - raised_share) * need_per_year * YEARS / (payments_per_year * YEARS)


def dd_after_loss(m: dict, loss: float, r: float) -> float:
    """Merton distance to default after the asset value falls by `loss` (same vol and default point)."""
    V = m["V"] - loss
    if V <= 0:
        return -np.inf
    return (np.log(V / m["F"]) + (r - m["sigma_V"] ** 2 / 2)) / m["sigma_V"]


def k_per_revenue() -> float:
    """Capital per dollar of annual revenue for a pure AI cloud: CoreWeave's net capital over its latest
    quarter's revenue x 4 (filed)."""
    f = cf.load_facts(os.path.join(DATA, "crwv_companyfacts.json"))
    k = rt.capital(f, "crwv")
    rev = cf.quarterly(f, "RevenueFromContractWithCustomerExcludingAssessedTax")
    return float(k.iloc[-1] / (4 * rev.loc[k.index[-1]]))


def scenario(phi: float, pay: dict, oi4: dict, k_rev: float, ft: float, unbuilt: float) -> pd.DataFrame:
    rows = []
    for co, p in pay.items():
        lost_rev = phi * p * YEARS
        # built capacity: its depreciation, leases and interest stay, so FLOW_THROUGH of the revenue is lost;
        # unbuilt capacity: its costs are avoided, so only the margin it would have earned is lost
        lost_op = lost_rev * ((1 - unbuilt) * ft + unbuilt * MARGIN_UNBUILT)
        rows.append(dict(company=co, payments_per_year=p, lost_revenue_2y=lost_rev,
                         lost_op_income_2y=lost_op, op_income_4q=oi4[co],
                         hit_pct_op_income_per_year=(lost_op / YEARS) / oi4[co] if oi4[co] > 0 else np.nan,
                         capex_cancelled=k_rev * unbuilt * phi * p))
    d = pd.DataFrame(rows).set_index("company")
    d.attrs["nvda_revenue_lost"] = NVDA_RATIO * d.capex_cancelled.sum()
    return d


if __name__ == "__main__":
    x = exposures()
    pay = near_term_payments(x)
    floor = msft_openai_backlog_floor(x["msft_commercial_rpo_fy25"], x["msft_commercial_rpo_fy26"],
                                      x["msft_rpo_growth_ex_openai"])
    oi4, eq_rev = {}, {}
    for co, tk in (("orcl", "Oracle"), ("msft", "Microsoft"), ("amzn", "Amazon"), ("crwv", "CoreWeave")):
        f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
        oi4[tk] = cf.quarterly(f, "OperatingIncomeLoss").tail(4).sum() / 1e9
        rev = cf.quarterly(f, "RevenueFromContractWithCustomerExcludingAssessedTax").combine_first(cf.quarterly(f, "Revenues"))
        eq_rev[tk] = rev.tail(4).sum() / 1e9
    B = lambda v: f"${v:,.0f}B"
    print("1. EXPOSURE MAP (OpenAI-related backlog or commitments; reported unless marked filed)")
    rows = [("Oracle", x["oracle_rpo"] * x["oracle_openai_share"], f"~{x['oracle_openai_share']:.0%} of ${x['oracle_rpo']:.0f}B backlog (S&P est.)"),
            ("Microsoft", floor, f">= {floor / x['msft_commercial_rpo_fy26']:.0%} of ${x['msft_commercial_rpo_fy26']:.0f}B (from CFO's ex-OpenAI growth)"),
            ("CoreWeave", x["crwv_openai_contracts"], "2025 contracts; >= 17% of $132B backlog"),
            ("Amazon", x["commit_aws"], "AWS deal 2025-31")]
    os.makedirs("results", exist_ok=True)
    pd.DataFrame([dict(company=co, openai_bn=v, revenue_4q_bn=eq_rev[co], op_income_4q_bn=oi4[co],
                       times_revenue=v / eq_rev[co], note=note) for co, v, note in rows]).to_csv(
        "results/contagion_exposure.csv", index=False)
    for co, v, note in rows:
        print(f"  {co:10s} {B(v):>7s}  = {v / eq_rev[co]:.2f}x its last-4-quarter revenue ({B(eq_rev[co])}); "
              f"{v / oi4[co]:.1f}x its operating income ({B(oi4[co])})" if oi4[co] > 0 else
              f"  {co:10s} {B(v):>7s}  = {v / eq_rev[co]:.2f}x its last-4-quarter revenue ({B(eq_rev[co])}); operating income {oi4[co]:+.1f}B", "|", note)
    print(f"  chip makers (commitments): Broadcom {B(x['commit_broadcom'])}, Nvidia {B(x['commit_nvidia'])} (+ $105B guarantee, "
          f"filed, not yet in force), AMD {B(x['commit_amd'])}")
    print(f"  Microsoft's filed OpenAI revenue: {B(x['msft_openai_revenue_q'])} in the Sep-2026 quarter")

    phi_anchor = anchor_phi(-278.0, sum(pay.values()))
    print(f"\n2. NEAR-TERM PAYMENTS OpenAI's commitments imply, a year: " + ", ".join(f"{k} {B(v)}" for k, v in pay.items())
          + f"; total {B(sum(pay.values()))}")
    print(f"   anchor: OpenAI's plan burns $278B over 2026-30 (~$56B a year); raising only half of that for two years "
          f"= {B(278 / 5 * 2 / 2)} short = phi {phi_anchor:.0%} of two years' cloud payments")
    print(f"   (its current round: ${x['openai_round_raised']:.0f}B of a ${x['openai_round_target']:.0f}B target as of 12 Nov 2026)")

    plan_compute_per_year = 856 / 5      # reported/openai.csv: $856B of compute and infrastructure, 2026-30
    print(f"   coverage: the four clouds get {B(sum(pay.values()))} of the ~{B(plan_compute_per_year)} a year OpenAI plans for "
          f"compute ({sum(pay.values()) / plan_compute_per_year:.0%}); the rest (its own sites: chips from Nvidia, AMD, Broadcom) "
          f"is not in the first round, so the chip makers' losses below are understated")
    k_rev = k_per_revenue()
    print(f"\n   capital per $ of annual revenue for a pure AI cloud (CoreWeave, filed): {k_rev:.1f}")
    ff = pd.read_csv(os.path.join(DATA, "fedfunds.csv"))
    r = float(pd.to_numeric(ff.iloc[:, 1], errors="coerce").dropna().iloc[-1]) / 100
    base = {}
    for co, tk in (("crwv", "CRWV"), ("orcl", "ORCL")):
        b = mk.borrower_dd(co, tk, r)
        m = mk.merton(b["equity"], b["sigma_E"], b["default_point"], r)
        base[{"crwv": "CoreWeave", "orcl": "Oracle"}[co]] = dict(V=m["V"] / 1e9, sigma_V=m["sigma_V"], F=b["default_point"] / 1e9, dd=m["dd"])
    rows = []
    for phi in (0.10, round(phi_anchor, 2), 0.50):
        for fl, ft in FLOW_THROUGH.items():
            for ul, u in UNBUILT.items():
                d = scenario(phi, pay, oi4, k_rev, ft, u)
                for co, rr in d.iterrows():
                    dd = dd_after_loss(base[co], rr.lost_op_income_2y, r) if co in base else np.nan
                    perm = (dd_after_loss(base[co], rr.lost_op_income_2y / YEARS * REMAINING_YEARS[co], r)
                            if co in REMAINING_YEARS else np.nan)
                    rows.append(dict(phi=phi, flow_through=ft, unbuilt=u, central=(fl == "central" and ul == "central"),
                                     company=co, **rr.to_dict(), dd_after=dd, dd_after_permanent=perm,
                                     dd_before=base[co]["dd"] if co in base else np.nan,
                                     nvda_revenue_lost=d.attrs["nvda_revenue_lost"]))
    S = pd.DataFrame(rows)
    os.makedirs("results", exist_ok=True)
    S.to_csv("results/contagion_scenarios.csv", index=False)
    print("\n3-4. SCENARIOS: central = 70% flow-through on built capacity, half not yet built, 30% margin forgone on "
          "unbuilt capacity; ranges over flow-through 50-90% x unbuilt 25-75% (9 combinations)")
    for phi in sorted(S.phi.unique()):
        A = S[S.phi == phi]
        c = A[A.central].set_index("company")
        g = A.groupby("company")
        print(f"\n  OpenAI pays {phi:.0%} less for two years (lost to clouds: {B(c.lost_revenue_2y.sum())})")
        for co, rr in c.iterrows():
            h = g.get_group(co)
            pct = ("n/a (no operating profit)" if rr.hit_pct_op_income_per_year != rr.hit_pct_op_income_per_year else
                   f"{rr.hit_pct_op_income_per_year:.0%} of its current operating income "
                   f"({h.hit_pct_op_income_per_year.min():.0%}-{h.hit_pct_op_income_per_year.max():.0%})")
            dd = (f"; distance to default {rr.dd_before:.2f} -> {rr.dd_after:.2f} over two years "
                  f"({h.dd_after.max():.2f} to {h.dd_after.min():.2f}), {rr.dd_after_permanent:.2f} if permanent "
                  f"({h.dd_after_permanent.max():.2f} to {h.dd_after_permanent.min():.2f})") if rr.dd_after == rr.dd_after else ""
            print(f"    {co:10s} loses {B(rr.lost_revenue_2y)} of revenue; profit hit a year = {pct}{dd}")
        print(f"    second round: capex cancelled {B(c.capex_cancelled.sum())} -> Nvidia revenue {B(c.nvda_revenue_lost.iloc[0])} "
              f"({B(A.nvda_revenue_lost.min())}-{B(A.nvda_revenue_lost.max())}), vs its ~$424B fiscal 2027")
