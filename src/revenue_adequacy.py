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
  2. Classes, from each node's filed property note (reported/ppe_classes.csv) plus the XBRL tag where one
     is still filed: construction in progress charged r only; servers and network equipment at their filed
     share of in-service gross PP&E; the rest is buildings, power and land improvements at d = 1/20
     (depreciation.LONG_LIFE). Between filings a node's construction in progress keeps its last filed
     share of net PP&E (Amazon files it once a year). Microsoft files none, so its construction sits in
     the in-service stock and is flagged. The depreciation model's fitted share is used only for a node
     with no filed split. (Corrected 22 Dec 2026, before any value of A: X038, Astra's AS003.)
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
`compute` refuses to run on real data until both chats' A1 rows are in a stamp digest (registered()).

First values (X038, Astra's AS001). A later rent reading re-estimates d for every quarter, so a value
recomputed later can differ from the one first published. A1 is scored on each quarter's first complete
value, frozen with its inputs by src/a1_prints.py. `run` freezes whatever is ready before it writes the
revised history, so no quarter is ever seen before it is frozen. Inputs fail closed: a counted series
with no value, two values for one quarter, or a grid without all 32 finite variants gives no headline.

    python src/revenue_adequacy.py check     # items 2 and 6, the rental d by series, revenue coverage
    python src/revenue_adequacy.py run       # freeze complete quarters, then the revised history
    python src/revenue_adequacy.py auto      # check, and run once registered: what refresh.py calls, so that
                                             # a quarter freezes at the first refresh after it is ready
"""
from __future__ import annotations
import glob
import math
import os
import sys
from itertools import product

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
D_NAMES = ("rental", "accounting")
DESIGN = set(product(R_VARIANTS, MARGINS, D_NAMES, LAGS))      # the 32 variants of the headline
FIRST_FULL_YEAR, LATEST_FROM = 2024, "2026-07"
GEOMETRIC = {"servers": 1.65, "buildings": 0.91}     # Hulten-Wykoff declining-balance rates, as BEA uses
REC_TOL = 0.10
BAIN = dict(capex_bn=500, revenue_bn=2000, year=2030)
REGISTERED = None                                     # an override; normally registered() decides
A1_QIDS = ("A1-EASING-2027Q3", "A1-STRESS-2027Q3")    # item 5's rule as forecast rows (WATCHLIST v1.8)
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def registered(root: str = ROOT_DIR) -> bool:
    """Item 5 is met when both chats' rows for A1's two legs are in stamp digests that have an
    OpenTimestamps proof (a digest alone attests nothing outside this repo)."""
    s = set()
    for d in glob.glob(os.path.join(root, "forecasts", "stamps", "*.txt")):
        if os.path.exists(d + ".ots"):
            parts = [line.split() for line in open(d, encoding="utf-8")]
            s |= {(x[3], x[4]) for x in parts if len(x) == 5 and x[0] == "row"}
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


def filed_shares(ppe: pd.DataFrame, co: str) -> pd.Series:
    """A node's servers-and-network share of in-service gross PP&E, by filed balance date."""
    o = ppe[ppe.company == LABEL[co]].pivot(index="date", columns="item", values="value").astype(float)
    if "servers_network_gross" not in o:
        return pd.Series(dtype=float)
    cip = o.construction_in_progress.fillna(0.0) if "construction_in_progress" in o else 0.0
    sh = (o.servers_network_gross / (o.ppe_gross_total - cip)).dropna()
    sh.index = pd.to_datetime(sh.index)
    return sh.sort_index()


def filed_cip(facts: dict, ppe: pd.DataFrame, co: str) -> pd.Series:
    """Construction in progress (USD) by calendar quarter: the XBRL tag and the property note together.
    Raises if the two disagree by more than 1% at a date."""
    tag = cf.instant(facts, "ConstructionInProgressGross")
    tag = {pd.Timestamp(d): float(v) for d, v in tag.items()} if len(tag) else {}
    n = ppe[(ppe.company == LABEL[co]) & (ppe.item == "construction_in_progress")]
    for d, v in zip(pd.to_datetime(n.date), n.value.astype(float) * 1e6):
        if d in tag and abs(tag[d] / v - 1) > 0.01:
            raise ValueError(f"{co}: construction in progress at {d.date()} is {tag[d]:,.0f} tagged, {v:,.0f} in the note")
        tag[d] = v
    s = pd.Series(tag, dtype=float).sort_index()
    if len(s):
        s = s.groupby(pd.DatetimeIndex(s.index).to_period("Q")).last()
    return s


def classes(co: str, facts: dict, ppe: pd.DataFrame, fitted: float) -> pd.DataFrame:
    """Per calendar quarter: K (net PP&E with finance leases), construction in progress and how it is
    known, and the servers share of the in-service part."""
    k = returns.capital(facts, co)
    k.index = pd.to_datetime(k.index)
    q = k.groupby(k.index.to_period("Q")).last()
    out = pd.DataFrame({"K": q})
    f = filed_cip(facts, ppe, co)
    f = f[f.index.isin(q.index)]
    if len(f):
        share = (f / q.reindex(f.index)).reindex(q.index).ffill().bfill()
        out["cip"] = np.where(q.index.isin(f.index), f.reindex(q.index), share * q)
        out["cip_basis"] = np.where(q.index.isin(f.index), "filed", "last filed share of net PP&E")
    else:
        out["cip"], out["cip_basis"] = 0.0, "not filed: in service"
    sh = filed_shares(ppe, co)
    if len(sh):
        out["serv_share"] = [float((sh[sh.index <= p.end_time] if (sh.index <= p.end_time).any() else sh.iloc[:1]).iloc[-1]) for p in q.index]
        out["share_basis"] = "filed"
    else:
        out["serv_share"], out["share_basis"] = fitted, "fitted"
    return out


def node_capital(co: str, facts: dict, fitted: float, ppe: pd.DataFrame) -> pd.DataFrame:
    """classes() since 2022 Q4, with dK and cip as increases on the 2022 Q4 balances."""
    c = classes(co, facts, ppe, fitted)
    base_k, base_c = (0.0, 0.0) if co in ZERO_BASE else (float(c.K[BASE_Q]), float(c.cip[BASE_Q]))
    c.insert(1, "dK", c.K - base_k)
    c["cip"] = np.minimum((c.cip - base_c).clip(lower=0), c.dK.clip(lower=0))
    return c[c.index >= BASE_Q]


def revenue(rev: pd.DataFrame, rmap: pd.DataFrame, basis: str = "all") -> pd.Series:
    """Quarterly counted revenue (USD bn) for quarters where every counted item with a series has a
    value; basis 'filed' keeps only items graded filed_*. A counted item with no rows at all leaves every
    quarter incomplete, and two values for one item and quarter raise (AS001)."""
    if basis not in ("all", "filed"):
        raise ValueError(f"unknown revenue basis {basis!r}")
    counted = rmap[(rmap.counts == "yes") & (rmap.series_in_ai_revenue_csv == "yes")]
    if basis == "filed":
        counted = counted[counted.grade.astype(str).str.startswith("filed")]
    items = list(counted.item)
    if not items or len(set(items)) < len(items):
        raise ValueError(f"the revenue map has no counted item, or a repeated one, on basis {basis!r}")
    r = rev[rev.item.isin(items) & (rev.kind == "actual")].copy()
    r["period"] = pd.PeriodIndex(r.period.astype(str), freq="Q")
    dup = r[r.duplicated(["period", "item"], keep=False)]
    if len(dup):
        raise ValueError("two values for one series and quarter: " +
                         ", ".join(sorted({f"{i} {p}" for i, p in zip(dup.item, dup.period)})) + "; adjudicate the source first")
    r["value_usd_bn"] = pd.to_numeric(r.value_usd_bn, errors="raise")
    piv = r.pivot(index="period", columns="item", values="value_usd_bn").reindex(columns=items)
    piv = piv.replace([np.inf, -np.inf], np.nan).dropna()
    return piv.sum(axis=1).sort_index()


def gross_over_net(co: str, facts: dict, ppe: pd.DataFrame, quarters) -> pd.Series:
    """A node's gross over net in-service PP&E at its latest property note on or before each quarter (the
    first note for earlier ones). Used only for the information line beside A1 (audit A020): 1 / life is
    charged on gross cost, so on net capital it is too low by this ratio."""
    o = ppe[ppe.company == LABEL[co]].pivot(index="date", columns="item", values="value").astype(float) * 1e6
    if "construction_in_progress" not in o:
        o["construction_in_progress"] = 0.0
    o.index = pd.to_datetime(o.index)
    net = returns.capital(facts, "")                       # the balance-sheet line the note adds up to
    o = o[o.index.isin(net.index)].fillna({"construction_in_progress": 0.0})
    cip = o.construction_in_progress
    r = ((o.ppe_gross_total - cip) / (net.reindex(o.index) - cip)).sort_index()
    return pd.Series([float((r[r.index <= p.end_time] if (r.index <= p.end_time).any() else r.iloc[:1]).iloc[-1]) for p in quarters], index=quarters)


# ---------------------------------------------------------------- the ratio
def charge(caps: dict, q: pd.Period, rv: str, d_serv: dict, lag: int, scale: dict | None = None) -> float:
    """Annual capital charge (USD bn) at quarter q (capital at q - lag). `scale` multiplies a node's
    depreciation rates, for the information line only."""
    tot = 0.0
    for co, c in caps.items():
        p = q - lag
        if p not in c.index:
            return float("nan")
        row = c.loc[p]
        r = r_for(rv, co)
        in_service = max(float(row.dK) - float(row.cip), 0.0)
        serv = in_service * float(row.serv_share)
        k = float(scale[co][p]) if scale else 1.0
        tot += serv * (r + k * d_serv[co]) + (in_service - serv) * (r + k / LONG_LIFE) + float(row.cip) * r
    return tot / 1e9


def compute(caps: dict, rev_q: pd.Series, d_rent: float, life: dict, allow: bool = False,
            accounting_scale: dict | None = None) -> pd.DataFrame:
    """A for every quarter with revenue and every variant. Refuses on real data until REGISTERED.
    accounting_scale (gross_over_net by node) scales the accounting variants' rates: information, never A1."""
    if not (REGISTERED or allow or registered()):
        raise RuntimeError("R006 item 5: both chats' rows for " + " and ".join(A1_QIDS) + " must be in a stamp "
                           "digest that has its .ots proof before the first value of A is computed")
    rows = []
    for q, rv_bn in rev_q.items():
        for rv in R_VARIANTS:
            for m in MARGINS:
                for dname in D_NAMES:
                    d_serv = {co: (d_rent if dname == "rental" else 1 / life[co]) for co in caps}
                    for lag in LAGS:
                        ch = charge(caps, q, rv, d_serv, lag, accounting_scale if dname == "accounting" else None)
                        rows.append(dict(quarter=str(q), r=rv, margin=m, d=dname, lag=lag, revenue_annual_bn=4 * rv_bn,
                                         charge_bn=ch, A=4 * rv_bn * m / ch if ch == ch and ch > 0 else float("nan")))
    return pd.DataFrame(rows)


def headline(grid: pd.DataFrame) -> pd.DataFrame:
    """Median and range per quarter, or NaN unless the quarter has each of the 32 variants exactly once,
    all finite (AS001)."""
    rows = {}
    for q, g in grid.groupby("quarter"):
        a = g.A.to_numpy(dtype=float)
        keys = set(zip(g.r, g.margin, g.d, g.lag))
        ok = len(g) == len(DESIGN) and keys == DESIGN and np.isfinite(a).all()
        rows[q] = dict(median=float(np.median(a)) if ok else float("nan"), low=float(a.min()) if ok else float("nan"),
                       high=float(a.max()) if ok else float("nan"), n_variants=int(np.isfinite(a).sum()), complete=bool(ok))
    return pd.DataFrame.from_dict(rows, orient="index")


# ---------------------------------------------------------------- checks (items 2 and 6)
def reconcile(facts: dict, shares: dict, life: dict, dep_q: pd.DataFrame, ppe: pd.DataFrame) -> pd.DataFrame:
    """Item 2: the depreciation part of the charge with accounting rates, on each node's full
    in-service stock averaged over the last four quarters, against its reported depreciation over
    them. Both straight 1/life and the geometric equivalents (Hulten-Wykoff R/life) are shown. Where
    construction in progress is not filed (Microsoft) it sits in the in-service stock, which overstates
    the depreciation part."""
    rows = []
    for co in NODES:
        c = classes(co, facts[co], ppe, shares[co])
        # the flow over four quarters is set by the stock during them, not at their end: average the five
        # quarter-end stocks t-4..t with trapezoid weights (a stock growing 50% a year averages ~80% of its end)
        ends = c.iloc[-5:]
        w = np.array([0.5, 1, 1, 1, 0.5]) / 4 if len(ends) == 5 else np.ones(len(ends)) / len(ends)
        stock = (ends.K - ends.cip).to_numpy(dtype=float)
        in_service_end, in_service = float(stock[-1]), float(np.dot(w, stock))
        sh, last = float(np.dot(w, stock * ends.serv_share)) / in_service, returns.capital(facts[co], co).index[-1]
        serv, bld = in_service * sh, in_service * (1 - sh)
        d = dep_q[dep_q.company == LABEL[co]].sort_values("period")
        rep = float(d.depreciation.tail(4).sum())
        straight = serv / life[co] + bld / LONG_LIFE
        geo = serv * GEOMETRIC["servers"] / life[co] + bld * GEOMETRIC["buildings"] / LONG_LIFE
        rows.append(dict(company=LABEL[co], as_of=str(pd.Timestamp(last).date()), in_service_end_bn=in_service_end / 1e9,
                         in_service_avg_bn=in_service / 1e9, cip_basis=ends.cip_basis.iloc[-1], share_basis=ends.share_basis.iloc[-1],
                         servers_share=sh, reported_dep_4q_bn=rep / 1e9, straight_bn=straight / 1e9,
                         straight_gap=straight / rep - 1, geometric_bn=geo / 1e9, geometric_gap=geo / rep - 1,
                         straight_within_10pct=abs(straight / rep - 1) <= REC_TOL,
                         geometric_within_10pct=abs(geo / rep - 1) <= REC_TOL,
                         node_A_reliable=abs(straight / rep - 1) <= REC_TOL))   # audit session 17: label node-level A
    out = pd.DataFrame(rows)
    tot = out[["reported_dep_4q_bn", "straight_bn", "geometric_bn"]].sum()
    out.loc[len(out)] = dict(company="all six", as_of="", in_service_end_bn=out.in_service_end_bn.sum(),
                             in_service_avg_bn=out.in_service_avg_bn.sum(), cip_basis="", share_basis="", servers_share=float("nan"),
                             reported_dep_4q_bn=tot.reported_dep_4q_bn, straight_bn=tot.straight_bn,
                             straight_gap=tot.straight_bn / tot.reported_dep_4q_bn - 1, geometric_bn=tot.geometric_bn,
                             geometric_gap=tot.geometric_bn / tot.reported_dep_4q_bn - 1,
                             straight_within_10pct=abs(tot.straight_bn / tot.reported_dep_4q_bn - 1) <= REC_TOL,
                             geometric_within_10pct=abs(tot.geometric_bn / tot.reported_dep_4q_bn - 1) <= REC_TOL,
                             node_A_reliable=abs(tot.straight_bn / tot.reported_dep_4q_bn - 1) <= REC_TOL)
    return out


def reconcile_gross(ppe: pd.DataFrame, life: dict, dep_q: pd.DataFrame) -> pd.DataFrame:
    """Item 2's gap explained (X038): companies charge straight-line depreciation on gross cost, while the
    ratio's capital is net. The same rates on filed gross in-service cost, interpolated between filed
    dates and averaged over the four quarters to the last one, against depreciation over those quarters."""
    rows = []
    for co in NODES:
        o = ppe[ppe.company == LABEL[co]].pivot(index="date", columns="item", values="value").astype(float)
        if "construction_in_progress" not in o:
            o["construction_in_progress"] = 0.0
        o = o.dropna(subset=["servers_network_gross"]).fillna({"construction_in_progress": 0.0})
        o.index = pd.to_datetime(o.index)
        end = o.index[-1]
        d = dep_q[dep_q.company == LABEL[co]]
        t = pd.to_datetime(d.period)
        rep = float(d.depreciation[(t <= end) & (t > end - pd.DateOffset(months=12))].sum()) / 1e9
        at = [(end - pd.DateOffset(months=3 * i)).toordinal() for i in range(4, -1, -1)]
        mean = lambda s: float(np.dot([0.5, 1, 1, 1, 0.5], np.interp(at, [x.toordinal() for x in s.index], s.values))) / 4e3
        g, sv = mean(o.ppe_gross_total - o.construction_in_progress), mean(o.servers_network_gross)
        model = sv / life[co] + (g - sv) / LONG_LIFE
        rows.append(dict(company=LABEL[co], to=str(end.date()), gross_in_service_bn=g, reported_dep_bn=rep, straight_on_gross_bn=model,
                         gap=model / rep - 1))
    out = pd.DataFrame(rows)
    out.loc[len(out)] = dict(company="all six", to="", gross_in_service_bn=out.gross_in_service_bn.sum(), reported_dep_bn=out.reported_dep_bn.sum(),
                             straight_on_gross_bn=out.straight_on_gross_bn.sum(), gap=out.straight_on_gross_bn.sum() / out.reported_dep_bn.sum() - 1)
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
    ppe = read("ppe_classes.csv")
    caps = {co: node_capital(co, facts[co], shares[co], ppe) for co in NODES}
    return facts, shares, life, ppe, caps


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    facts, shares, life, ppe, caps = load_all()
    pd.set_option("display.width", 200)
    if cmd in ("check", "auto"):
        dq = pd.read_csv(os.path.join(RESULTS, "depreciation_quarterly.csv")).rename(columns={"Unnamed: 0": "period"})
        rec = reconcile(facts, shares, life, dq, ppe)
        print("Item 2, reconciliation with accounting rates (full in-service stock vs reported depreciation, last 4 quarters):")
        print(rec.round(3).to_string(index=False))
        b = bain_check(float(np.median([c.serv_share.iloc[-1] for c in caps.values()])))
        rg = reconcile_gross(ppe, life, dq)
        print("\nThe same rates on filed gross cost, which is what companies depreciate:")
        print(rg.round(3).to_string(index=False))
        nodes = rg[rg.company != "all six"]
        rest = nodes[nodes.company != "Amazon"]
        print(f"The aggregate hides offsetting errors: without Amazon {rest.straight_on_gross_bn.sum() / rest.reported_dep_bn.sum() - 1:+.1%}; "
              f"mean absolute node gap {nodes.gap.abs().mean():.1%} (audit A020)")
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
        rg.to_csv(os.path.join(RESULTS, "revenue_adequacy_reconcile_gross.csv"), index=False)
        print("wrote results/revenue_adequacy_reconcile.csv and revenue_adequacy_reconcile_gross.csv")
    if cmd == "run" or (cmd == "auto" and registered()):
        import a1_prints
        for path in a1_prints.freeze_ready():         # frozen before the revised history can be seen
            print(f"froze the first value: {path}")
        rmap, rev = read("ai_revenue_map.csv"), read("ai_revenue.csv")
        dr, _ = rental_d(read("gpu_rent_history.csv"))
        for b in ("all", "filed"):
            g = compute(caps, revenue(rev, rmap, b), dr, life)
            g.to_csv(os.path.join(RESULTS, f"revenue_adequacy_{b}.csv"), index=False)
            print(f"\n{b} (revised history, not what A1 is scored on):\n{headline(g).round(3).to_string()}")
        a1_prints.report()
