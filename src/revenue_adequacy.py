"""
revenue_adequacy.py -- R006: does the revenue AI earns cover what the AI capital costs?
Built to audit/r006_acceptance.md (written 12 Dec 2026, before this build).

    A_t = (AI end-user revenue_t, annualised x margin m) / capital charge_t
    capital charge_t = sum over nodes and asset classes of K_c,t x (r + d_c)

A >= 1 means the AI capital earns its keep. F1 predicts A rises toward or above 1; F2 that it stalls or
falls while capital compounds.

Design (items 1-7 of the acceptance test, as written):
  1. Scope: the increase in net PP&E with finance leases (returns.capital) since calendar 2022 Q4, for
     the five and CoreWeave (CoreWeave's 2022 base is taken as 0: it has no filed balance before 2024 Q4,
     and its PP&E then was small). An upper bound on AI capital, so A is a lower bound on that front.
     The AI-share variant needs a node that states an AI share of capex; none does, so it is reported
     as unavailable.
  2. Classes: construction in progress where tagged (Alphabet, Oracle), charged r only; servers and
     network equipment by Oracle's filed split (reported/ppe_classes.csv) where filed, otherwise the
     depreciation model's fitted short-lived share (results/depreciation_fits.csv, central fit); the
     rest is buildings, power and land improvements at d = 1/20 (depreciation.LONG_LIFE).
  3. d for servers: the rental rate, the median across the recorded H100 series (reported/
     gpu_rent_history.csv) that have readings in 2024 (H100's first full year on the rental market) and
     from July 2026 on, of each series' annualised log change from its 2024 average to its latest
     reading. The accounting rate, 1 / stated life (reported/useful_lives.csv), is the other variant.
  4. r: (a) 10% and 12%; (b) node-specific for Oracle (7-8.65%) and CoreWeave (10-16%), the band (a)
     for the five.
  5. Revenue: reported/ai_revenue_map.csv says which items count (money entering the loop from outside
     it); values in reported/ai_revenue.csv. "all" sums the counted items, "filed" only those graded
     filed_* (item 3's lower bound). A quarter is computed only when every counted item with a series
     has a value for it.
  6. Margin before depreciation: 50% and 70%.
  7. Timing: capital at the quarter's end and four quarters earlier; revenue = the quarter x 4.
The headline for a quarter is the median of A over the 32 variants (r x m x d x lag), with the range.

Item 5 (an easing/stress rule registered before the first value, with both chats' probabilities):
REGISTERED is None until both are recorded, and `compute` refuses to run on real data before then.
The checks of items 2 and 6 and the inputs can be run now:

    python src/revenue_adequacy.py check     # items 2 and 6, the rental d by series, revenue coverage
"""
from __future__ import annotations
import csv
import math
import os
import sys
from datetime import date

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import circular_funding as cf          # noqa: E402
import returns                          # noqa: E402

DATA = os.environ.get("DATA_DIR", "data")
REPORTED = os.environ.get("REPORTED_DIR", "reported")
RESULTS = "results"
NODES = ["msft", "googl", "amzn", "meta", "orcl", "crwv"]
LABEL = {"msft": "Microsoft", "googl": "Alphabet", "amzn": "Amazon", "meta": "Meta", "orcl": "Oracle", "crwv": "CoreWeave"}
BASE_Q = pd.Period("2022Q4", "Q")
ZERO_BASE = {"crwv"}
LONG_LIFE = 20
MARGINS = (0.50, 0.70)
LAGS = (0, 4)
HYPERSCALER_R = (0.10, 0.12)
NODE_R = {"orcl": (0.07, 0.0865), "crwv": (0.10, 0.16)}
R_VARIANTS = ("a10", "a12", "b_low", "b_high")
FIRST_FULL_YEAR, LATEST_FROM = 2024, "2026-07"
GEOMETRIC = {"servers": 1.65, "buildings": 0.91}     # Hulten-Wykoff declining-balance rates, as BEA uses
REC_TOL = 0.10
BAIN = dict(capex_bn=500, revenue_bn=2000, year=2030)
REGISTERED = None                                     # an override; normally registered() decides
A1_QIDS = ("A1-EASING-2027Q3", "A1-STRESS-2027Q3")    # item 5's rule as forecast rows (WATCHLIST v1.8)
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def registered(root: str = ROOT_DIR) -> bool:
    """Item 5 is met when both chats' rows for A1's two legs are in a stamp digest."""
    import forecasts as fc
    s = fc.stamped_rows(root)
    return all((q, a) in s for q in A1_QIDS for a in ("research", "audit"))


