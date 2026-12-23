"""
multiverse.py -- every defensible variant of each headline (audit proposal R003).

Each analysis runs every combination of the choices the audit chat wrote down before this harness
existed (audit/r003_choice_sets.md). For each headline it reports the median, the range, and where the
headline sits among all the variants (its percentile). A headline outside the middle half of its own
range must say so in its first sentence. Registered thresholds are never varied. For lights, the
harness varies the measurement feeding them and reports how often each status holds.

    python src/multiverse.py returns contagion dd     # seconds
    python src/multiverse.py history                  # 72 specifications; resumes from its cache,
                                                      # stopping after --max-seconds (default 150). SUPERSEDED 23 Dec 2026 by history_v2.py: this part
                                                      # uses v1's significance test, which is too generous (audit A038), and all equipment
    python src/multiverse.py summary                  # results/multiverse_summary.csv
Data come from DATA_DIR (default data/). To check the pass condition (current choices reproduce
the published headline exactly), run with DATA_DIR=data/snapshots/20261202.

Not built (dated reason in DECISIONS 2026-12-09): returns' "operating income excluding disclosed one-off
charges over $1B" needs a sourced list of charges that the project doesn't have yet.
"""
from __future__ import annotations
import itertools
import os
import sys
import time

import numpy as np
import pandas as pd

DATA = os.environ.get("DATA_DIR", "data")
OUT = os.path.join("results", "multiverse")

CHOICES = {
    "returns": {"window": [4, 8], "lag": [0, 4, 2], "capital": ["ppe_incl_finance_leases", "plus_operating_lease_rou"]},
    "contagion": {"lands_on": ["clouds only", "pro rata, all compute", "pro rata, all costs"],
                  "unbuilt": ["uniform 25%", "uniform 50%", "uniform 75%",
                              "by cloud, Oracle 50%", "by cloud, Oracle 75%", "by cloud, Oracle 90%"],
                  "flow_through": [0.5, 0.7, 0.9], "raised": [0.25, 0.5, 0.75]},
    "dd": {"vol_window": [126, 252, 504], "default_point": ["kmv", "all debt"], "leases": ["excluded", "included"]},
    "history": {"lead": [12, 18, 24], "false_window": ["-12,+24", "-6,+18"], "gap": [3, 6, 9],
                "capex_dating": ["last month", "first month"], "publication_lag": ["none", "+1 orders/production, +2 profits"]},
}
CURRENT = {
    "returns": [dict(window=4, lag=0, capital="ppe_incl_finance_leases"),          # "about 15%" (E2's measure)
                dict(window=8, lag=4, capital="ppe_incl_finance_leases")],         # "37% lagged" (X8's measure)
    "contagion": dict(lands_on="clouds only", unbuilt="uniform 50%", flow_through=0.7, raised=0.5),
    "dd": dict(vol_window=252, default_point="kmv", leases="excluded"),
    "history": dict(lead=24, false_window="-12,+24", gap=6, capex_dating="last month", publication_lag="none"),
}
N_NULL = 1000          # circular shifts per history specification (the published run used 2,000)


def grid(choices: dict) -> list:
    keys = list(choices)
    return [dict(zip(keys, v)) for v in itertools.product(*(choices[k] for k in keys))]


def summarize(values, current: float) -> dict:
    """Median, range and the current value's percentile (mid-rank: ties count half)."""
    v = np.asarray([x for x in values if x == x], dtype=float)
    pct = 100 * (np.sum(v < current) + 0.5 * np.sum(v == current)) / len(v)
    return dict(n_specs=len(v), current=current, median=float(np.median(v)), low=float(v.min()), high=float(v.max()),
                percentile=float(pct), in_middle_half=bool(25 <= pct <= 75))


# ------------------------------------------------------------------ returns
def returns_panels() -> pd.DataFrame:
    import returns as rt, circular_funding as cf
    out = []
    for co in rt.FIVE:
        p = rt.company(co)
        f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
        rou = cf.instant(f, "OperatingLeaseRightOfUseAsset")
        p["rou"] = rou.reindex(p.index).fillna(0.0)       # leases weren't on balance sheets before 2019
        out.append(p)
    return pd.concat(out)


