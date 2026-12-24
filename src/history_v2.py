"""
history_v2.py -- the long-history lights again, with what was known at the time (R008; experiments/log.csv X059).

Rules: audit/r008_acceptance.md, with its amendments of 23 December 2026. Fixed here before any score of a new signal was computed.

DATA       Events and revised signals as in history.py, on information-processing equipment (Y034), from 1986. First prints from FRED's
           "initial release" files: a value counts from its release date on, and first prints are compared with first prints.
SIGNALS    v1's seven, revised data.
           ebp_above_zero (A7a)  the excess bond premium above zero
           ebp_rise (A7b)        the premium at least 0.5 above its lowest level of the previous 12 months. Used as published, no lag
           orders_core_rt (H1)   the last three published months of core orders below the same three a year earlier, first prints; from May 1998
           squeeze_half_rt (H4)  profits below a year earlier in first prints, investment above a year earlier in today's data
FAMILY     28 pairs, for the q values: v1's 21 less the two coupled ones, 6 with the premium, 3 with real-time orders.
           "Not a test" (rule 4): capex_decel and earnings_squeeze against capex downturns, and squeeze_half_rt against everything.
           "Comparison": orders_core on the same months as orders_core_rt; orders_core_rt without the months in the next paragraph.
BREAK      Known before scoring: in April 2001 the orders series changed its definition. Its first prints jump 25% against today's data, so
           comparisons across that month are wrong, in the middle of the 2001 downturn. The family keeps the rule as written. A comparison row
           blanks every month whose 15-month span contains March and April 2001.
VINTAGES   If data/alfred_vintages_*.json exist, the same two signals are also computed from the whole series as it stood on each day (rule 2's
           pre-registered check), which has no such break. Reported beside, not in the family, and not chosen after seeing results.
P VALUES   p_published    v1's: random slides of 24 months or more
           p_calibrated   rule 6: the share of all slides that would earn a published p at least as small. The q values use this one
           p_best         the smallest p_calibrated any slide could get. Where p_calibrated equals it, the light did as well as its rhythm allows,
                          and the test can't say more. Found before this run on v1's pairs: true of orders and the squeeze against capex downturns
           p_spells       X058's: random lights built from the light's own spells. Reported with its own q. No ruling rests on it
LEAVE-ONE-OUT  Every event is dropped in turn and the whole family's q recomputed. "Robust": q_calibrated at or below 0.10 every time.
CONTROLS   A "hot but safe" quarter: investment growth of 10% or more in it and in each of the three before, and no capex downturn in the 24 months
           after it. Quarters whose 24 months haven't passed aren't judged. Each light's share of months on, and new episodes a year, inside and outside.
AROUND IT  R003's 72 choice sets on the same family, p_calibrated: the share of them with q at or below 0.10. Reported, not chosen from.
FIRST FIGURES  For chip production, tech orders, H3 and a fully real-time H4, only how often first and today's figures disagree, on or off, at the
           same moment. Months whose window spans a change of index base (a step of over 25% between two months in first print over
           today's figure) are left out.

FOR A LATER TEST  R008 amendment 5 (24 Dec 2026): when a downturn is left out, the warnings that belong only to it aren't judged either, for the real
           light and the random ones alike; and a warning must come at least one month ahead. Not applied here: both were written after these
           results were seen.

    python3 src/history_v2.py            -> results/history_v2_*.csv   (a few minutes)
    python3 src/history_v2.py check      must-pass 2: on snapshot 20261202 with v1's series, v1's committed scores come back exactly
"""
from __future__ import annotations
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd

import history as h
import history_spell_test as st
from psy_v3 import benjamini_hochberg

IPE = "hist_invest_ipe.csv"
FIRST = {"NEWORDER": ["alfred_neworder.json"], "A34SNO": ["alfred_a34sno.json"], "CP": ["alfred_cp.json"], "IPG3344S": ["alfred_ipg3344s.json"],
         # before 24 Dec 2026 this file was called alfred_info_equipment.json; alfred_ipe.json held ALL equipment and is never read
         "Y034RC1Q027SBEA": ["alfred_y034_information_processing.json", "alfred_info_equipment.json"]}