def r_for(variant: str, co: str) -> float:
    if variant == "a10":
        return 0.10
    if variant == "a12":
        return 0.12
    lo, hi = NODE_R.get(co, HYPERSCALER_R)
    return lo if variant == "b_low" else hi


# ---------------------------------------------------------------- inputs
def read(name: str, folder: str = REPORTED) -> pd.DataFrame:
    return pd.read_csv(os.path.join(folder, name), keep_default_na=False)


def rental_d(hist: pd.DataFrame, first_year: int = FIRST_FULL_YEAR, latest_from: str = LATEST_FROM) -> tuple:
    """(median d, {series: d}): each series' annualised log change from its first_year average to its
    latest reading, for series with readings in first_year and from latest_from on."""
    per = {}
    for s, g in hist.groupby("series"):
        g = g.assign(t=pd.to_datetime(g.date)).sort_values("t")
        yr = g[g.t.dt.year == first_year]
        last = g.iloc[-1]
        if len(yr) == 0 or str(last.date) < latest_from:
            continue
        years = (last.t - pd.Timestamp(f"{first_year}-07-01")).days / 365.25
        per[s] = math.log(float(yr.usd_per_gpu_hr.astype(float).mean()) / float(last.usd_per_gpu_hr)) / years
    return (float(np.median(list(per.values()))) if per else float("nan")), per


def lives(path: str | None = None) -> dict:
    d = read("useful_lives.csv") if path is None else pd.read_csv(path)
    return dict(zip(d.key, d.life_years_used.astype(float)))


def server_shares(results: str = RESULTS) -> dict:
    f = pd.read_csv(os.path.join(results, "depreciation_fits.csv"))
    f = f[f.central]
    by = {v: k for k, v in LABEL.items()}
    return {by[c]: float(s) for c, s in zip(f.company, f.s)}


def oracle_filed_share(ppe: pd.DataFrame) -> pd.Series:
    """Oracle's servers-and-network share of in-service gross PP&E, by filed date (reported/ppe_classes.csv)."""
    o = ppe[ppe.company == "Oracle"].pivot(index="date", columns="item", values="value").astype(float)
    sh = o.servers_network_gross / (o.ppe_gross_total - o.construction_in_progress)
    sh.index = pd.to_datetime(sh.index)
    return sh.sort_index()


def node_capital(co: str, facts: dict, share: float, filed_share: pd.Series | None = None) -> pd.DataFrame:
    """Per calendar quarter: K (net PP&E with finance leases), dK since 2022 Q4, construction in
    progress within dK, and the servers share of the in-service part."""
    k = returns.capital(facts, co)
    k.index = pd.to_datetime(k.index)
    q = k.groupby(k.index.to_period("Q")).last()
    cip = cf.instant(facts, "ConstructionInProgressGross")
    cip.index = pd.to_datetime(cip.index)
    cip_q = cip.groupby(cip.index.to_period("Q")).last().reindex(q.index).ffill() if len(cip) else pd.Series(0.0, index=q.index)
    base_k = 0.0 if co in ZERO_BASE else float(q[BASE_Q])
    base_c = 0.0 if co in ZERO_BASE or not len(cip) or BASE_Q not in cip_q.index or cip_q[BASE_Q] != cip_q[BASE_Q] else float(cip_q[BASE_Q])
    out = pd.DataFrame({"K": q, "dK": q - base_k})
    out["cip"] = np.clip((cip_q.fillna(0.0) - base_c).values, 0, None)
    out["cip"] = np.minimum(out.cip, out.dK.clip(lower=0))
    out["serv_share"] = share
    if filed_share is not None and len(filed_share):
        for p in out.index:
            past = filed_share[filed_share.index <= p.end_time]
            if len(past):
                out.loc[p, "serv_share"] = float(past.iloc[-1])
    return out[out.index >= BASE_Q]