def returns_spec(panels: pd.DataFrame, window: int, lag: int, capital: str) -> pd.Series:
    """The five's combined return on new capital, by calendar quarter (all five filed)."""
    h = panels.copy()
    if capital == "plus_operating_lease_rou":
        h["capital"] = h.capital + h.rou
    g = h.groupby("quarter")
    t = g[["op_income_4q", "capital"]].sum(min_count=1)
    t = t[(g.op_income_4q.count() == 5) & (g.capital.count() == 5)]
    return t.op_income_4q.diff(window) / t.capital.shift(lag).diff(window)


def run_returns() -> pd.DataFrame:
    P = returns_panels()
    rows = []
    for s in grid(CHOICES["returns"]):
        x = returns_spec(P, **s).dropna()
        rows.append(dict(**s, quarter=str(x.index[-1]), value=float(x.iloc[-1])))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ contagion
def run_contagion() -> pd.DataFrame:
    import contagion as cg, circular_funding as cf
    x = cg.exposures(); pay = cg.near_term_payments(x)
    oi4 = {}
    for co, tk in (("orcl", "Oracle"), ("msft", "Microsoft"), ("amzn", "Amazon"), ("crwv", "CoreWeave")):
        f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
        oi4[tk] = cf.quarterly(f, "OperatingIncomeLoss").tail(4).sum() / 1e9
    k_rev = cg.k_per_revenue()
    plan = pd.read_csv(os.path.join(cg.REPORTED, "openai.csv")).set_index("item")
    compute = float(plan.loc["compute_and_infrastructure", "value_usd_bn"]) / 5
    other = float(plan.loc["other_costs", "value_usd_bn"]) / 5
    burn = -float(plan.loc["free_cash_flow_cumulative", "value_usd_bn"]) / 5
    pools = {"clouds only": sum(pay.values()), "pro rata, all compute": compute, "pro rata, all costs": compute + other}
    rows = []
    for s in grid(CHOICES["contagion"]):
        phi = (1 - s["raised"]) * burn / pools[s["lands_on"]]          # shortfall a year / payments pool a year
        if s["unbuilt"].startswith("uniform"):
            ub = {c: float(s["unbuilt"].split()[1].rstrip("%")) / 100 for c in pay}
        else:
            o = float(s["unbuilt"].split()[-1].rstrip("%")) / 100
            ub = {"Microsoft": 0.0, "Oracle": o, "Amazon": 0.5, "CoreWeave": 0.5}
        d = pd.concat([cg.scenario(phi, {c: p}, {c: oi4[c]}, k_rev, s["flow_through"], ub[c]) for c, p in pay.items()])
        rows.append(dict(**s, phi=phi, oracle_hit_pct_oi=float(d.loc["Oracle", "hit_pct_op_income_per_year"]),
                         msft_hit_pct_oi=float(d.loc["Microsoft", "hit_pct_op_income_per_year"]),
                         nvda_second_round_bn=float(cg.NVDA_RATIO * d.capex_cancelled.sum())))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ distance to default
def dd_spec(co: str, ticker: str, r: float, vol_window: int, default_point: str, leases: str, asof=None) -> float:
    """market.borrower_dd with the three choices exposed (same point-in-time rules)."""
    import market as mk, circular_funding as cf
    f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
    px = mk.prices(ticker)
    if asof is not None:
        px = px[px.index <= pd.Timestamp(asof)]
    ret = np.log(px).diff().dropna().tail(vol_window)
    sigma_E = ret.std() * np.sqrt(252)
    cutoff = px.index[-1] - pd.Timedelta(days=45)
    n, _ = mk.shares(f, cutoff)
    E = px.iloc[-1] * n
    debt_tag, due_tag = mk.DEBT[co]
    pit = lambda tag: cf.instant(f, tag)[lambda s: s.index <= cutoff].iloc[-1]
    debt, due = pit(debt_tag), pit(due_tag)
    if co == "orcl":
        debt = debt + due
    if leases == "included":
        lease = lambda tag: (lambda s: float(s.iloc[-1]) if len(s) else 0.0)(cf.instant(f, tag)[lambda s: s.index <= cutoff])
        debt = debt + lease("OperatingLeaseLiability") + lease("FinanceLeaseLiability")
        due = due + lease("OperatingLeaseLiabilityCurrent") + lease("FinanceLeaseLiabilityCurrent")
    F = mk.default_point(due, debt) if default_point == "kmv" else debt
    return float(mk.merton(E, sigma_E, F, r)["dd"]), str(px.index[-1].date())