RT_FROM = "1998-05"
COUPLED = {("capex_decel", "capex"), ("earnings_squeeze", "capex")}
V1 = ["orders_tech", "orders_core", "supplier_decel", "credit", "earnings_squeeze", "capex_decel", "any3"]
FAMILY = V1 + ["ebp_above_zero", "ebp_rise", "orders_core_rt"]
CHOICES = dict(lead=[12, 18, 24], false_window=[(12, 24), (6, 18)], gap=[3, 6, 9], capex_dating=["last month", "first month"], lag=[False, True])
BREAK_2001, BASE_STEP = ("2001-03", "2001-04"), 0.25


# ------------------------------------------------------------------ data
def first_prints(sid: str) -> pd.DataFrame | None:
    """index: the period; columns v (the first figure) and rel (the day it came out)"""
    for f in FIRST[sid]:
        p = os.path.join(h.DATA, f)
        if os.path.exists(p):
            o = pd.DataFrame(json.load(open(p))["observations"])
            d = pd.DataFrame(dict(v=pd.to_numeric(o.value, errors="coerce").values, rel=pd.to_datetime(o.realtime_start).values), index=pd.to_datetime(o.date.values))
            return d.dropna(subset=["v"]).sort_index()
    return None


def vintages(sid: str) -> pd.DataFrame | None:
    """every value with the days it stood for: columns date, v, a (from), b (to)"""
    p = os.path.join(h.DATA, f"alfred_vintages_{sid.lower()}.json")
    if not os.path.exists(p):
        return None
    o = pd.DataFrame(json.load(open(p))["observations"])
    far = pd.Timestamp("2200-01-01")
    end = pd.to_datetime(o.realtime_end.where(o.realtime_end < "2200", "2200-01-01"))
    return pd.DataFrame(dict(date=pd.to_datetime(o.date), v=pd.to_numeric(o.value, errors="coerce"), a=pd.to_datetime(o.realtime_start), b=end.fillna(far))).dropna(subset=["v"])


# ------------------------------------------------------------------ signals as known at a month's end
def below_year_ago(x: pd.Series) -> float:
    """the last three months' sum below the same three a year earlier; NaN unless the last 15 months are all there"""
    if len(x) < 15:
        return np.nan
    last = x.index[-1].to_period("M")
    need = pd.period_range(last - 14, last, freq="M")
    y = x.copy()
    y.index = y.index.to_period("M")
    y = y.reindex(need)
    return np.nan if y.isna().any() else float(y.iloc[-3:].sum() < y.iloc[:3].sum())


def squeeze(prof: pd.Series, ipe: pd.Series) -> float:
    """profits below a year earlier in their last quarter while investment is above a year earlier in that quarter"""
    q = prof.index[-1]
    old = q - pd.DateOffset(years=1)
    if any(t not in s.index for s, t in ((prof, old), (ipe, q), (ipe, old))):
        return np.nan
    return float(prof[q] < prof[old] and ipe[q] > ipe[old])


def slowdown(ipe: pd.Series) -> float:
    """H3: growth below half its highest of the previous eight quarters"""
    g = ipe.pct_change(4, fill_method=None).dropna()
    if len(g) < 9:
        return np.nan
    peak = g.iloc[-9:-1].max()
    return float(peak > 0 and g.iloc[-1] < peak / 2)


def chips(x: pd.Series) -> float:
    g = x.rolling(3).mean().pct_change(12, fill_method=None).dropna()
    if len(g) < 13:
        return np.nan
    peak = g.iloc[-13:-1].max()
    return float(peak > 0 and g.iloc[-1] < peak / 2)


def as_first_known(first: pd.DataFrame, rule, months: pd.DatetimeIndex) -> pd.Series:
    return pd.Series([rule(first.v[first.rel <= t]) if (first.rel <= t).any() else np.nan for t in months], index=months)


def same_moment_today(first: pd.DataFrame, today: pd.Series, rule, months: pd.DatetimeIndex) -> pd.Series:
    """today's figures, up to the last period that had been published at each month's end"""
    out = []
    for t in months:
        k = first.index[first.rel <= t]
        out.append(rule(today[(today.index <= k[-1]) & (today.index >= first.index[0])]) if len(k) else np.nan)
    return pd.Series(out, index=months)


def as_vintage(vin: pd.DataFrame, rule, months: pd.DatetimeIndex) -> pd.Series:
    out = []
    for t in months:
        x = vin[(vin.a <= t) & (vin.b >= t)].set_index("date").v.sort_index()
        out.append(rule(x[~x.index.duplicated(keep="last")]) if len(x) else np.nan)
    return pd.Series(out, index=months)