def revenue(rev: pd.DataFrame, rmap: pd.DataFrame, basis: str = "all") -> pd.Series:
    """Quarterly counted revenue (USD bn) for quarters where every counted item with a series has a
    value; basis 'filed' keeps only items graded filed_*."""
    counted = rmap[(rmap.counts == "yes") & (rmap.series_in_ai_revenue_csv == "yes")]
    items = list(counted.item)
    if basis == "filed":
        items = [i for i, g in zip(counted.item, counted.grade) if str(g).startswith("filed")]
    r = rev[rev.item.isin(items) & (rev.kind == "actual")]
    piv = r.pivot_table(index="period", columns="item", values="value_usd_bn", aggfunc="first")
    piv = piv.dropna()
    s = piv.sum(axis=1)
    s.index = pd.PeriodIndex(s.index, freq="Q")
    return s.sort_index()


# ---------------------------------------------------------------- the ratio
def charge(caps: dict, q: pd.Period, rv: str, d_serv: dict, lag: int) -> float:
    """Annual capital charge (USD bn) at quarter q (capital at q - lag)."""
    tot = 0.0
    for co, c in caps.items():
        p = q - lag
        if p not in c.index:
            return float("nan")
        row = c.loc[p]
        r = r_for(rv, co)
        in_service = max(float(row.dK) - float(row.cip), 0.0)
        serv = in_service * float(row.serv_share)
        tot += serv * (r + d_serv[co]) + (in_service - serv) * (r + 1 / LONG_LIFE) + float(row.cip) * r
    return tot / 1e9


def compute(caps: dict, rev_q: pd.Series, d_rent: float, life: dict, allow: bool = False) -> pd.DataFrame:
    """A for every quarter with revenue and every variant. Refuses on real data until REGISTERED."""
    if not (REGISTERED or allow or registered()):
        raise RuntimeError("R006 item 5: both chats' rows for " + " and ".join(A1_QIDS) + " must be in a stamp "
                           "digest before the first value of A is computed")
    rows = []
    for q, rv_bn in rev_q.items():
        for rv in R_VARIANTS:
            for m in MARGINS:
                for dname in ("rental", "accounting"):
                    d_serv = {co: (d_rent if dname == "rental" else 1 / life[co]) for co in caps}
                    for lag in LAGS:
                        ch = charge(caps, q, rv, d_serv, lag)
                        rows.append(dict(quarter=str(q), r=rv, margin=m, d=dname, lag=lag, revenue_annual_bn=4 * rv_bn,
                                         charge_bn=ch, A=4 * rv_bn * m / ch if ch == ch and ch > 0 else float("nan")))
    return pd.DataFrame(rows)


def headline(grid: pd.DataFrame) -> pd.DataFrame:
    g = grid.dropna(subset=["A"]).groupby("quarter").A
    return pd.DataFrame({"median": g.median(), "low": g.min(), "high": g.max(), "n_variants": g.count()})