def run_dd(asof=None) -> pd.DataFrame:
    ff = pd.read_csv(os.path.join(DATA, "fedfunds.csv"))
    r = float(pd.to_numeric(ff.iloc[:, 1], errors="coerce").dropna().iloc[-1]) / 100
    rows = []
    for co, tk in (("crwv", "CRWV"), ("orcl", "ORCL")):
        for s in grid(CHOICES["dd"]):
            dd, date = dd_spec(co, tk, r, **s, asof=asof)
            rows.append(dict(company=co, **s, price_date=date, dd=dd))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ history
LAGGED = {"orders_tech": 1, "orders_core": 1, "supplier_decel": 1, "capex_decel": 1, "earnings_squeeze": 2}
BASE = ["orders_tech", "orders_core", "supplier_decel", "credit", "earnings_squeeze", "capex_decel"]


def lag_signals(S: pd.DataFrame) -> pd.DataFrame:
    """Shift each signal by its publication lag (months) and rebuild any3 from the shifted parts."""
    S = S.copy()
    for c, k in LAGGED.items():
        S[c] = S[c].shift(k)
    on = S[BASE].astype(float)
    S["any3"] = (on.sum(axis=1) >= 3).where(on.notna().sum(axis=1) >= 3)
    return S


def history_spec(d: dict, S0: pd.DataFrame, spec: dict, n_null: int = N_NULL) -> pd.DataFrame:
    import history as h
    from psy_v3 import benjamini_hochberg
    back, fwd = (int(x) for x in spec["false_window"].split(","))
    h.LEAD_WINDOW, h.FALSE_BACK, h.FALSE_FWD, h.GAP = spec["lead"], -back, fwd, spec["gap"]
    try:
        capex = [e for e in h.capex_events(d["ipe"]) if e >= pd.Timestamp(h.START)]
        if spec["capex_dating"] == "first month":
            capex = list(h.month_end([e - pd.DateOffset(months=2) for e in capex]))
        ev = {"capex": capex,
              "supplier": [e for e in h.supplier_events(d["semis"]) if e >= pd.Timestamp(h.START)],
              "equity": [e for e in h.equity_events(d["nasdaq"]) if e >= pd.Timestamp(h.START)]}
        S = lag_signals(S0) if spec["publication_lag"] != "none" else S0
        rows = []
        for name in S.columns:
            for et, events in ev.items():
                r = h.score(S[name], events)
                if r:
                    rows.append(dict(signal=name, event=et, hits=r["hits"], n_events=r["n_events"],
                                     false_alarms=r["false_alarms"], **h.null_test(S[name], events, n_null)))
        R = pd.DataFrame(rows)
        bh = benjamini_hochberg(dict(enumerate(R.p_skill.values)))
        R["q_skill"] = [bh[i][1] for i in range(len(R))]
        for k, v in spec.items():
            R[k] = v
        return R
    finally:
        h.LEAD_WINDOW, h.LATE_WINDOW, h.FALSE_BACK, h.FALSE_FWD, h.GAP = 24, 12, 12, 24, 6


def run_history(max_seconds: float = 150, n_null: int = N_NULL) -> pd.DataFrame:
    import history as h
    os.makedirs(OUT, exist_ok=True)
    cache = os.path.join(OUT, f"history_specs_n{n_null}.csv")
    done = pd.read_csv(cache) if os.path.exists(cache) else pd.DataFrame()
    key = lambda s: "|".join(str(s[k]) for k in CHOICES["history"])
    have = set(done.apply(lambda r: key(r), axis=1)) if len(done) else set()
    d = {k: h.load(k) for k in h.FILES}
    S0 = h.signals(d)
    t0 = time.time()
    for s in grid(CHOICES["history"]):
        if key(s) in have:
            continue
        if time.time() - t0 > max_seconds:
            print(f"stopped after {max_seconds:.0f}s; run again to continue")
            break
        R = history_spec(d, S0, s, n_null)
        R.to_csv(cache, mode="a", header=not os.path.exists(cache), index=False)
        have.add(key(s))
    out = pd.read_csv(cache)
    print(f"history: {len(set(out.apply(key, axis=1)))} of {len(grid(CHOICES['history']))} specifications done")
    return out


# ------------------------------------------------------------------ summary
HISTORY_HEADLINES = [("orders_core", "capex", "H1"), ("credit", "capex", "H2"), ("capex_decel", "equity", "H3"),
                     ("earnings_squeeze", "capex", "H4")]