def premium() -> pd.Series:
    e = pd.read_csv(os.path.join(h.DATA, "hist_ebp.csv"), index_col=0, parse_dates=True).ebp
    e.index = h.month_end(e.index)
    return e


def build() -> tuple:
    """(signals, events, investment)"""
    h.FILES["ipe"] = IPE
    d = {k: h.load(k) for k in h.FILES}
    cut = lambda x: [e for e in x if e >= pd.Timestamp(h.START)]
    ev = {"capex": cut(h.capex_events(d["ipe"])), "supplier": cut(h.supplier_events(d["semis"])), "equity": cut(h.equity_events(d["nasdaq"]))}
    S = h.signals(d)
    e = premium()
    low = e.shift(1).rolling(12).min()
    S["ebp_above_zero"] = (e > 0).astype(float).reindex(S.index)
    S["ebp_rise"] = (e >= low + 0.5).astype(float).where(low.notna()).reindex(S.index)
    o, p = first_prints("NEWORDER"), first_prints("CP")
    S["orders_core_rt"] = as_first_known(o, below_year_ago, S.index)
    S["squeeze_half_rt"] = as_first_known(p, lambda x: squeeze(x, d["ipe"]), S.index)
    S["orders_core_same_months"] = S.orders_core.astype(float).where(S.orders_core_rt.notna())
    ref = pd.Series([o.index[o.rel <= t][-1].to_period("M") if (o.rel <= t).any() else pd.NaT for t in S.index], index=S.index)
    a, b = (pd.Period(x) for x in BREAK_2001)
    spans = ref.map(lambda r: r is not pd.NaT and (r - 14) <= a and r >= b)
    S["orders_core_rt_no_break"] = S.orders_core_rt.mask(spans.astype(bool))
    for sid, name, rule in (("NEWORDER", "orders_core_vintage", below_year_ago), ("CP", "squeeze_vintage", lambda x: squeeze(x, d["ipe"]))):
        v = vintages(sid)
        if v is not None:
            S[name] = as_vintage(v, rule, S.index)
    return S, ev, d


# ------------------------------------------------------------------ p values
def positions(s: pd.Series, events: list) -> tuple:
    per = s.index.to_period("M")
    pos = lambda t: (t.to_period("M") - per[0]).n
    return np.array([pos(t) for t in events], dtype=int), np.array([pos(t) for t in events if h.mshift(s.index.min(), h.LEAD_WINDOW) <= t <= s.index.max()], dtype=int)


def slide_skills(v: np.ndarray, ep: np.ndarray, ei: np.ndarray) -> np.ndarray:
    return np.array([h._fast_skill(np.roll(v, k), ep, ei)[0] for k in range(len(v))])


def calibrated(c: np.ndarray, away: int = 24) -> tuple:
    """(p_calibrated, p_best) from the skill at every slide; slide 0 is the real light (audit A038)"""
    L = len(c)
    c = np.where(np.isnan(c), -np.inf, c)
    order = np.sort(c)
    at_least = L - np.searchsorted(order, c - 1e-12, side="left")              # of all slides
    near = np.zeros(L, dtype=int)
    for j in range(-away, away):                                               # history.py compares slides 24 to L-25 only
        near += np.roll(c, -j) >= c - 1e-12
    n = L - 2 * away
    p = (at_least - near + 1) / (n + 1)
    return float(np.mean(p <= p[0] + 1e-12)), float(np.mean(p <= p.min() + 1e-12))


def pair(s: pd.Series, events: list, lights: list | None = None, n_null: int = 2000, published: bool = True) -> dict | None:
    s = s.dropna()
    if len(s) < 72:
        return None
    if len(s) != (s.index[-1].to_period("M") - s.index[0].to_period("M")).n + 1:      # blanked months: a history with a hole can't be slid
        r = h.score(s, events)
        return dict(skill=h.skill(r), p_calibrated=np.nan, p_best=np.nan) if r["n_events"] else None
    ep, ei = positions(s, events)
    if not len(ei):
        return None
    v = (s.values.astype(float) == 1).astype(int)
    c = slide_skills(v, ep, ei)
    if np.isnan(c[0]):
        return None
    p, best = calibrated(c)
    out = dict(skill=float(c[0]), p_calibrated=p, p_best=best)
    if published:
        out["p_published"] = h.null_test(s, events, n_null)["p_skill"]
    if lights is not None:
        z = np.array([h._fast_skill(q, ep, ei)[0] for q in lights])
        out["p_spells"] = float((np.sum(np.where(np.isnan(z), -np.inf, z) >= c[0] - 1e-12) + 1) / (len(z) + 1))
    return out