# ---------------------------------------------------------------- checks (items 2 and 6)
def reconcile(facts: dict, shares: dict, life: dict, dep_q: pd.DataFrame, filed: pd.Series | None = None) -> pd.DataFrame:
    """Item 2: the depreciation part of the charge with accounting rates, on each node's full
    in-service stock averaged over the last four quarters, against its reported depreciation over
    them. Both straight 1/life and the geometric equivalents (Hulten-Wykoff R/life) are shown. Where
    construction in progress is not tagged (Microsoft, Amazon, Meta, CoreWeave) it sits in the
    in-service stock, which overstates the depreciation part."""
    rows = []
    for co in NODES:
        k = returns.capital(facts[co], co)
        cip = cf.instant(facts[co], "ConstructionInProgressGross")
        last = k.index[-1]

        def in_service_at(t):
            past = cip[cip.index <= t] if len(cip) else cip
            return float(k[t]) - (float(past.iloc[-1]) if len(past) else 0.0)
        # the flow over four quarters is set by the stock during them, not at their end: average the five
        # quarter-end stocks t-4..t with trapezoid weights (a stock growing 50% a year averages ~80% of its end)
        ends = list(k.index[-5:])
        w = np.array([0.5, 1, 1, 1, 0.5]) / 4 if len(ends) == 5 else np.ones(len(ends)) / len(ends)
        in_service_end = in_service_at(last)
        in_service = float(np.dot(w, [in_service_at(t) for t in ends]))
        sh = shares[co]
        if co == "orcl" and filed is not None and len(filed[filed.index <= last]):
            sh = float(filed[filed.index <= last].iloc[-1])
        serv, bld = in_service * sh, in_service * (1 - sh)
        d = dep_q[dep_q.company == LABEL[co]].sort_values("period")
        rep = float(d.depreciation.tail(4).sum())
        straight = serv / life[co] + bld / LONG_LIFE
        geo = serv * GEOMETRIC["servers"] / life[co] + bld * GEOMETRIC["buildings"] / LONG_LIFE
        rows.append(dict(company=LABEL[co], as_of=str(pd.Timestamp(last).date()), in_service_end_bn=in_service_end / 1e9,
                         in_service_avg_bn=in_service / 1e9, cip_tagged=bool(len(cip)),
                         servers_share=sh, reported_dep_4q_bn=rep / 1e9, straight_bn=straight / 1e9,
                         straight_gap=straight / rep - 1, geometric_bn=geo / 1e9, geometric_gap=geo / rep - 1,
                         straight_within_10pct=abs(straight / rep - 1) <= REC_TOL,
                         geometric_within_10pct=abs(geo / rep - 1) <= REC_TOL,
                         node_A_reliable=abs(straight / rep - 1) <= REC_TOL))   # audit session 17: label node-level A
    out = pd.DataFrame(rows)
    tot = out[["reported_dep_4q_bn", "straight_bn", "geometric_bn"]].sum()
    out.loc[len(out)] = dict(company="all six", as_of="", in_service_end_bn=out.in_service_end_bn.sum(),
                             in_service_avg_bn=out.in_service_avg_bn.sum(), cip_tagged="", servers_share=float("nan"),
                             reported_dep_4q_bn=tot.reported_dep_4q_bn, straight_bn=tot.straight_bn,
                             straight_gap=tot.straight_bn / tot.reported_dep_4q_bn - 1, geometric_bn=tot.geometric_bn,
                             geometric_gap=tot.geometric_bn / tot.reported_dep_4q_bn - 1,
                             straight_within_10pct=abs(tot.straight_bn / tot.reported_dep_4q_bn - 1) <= REC_TOL,
                             geometric_within_10pct=abs(tot.geometric_bn / tot.reported_dep_4q_bn - 1) <= REC_TOL,
                             node_A_reliable=abs(tot.straight_bn / tot.reported_dep_4q_bn - 1) <= REC_TOL)
    return out