def summary() -> pd.DataFrame:
    rows = []
    def add(headline, values, current, unit, note=""):
        rows.append(dict(headline=headline, unit=unit, **summarize(values, current), note=note))
    p = os.path.join("results", "multiverse_returns.csv")
    if os.path.exists(p):
        R = pd.read_csv(p)
        for cur, name in zip(CURRENT["returns"], ("return on new capital, unlagged 4q (E2)", "return on new capital, 8q lagged 4q (X8)")):
            c = R[(R.window == cur["window"]) & (R.lag == cur["lag"]) & (R.capital == cur["capital"])].value.iloc[0]
            add(name, R.value, c, "share", f"{R.quarter.iloc[0]}; 12 specifications (profit choice not built)")
        x8 = R[(R.capital == "ppe_incl_finance_leases") & R.lag.isin([2, 4])]
        rows[-1]["note"] += (f"; X8 status across its measure family (lag 2/4, window 4/8, PP&E): easing {np.mean(x8.value >= 0.20):.0%}, "
                             f"stress {np.mean(x8.value < 0.12):.0%}")
    p = os.path.join("results", "multiverse_contagion.csv")
    if os.path.exists(p):
        C = pd.read_csv(p)
        c = C[(C.lands_on == CURRENT["contagion"]["lands_on"]) & (C.unbuilt == CURRENT["contagion"]["unbuilt"]) &
              (C.flow_through == CURRENT["contagion"]["flow_through"]) & (C.raised == CURRENT["contagion"]["raised"])].iloc[0]
        add("Oracle's profit hit, % of a year's operating income", C.oracle_hit_pct_oi, c.oracle_hit_pct_oi, "share", "162 specifications")
        add("Nvidia second-round revenue loss", C.nvda_second_round_bn, c.nvda_second_round_bn, "$bn", "162 specifications")
    import glob
    for p in sorted(glob.glob(os.path.join("results", "multiverse_dd_*.csv"))):
        asof = os.path.basename(p)[len("multiverse_dd_"):-4]
        if True:
            D = pd.read_csv(p)
            for co in ("crwv", "orcl"):
                x = D[D.company == co]
                c = x[(x.vol_window == 252) & (x.default_point == "kmv") & (x.leases == "excluded")].dd.iloc[0]
                note = f"12 specifications; below 1.0 in {np.mean(x.dd < 1.0):.0%}" + (" (M2's share)" if co == "crwv" else "")
                add(f"{co.upper()} distance to default ({asof})", x.dd, c, "sd", note)
    p = os.path.join(OUT, f"history_specs_n{N_NULL}.csv")
    if os.path.exists(p):
        Hh = pd.read_csv(p)
        cur = CURRENT["history"]
        is_cur = np.all([Hh[k].astype(str) == str(v) for k, v in cur.items()], axis=0)
        for sig, ev, code in HISTORY_HEADLINES:
            x = Hh[(Hh.signal == sig) & (Hh.event == ev)]
            c = Hh[is_cur & (Hh.signal == sig) & (Hh.event == ev)].q_skill
            if len(c):
                add(f"{code} ({sig} vs {ev}) q-value", x.q_skill, float(c.iloc[0]), "q",
                    f"{len(x)} specifications; q <= 0.05 in {np.mean(x.q_skill <= 0.05):.0%}, <= 0.10 in {np.mean(x.q_skill <= 0.10):.0%}; n_null {N_NULL}")
    S = pd.DataFrame(rows)
    S.to_csv(os.path.join("results", "multiverse_summary.csv"), index=False)
    return S


if __name__ == "__main__":
    args = sys.argv[1:] or ["returns", "contagion", "dd", "summary"]
    max_s = 150.0
    if "--max-seconds" in args:
        i = args.index("--max-seconds"); max_s = float(args[i + 1]); del args[i:i + 2]
    os.makedirs("results", exist_ok=True)
    pd.set_option("display.width", 220); pd.set_option("display.max_colwidth", 120)
    if "returns" in args:
        run_returns().to_csv("results/multiverse_returns.csv", index=False)
    if "contagion" in args:
        run_contagion().to_csv("results/multiverse_contagion.csv", index=False)
    if "dd" in args:
        D = run_dd(None)
        D.to_csv(f"results/multiverse_dd_{D.price_date.iloc[0]}.csv", index=False)
    if "history" in args:
        run_history(max_s)
    if "summary" in args:
        S = summary()
        print(S.assign(**{c: S[c].round(3) for c in ("current", "median", "low", "high")}).to_string(index=False))