def add_q(t: pd.DataFrame, cols=("p_published", "p_calibrated", "p_spells")) -> pd.DataFrame:
    t = t.copy()
    for c in cols:
        if c in t and t[c].notna().all():
            b = benjamini_hochberg(dict(enumerate(t[c].values)))
            t["q_" + c[2:]] = [b[i][1] for i in range(len(t))]
    return t


# ------------------------------------------------------------------ the tables
def scores(S: pd.DataFrame, ev: dict, n: int = 4000, seed: int = 59) -> pd.DataFrame:
    rng, rows = np.random.default_rng(seed), []
    for name in S.columns:
        x = S[name].dropna()
        v = (x.values.astype(float) == 1).astype(int)
        lights = [st.random_light(v, rng) for _ in range(n)]
        for et, events in ev.items():
            group = "family" if name in FAMILY and (name, et) not in COUPLED else "not a test" if (name, et) in COUPLED or name in ("squeeze_half_rt", "squeeze_vintage") else "comparison"
            r, r2 = pair(S[name], events, lights), h.score(S[name], events)
            if r:
                rows.append(dict(group=group, signal=name, event=et, sample=r2["sample"], n_events=r2["n_events"], hits=r2["hits"], median_lead=r2["median_lead"],
                                 false_alarms=r2["false_alarms"], episodes=r2["episodes"], time_on=r2["time_on"], **r, leads=r2["leads"], missed=r2["missed_events"], false_dates=r2["false_dates"]))
    t = pd.DataFrame(rows)
    fam = add_q(t[t.group == "family"])
    return pd.concat([fam, t[t.group != "family"]], ignore_index=True)


def leave_one_out(S: pd.DataFrame, ev: dict, base: pd.DataFrame) -> pd.DataFrame:
    fam = base[base.group == "family"].set_index(["signal", "event"])
    runs = []
    for et, events in ev.items():
        for gone in events:
            p = fam.p_calibrated.copy()
            for name in FAMILY:
                if (name, et) in p.index:
                    r = pair(S[name], [e for e in events if e != gone], published=False)
                    p[(name, et)] = r["p_calibrated"] if r else 1.0
            b = benjamini_hochberg(dict(enumerate(p.values)))
            runs += [dict(signal=k[0], event=k[1], dropped=f"{et} {gone:%Y-%m}", p_calibrated=p[k], q_calibrated=b[i][1]) for i, k in enumerate(p.index)]
    r = pd.DataFrame(runs)
    g = r.groupby(["signal", "event"], sort=False).q_calibrated
    out = pd.DataFrame(dict(q_all=fam.q_calibrated, q_worst=g.max(), q_best=g.min(), runs=g.size())).reset_index()
    out["verdict"] = np.where((out.q_all <= .10) & (out.q_worst <= .10), "robust", np.where(out.q_all <= .10, "borderline", "no skill shown"))
    return out


def hot_but_safe(ipe: pd.Series, capex: list) -> pd.Series:
    """1 in a hot-but-safe quarter's months, 0 in other judged months; missing where the next 24 months haven't passed"""
    g = ipe.pct_change(4, fill_method=None)
    hot = (g >= .10).rolling(4).sum() == 4
    q = h.to_monthly_q(pd.Series(0.0, index=ipe.index))
    last = q.index[-1]
    out = {}
    for t, is_hot in zip(q.index, hot.values):
        if h.mshift(t, 24) > last:
            continue
        safe = not any(t < e <= h.mshift(t, 24) for e in capex)
        for k in (-2, -1, 0):
            out[h.mshift(t, k)] = float(is_hot and safe)
    return pd.Series(out).sort_index()


def controls(S: pd.DataFrame, ipe: pd.Series, capex: list) -> pd.DataFrame:
    z = hot_but_safe(ipe, capex)
    rows = []
    for name in S.columns:
        x = S[name].dropna().astype(float)
        starts = pd.Series(0.0, index=x.index)
        starts[h.first_after_run(x == 1, h.GAP)] = 1.0
        w = z.reindex(x.index).dropna()
        x, starts = x[w.index], starts[w.index]
        i, o = w == 1, w == 0
        if i.any() and o.any():
            rows.append(dict(signal=name, months_safe=int(i.sum()), on_safe=float(x[i].mean()), on_other=float(x[o].mean()), episodes_a_year_safe=float(starts[i].mean() * 12), episodes_a_year_other=float(starts[o].mean() * 12)))
    return pd.DataFrame(rows)