def bain_check(server_share: float, life: float = 6.0, rs=HYPERSCALER_R, margins=MARGINS) -> dict:
    """Item 6. Bain (Technology Report 2025) states two numbers: $500B of annual capex by 2030 'corresponds
    to' $2T of annual revenue, from 'sustainable ratios of capex to revenue for cloud service providers';
    the ratio itself is not published. Its arithmetic is therefore one division (implied ratio 25%), and
    the check that can be made is whether this method, applied to $500B a year at a steady state, needs
    revenue near $2T: K = I / d, required revenue = K (r + d) / m."""
    d_avg = server_share / life + (1 - server_share) / LONG_LIFE
    k = BAIN["capex_bn"] / d_avg
    req = {(r, m): k * (r + d_avg) / m for r in rs for m in margins}
    lo, hi = min(req.values()), max(req.values())
    return dict(implied_capex_to_revenue=BAIN["capex_bn"] / BAIN["revenue_bn"], d_avg=d_avg, steady_state_K_bn=k,
                required_low_bn=lo, required_high_bn=hi,
                within_15pct=any(abs(v / BAIN["revenue_bn"] - 1) <= 0.15 for v in req.values()), grid=req)


def load_all():
    facts = {co: cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json")) for co in NODES}
    shares, life = server_shares(), lives()
    filed = oracle_filed_share(read("ppe_classes.csv"))
    caps = {co: node_capital(co, facts[co], shares[co], filed if co == "orcl" else None) for co in NODES}
    return facts, shares, life, filed, caps


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    facts, shares, life, filed, caps = load_all()
    pd.set_option("display.width", 200)
    if cmd == "check":
        dq = pd.read_csv(os.path.join(RESULTS, "depreciation_quarterly.csv")).rename(columns={"Unnamed: 0": "period"})
        rec = reconcile(facts, shares, life, dq, filed)
        print("Item 2, reconciliation with accounting rates (full in-service stock vs reported depreciation, last 4 quarters):")
        print(rec.round(3).to_string(index=False))
        b = bain_check(float(np.median(list(shares.values()))))
        lo_k = min(b["grid"], key=b["grid"].get); hi_k = max(b["grid"], key=b["grid"].get)
        print(f"\nItem 6, Bain: implied capex/revenue {b['implied_capex_to_revenue']:.0%} (Bain gives no ratio); this method at a "
              f"steady $500B a year (d {b['d_avg']:.3f}, K ${b['steady_state_K_bn']:,.0f}B) needs ${b['required_low_bn']:,.0f}B "
              f"(r {lo_k[0]:.0%}, margin {lo_k[1]:.0%}) to ${b['required_high_bn']:,.0f}B (r {hi_k[0]:.0%}, margin {hi_k[1]:.0%}): "
              f"{'within' if b['within_15pct'] else 'not within'} 15% of $2,000B at some (r, m)")
        dr, per = rental_d(read("gpu_rent_history.csv"))
        print(f"\nItem 3, rental d for servers: median {dr:.3f} across " + ", ".join(f"{s} {v:+.3f}" for s, v in sorted(per.items()))
              + f" (spread {min(per.values()):+.3f} to {max(per.values()):+.3f}, reported beside every value)")
        print(f"item 5 registered (both chats' A1 rows stamped): {registered()}")
        print("accounting d: " + ", ".join(f"{LABEL[c]} {1 / life[c]:.3f}" for c in NODES))
        rmap, rev = read("ai_revenue_map.csv"), read("ai_revenue.csv")
        for basis in ("all", "filed"):
            r = revenue(rev, rmap, basis)
            print(f"revenue quarters computable ({basis}): {', '.join(str(p) for p in r.index)}")
        os.makedirs(RESULTS, exist_ok=True)
        rec.to_csv(os.path.join(RESULTS, "revenue_adequacy_reconcile.csv"), index=False)
        print("wrote results/revenue_adequacy_reconcile.csv")
    else:
        rmap, rev = read("ai_revenue_map.csv"), read("ai_revenue.csv")
        dr, _ = rental_d(read("gpu_rent_history.csv"))
        grids = {b: compute(caps, revenue(rev, rmap, b), dr, life) for b in ("all", "filed")}
        for b, g in grids.items():
            g.to_csv(os.path.join(RESULTS, f"revenue_adequacy_{b}.csv"), index=False)
            print(f"\n{b}:\n{headline(g).round(3).to_string()}")