def base_changes(first: pd.DataFrame, today: pd.Series) -> list:
    step = (first.v / today.reindex(first.index)).pct_change(fill_method=None)
    return list(step.index[step.abs() > BASE_STEP])


def first_against_today(S: pd.DataFrame, d: dict) -> pd.DataFrame:
    p, y = first_prints("CP"), first_prints("Y034RC1Q027SBEA")
    jobs = [("orders_core (H1)", first_prints("NEWORDER"), d["orders_core"], below_year_ago, 15), ("orders_tech", first_prints("A34SNO"), d["orders_tech"], below_year_ago, 15),
            ("supplier_decel", first_prints("IPG3344S"), d["semis"], chips, 27), ("capex_decel (H3)", y, d["ipe"], slowdown, 39)]
    rows = []
    def add(name, a, b, left):
        k = a.notna() & b.notna()
        rows.append(dict(signal=name, first_month=f"{a.index[k][0]:%Y-%m}" if k.any() else "", months=int(k.sum()), disagree=float((a[k] != b[k]).mean()) if k.any() else np.nan,
                         on_first=float(a[k].mean()) if k.any() else np.nan, on_today=float(b[k].mean()) if k.any() else np.nan, months_left_out=left))
    for name, f, today, rule, span in jobs:
        a, b = as_first_known(f, rule, S.index), same_moment_today(f, today, rule, S.index)
        bad = pd.Series(False, index=S.index)
        for c in base_changes(f, today):
            ref = pd.Series([f.index[f.rel <= t][-1] if (f.rel <= t).any() else pd.NaT for t in S.index], index=S.index)
            bad |= (ref >= c) & (ref < c + pd.DateOffset(months=span - 1))
        left = int((bad & a.notna()).sum())
        add(name, a.mask(bad), b.mask(bad), left)
    half = S.squeeze_half_rt
    add("profit squeeze, profits first (H4 half)", half, same_moment_today(p, d["profits"], lambda x: squeeze(x, d["ipe"]), S.index), 0)
    def full(t):
        a, b = p.v[p.rel <= t], y.v[y.rel <= t]
        return squeeze(a, b) if len(a) and len(b) else np.nan
    a = pd.Series([full(t) for t in S.index], index=S.index)
    add("profit squeeze, all first (H4)", a, same_moment_today(p, d["profits"], lambda x: squeeze(x, d["ipe"]), S.index).where(a.notna()), 0)
    return pd.DataFrame(rows)


def as_it_stood(S: pd.DataFrame, ev: dict, n: int = 4000, seed: int = 61) -> pd.DataFrame:
    """Orders and the squeeze against capex downturns on three kinds of data, with the worst p by random spells when one downturn is dropped. The rows on
    all vintages were named before the run; this side-by-side table was added after it (23 Dec 2026)."""
    rows, rng = [], np.random.default_rng(seed)
    for light, kinds in (("orders (H1)", ("orders_core", "orders_core_rt", "orders_core_vintage")), ("profit squeeze (H4)", ("earnings_squeeze", "squeeze_half_rt", "squeeze_vintage"))):
        for name, data in zip(kinds, ("today's figures", "first prints against first prints", "every figure as it stood that day")):
            if name not in S:
                continue
            x = S[name].dropna()
            v = (x.values.astype(float) == 1).astype(int)
            L = [st.random_light(v, rng) for _ in range(n)]
            r = h.score(S[name], ev["capex"])
            leads = [int(z.split()[1][:-1]) for z in r["leads"].split("; ")] if r["leads"] else []
            drop = [pair(S[name], [e for e in ev["capex"] if e != g], L, published=False)["p_spells"] for g in ev["capex"]]
            rows.append(dict(light=light, data=data, n_events=r["n_events"], hits=r["hits"], hits_a_month_or_more_ahead=sum(k >= 1 for k in leads), false_alarms=r["false_alarms"], episodes=r["episodes"],
                             open_since=r["open_episodes"], p_spells=pair(S[name], ev["capex"], L, published=False)["p_spells"], p_worst_without_one=max(drop), leads=r["leads"]))
    return pd.DataFrame(rows)


LAG = {"orders_tech": 1, "orders_core": 1, "supplier_decel": 1, "capex_decel": 1, "earnings_squeeze": 2, "ebp_above_zero": 1, "ebp_rise": 1}


def around(S: pd.DataFrame, ev: dict) -> pd.DataFrame:
    keep = (h.LEAD_WINDOW, h.FALSE_BACK, h.FALSE_FWD, h.GAP)
    runs = []
    try:
        for lead, (back, fwd), gap, dating, lag in itertools.product(*CHOICES.values()):
            h.LEAD_WINDOW, h.FALSE_BACK, h.FALSE_FWD, h.GAP = lead, back, fwd, gap
            T = S[FAMILY].copy()
            if lag:
                for c, k in LAG.items():
                    T[c] = T[c].shift(k)
                on = T[V1[:-1]].astype(float)
                T["any3"] = (on.sum(axis=1) >= 3).where(on.notna().sum(axis=1) >= 3)
            E = dict(ev)
            if dating == "first month":
                E["capex"] = [h.mshift(e, -2) for e in ev["capex"]]
            rows = []
            for name in FAMILY:
                for et, events in E.items():
                    if (name, et) not in COUPLED:
                        r = pair(T[name], events, published=False)
                        rows.append(dict(signal=name, event=et, skill=r["skill"] if r else np.nan, p_calibrated=r["p_calibrated"] if r else 1.0))
            runs.append(add_q(pd.DataFrame(rows), ("p_calibrated",)))
    finally:
        h.LEAD_WINDOW, h.FALSE_BACK, h.FALSE_FWD, h.GAP = keep
    a = pd.concat(runs)
    g = a.groupby(["signal", "event"], sort=False)
    return pd.DataFrame(dict(specs=g.size(), skill_median=g.skill.median(), p_median=g.p_calibrated.median(), q_median=g.q_calibrated.median(), q_min=g.q_calibrated.min(),
                             share_q_010=g.q_calibrated.apply(lambda q: float((q <= .10).mean())))).reset_index()


def check_v1() -> bool:
    """must-pass 2"""
    old = h.DATA, h.FILES["ipe"]
    h.DATA, h.FILES["ipe"] = os.path.join("data", "snapshots", "20261202"), "hist_invest_info_equipment.csv"
    try:
        R = h.run()[0].reset_index(drop=True)
    finally:
        h.DATA, h.FILES["ipe"] = old
    W = pd.read_csv("results/history_scores.csv")
    both = [c for c in W.columns if c in R.columns]
    num = [c for c in both if pd.api.types.is_numeric_dtype(W[c])]
    txt = [c for c in both if c not in num]
    ok = len(R) == len(W) and np.allclose(R[num].astype(float), W[num].astype(float), atol=6e-4, equal_nan=True) and (R[txt].fillna("").astype(str).values == W[txt].fillna("").astype(str).values).all()
    print(f"must-pass 2, v1's scores on snapshot 20261202: {'identical' if ok else 'DIFFERENT'} ({len(W)} pairs, {len(both)} columns)")
    return ok


def main() -> None:
    if not check_v1():
        raise SystemExit(1)
    if "check" in sys.argv[1:]:
        return
    S, ev, d = build()
    x = S.orders_core_rt.dropna()
    print(f"real-time orders from {x.index[0]:%Y-%m} (rule: {RT_FROM}); real-time profits from {S.squeeze_half_rt.dropna().index[0]:%Y-%m}; events: " + "; ".join(f"{k} {', '.join(f'{e:%Y-%m}' for e in v)}" for k, v in ev.items()))
    save = lambda t, n: t.to_csv(f"results/history_v2_{n}.csv", index=False, float_format="%.4f")
    t = scores(S, ev); save(t, "scores")
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(t.drop(columns=["leads", "missed", "false_dates", "sample"]).round(3).to_string(index=False))
    l = leave_one_out(S, ev, t); save(l, "leave_one_out"); print("\nleave one downturn out\n" + l.round(3).to_string(index=False))
    c = controls(S, d["ipe"], ev["capex"]); save(c, "controls"); print("\nhot but safe\n" + c.round(3).to_string(index=False))
    f = first_against_today(S, d); save(f, "first_figures"); print("\nfirst figures against today's\n" + f.round(3).to_string(index=False))
    w = as_it_stood(S, ev); save(w, "as_it_stood"); print("\nthree kinds of data\n" + w.round(4).to_string(index=False))
    a = around(S, ev); save(a, "choices"); print("\n72 choice sets\n" + a.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
