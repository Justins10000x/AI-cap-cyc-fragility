"""
funders.py -- R020, funders of last resort: who writes the cheques that keep the loop funded, and is
that changing? Built to audit/r020_acceptance.md; departures in experiments/log.csv X036.

Inputs (point in time: a report enters on its public date; corrections are new rows naming the old):
    reported/funding_events.csv   one row per report of a funding event of $1B or more into a node
    reported/investor_types.csv   every investor typed before its round is counted, with the reason
Reports become events. Reports sharing an event_key (stated tranches) are one event. A report without
one joins the previous report on the same node and instrument if within 60 days.
  headline       the largest amount reported, headlines and proposals included
  net            the largest committed amount (committed, executed, wired or cumulative) minus any
                 stated contingent part: what measure (a) counts. A headline alone commits nothing.
  executed       the largest executed amount (executed, wired, cumulative, or committed with a close
                 date) minus the stated contingent part; zero until there is evidence
  announced_only headline minus executed: what measure (c) counts as not executed
Investor types, in order: sovereign, loop (R005/R007 nodes), backer (SoftBank Group), financial, public.
Allocation when amounts are unknown: known amounts stand. Of the remainder, the leads without a known
amount share 50% equally and the other investors 50% equally. The variant splits the remainder equally
among all unknown investors.

Measures, rolling 6 months:
  (a) sovereign + loop + backer share of new equity (net) into labs and neoclouds
  (b) share of priced equity rounds at a lower post-money than the node's previous primary priced round
  (c) share of announced amounts not executed, for events announced 6-12 months earlier
The 2024-26 backfill describes the baseline only; it is labelled reconstructed and never enters a
light. No live measure (from 9 Dec 2026) is computed until the light is registered (REGISTERED_ON).

    python src/funders.py            # events and the backfill description -> results/funders_*.csv
"""
from __future__ import annotations
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVENTS = os.path.join("reported", "funding_events.csv")
TYPES = os.path.join("reported", "investor_types.csv")
TYPE_ORDER = ("sovereign", "loop", "backer", "financial", "public")
OUTSIDE_RETREAT = ("sovereign", "loop", "backer")          # measure (a)'s numerator
LABS = {"openai", "anthropic", "xai", "mistral", "ssi", "thinking_machines"}
NEOCLOUDS = {"coreweave", "nebius", "lambda", "crusoe", "fluidstack", "nscale", "together"}
EQUITY = {"equity", "convertible", "spv_equity"}
INSTRUMENTS = EQUITY | {"debt", "vendor_financing", "credit_support", "prepayment"}
MERGE_DAYS = 60
LIVE_FROM = "2026-12-09"
REGISTERED_ON = None          # set when the R020 light is registered in WATCHLIST, before any live measure
SOURCE_RANK = {"filing": 0, "company": 1, "secondary": 2}
# FRED daily rates (must-pass 4): file, and whether it is USD per unit (True) or units per USD (False)
FX = {"EUR": ("fx_usd_per_eur.csv", True), "GBP": ("fx_usd_per_gbp.csv", True), "JPY": ("fx_jpy_per_usd.csv", False)}
DATA = os.environ.get("DATA_DIR", os.path.join(ROOT, "data"))


def usd_rate(currency: str, day: str, data_dir: str = DATA) -> float:
    """USD per unit of currency on day, or the last FRED value before it (weekends, holidays)."""
    if currency == "USD":
        return 1.0
    if currency not in FX:
        raise ValueError(f"no FRED series for {currency}")
    f, per_unit = FX[currency]
    d = pd.read_csv(os.path.join(data_dir, f))
    d.columns = ["date", "rate"]
    d = d[pd.to_numeric(d.rate, errors="coerce").notna()]
    d = d[d.date <= day]
    if not len(d):
        raise ValueError(f"no {currency} rate on or before {day}")
    r = float(d.rate.iloc[-1])
    return r if per_unit else 1 / r


def _split(s) -> list:
    return [x.strip() for x in str(s or "").split(";") if x.strip() and x.strip() != "nan"]


def _alloc(s) -> dict:
    return {k.strip(): float(v) for k, v in (x.split("=") for x in _split(s))}


def load(root: str = ROOT) -> tuple:
    r = pd.read_csv(os.path.join(root, EVENTS), dtype=str, keep_default_na=False)
    t = pd.read_csv(os.path.join(root, TYPES), dtype=str, keep_default_na=False)
    return r, dict(zip(t.investor, t.type))


def check(reports: pd.DataFrame, types: dict) -> list:
    errs = []
    for _, r in reports.iterrows():
        w = f"{EVENTS} {r.report_id}"
        if r.instrument not in INSTRUMENTS:
            errs.append(f"{w}: instrument {r.instrument!r} not in {sorted(INSTRUMENTS)}")
        if r.source_type not in SOURCE_RANK:
            errs.append(f"{w}: source_type must be filing, company or secondary")
        for inv in set(_split(r.investors)) | set(_split(r.lead)) | set(_alloc(r.allocations)):
            if inv not in types:
                errs.append(f"{w}: investor {inv!r} is not typed in {TYPES}")
    errs += [f"{TYPES}: {k} has type {v!r}" for k, v in types.items() if v not in TYPE_ORDER]
    if reports.report_id.duplicated().any():
        errs.append(f"{EVENTS}: duplicate report_id")
    return errs


def events(reports: pd.DataFrame, as_of: str | None = None) -> pd.DataFrame:
    """Reports public by as_of, merged into events."""
    r = reports.copy()
    if as_of:
        r = r[r.public_date <= as_of]
    r = r.assign(_d=pd.to_datetime(r.public_date)).sort_values(["node", "instrument", "_d"])
    first = r.groupby(r.event_key.where(r.event_key != "", r.report_id)).public_date.transform("min")
    r["amount"] = [float(a) * usd_rate(c, d) for a, c, d in zip(r.amount, r.currency, first)]   # announcement-date rate
    r["announced_only"] = [str(float(a) * usd_rate(c, d)) if a else "" for a, c, d in zip(r.announced_only, r.currency, first)]
    key, last = [], {}
    for _, x in r.iterrows():
        k = x.event_key or None
        if k is None:
            prev = last.get((x.node, x.instrument))
            k = prev[0] if prev is not None and (x._d - prev[1]).days <= MERGE_DAYS else x.report_id
        last[(x.node, x.instrument)] = (k, x._d)
        key.append(k)
    r["event"] = key
    out = []
    for k, g in r.groupby("event", sort=False):
        g = g.sort_values("_d")
        amt = g.amount.astype(float)
        executed_rows = g[(g.amount_kind.isin(["executed", "wired", "cumulative"])) |
                          ((g.amount_kind == "committed") & (g.closed_date != ""))]
        committed_rows = g[g.amount_kind.isin(["committed", "executed", "wired", "cumulative"])]
        headline = float(amt.max())
        stated = max([float(a) for a in g.announced_only if a] or [0.0])
        committed = float(committed_rows.amount.astype(float).max()) if len(committed_rows) else 0.0
        executed = max(float(executed_rows.amount.astype(float).max()) - stated, 0.0) if len(executed_rows) else 0.0
        net = max(committed - stated, 0.0)
        announced_only = headline - executed
        last_alloc = [a for a in g.allocations if a]
        nonempty = lambda c: next((v for v in reversed(list(g[c])) if v), "")
        out.append(dict(
            event=k, node=g.node.iloc[0], instrument=g.instrument.iloc[0], first_public=g.public_date.iloc[0],
            last_public=g.public_date.iloc[-1], closed=nonempty("closed_date"), currency=g.currency.iloc[0],
            headline=headline, net=net, executed=executed, announced_only=announced_only,
            pre_money=nonempty("pre_money_bn"), post_money=nonempty("post_money_bn"),
            prior_post=nonempty("prior_post_money_bn"), lead=";".join(dict.fromkeys(l for x in g.lead for l in _split(x))),
            investors=";".join(dict.fromkeys(i for x in g.investors for i in _split(x))),
            allocations=last_alloc[-1] if last_alloc else "", reports=";".join(g.report_id),
            best_source=min(g.source_type, key=lambda s: SOURCE_RANK.get(s, 9))))
    cols = ["event", "node", "instrument", "first_public", "last_public", "closed", "currency", "headline",
            "net", "executed", "announced_only", "pre_money", "post_money", "prior_post", "lead", "investors",
            "allocations", "reports", "best_source"]
    return pd.DataFrame(out, columns=cols)


def allocate(ev: dict, mode: str = "lead50") -> dict:
    """Net amount by investor. Known amounts stand; the remainder goes by the fixed rule."""
    known = _alloc(ev["allocations"])
    unknown = [i for i in _split(ev["investors"]) if i not in known]
    rest = ev["net"] - sum(known.values())
    out = dict(known)
    if rest <= 1e-9 or not unknown:
        return out
    leads = [i for i in unknown if i in _split(ev["lead"])]
    others = [i for i in unknown if i not in leads]
    if mode == "equal" or not leads or not others:
        for i in unknown:
            out[i] = out.get(i, 0) + rest / len(unknown)
    else:
        for i in leads:
            out[i] = rest * 0.5 / len(leads)
        for i in others:
            out[i] = rest * 0.5 / len(others)
    return out


def by_type(ev: dict, types: dict, mode: str = "lead50") -> dict:
    out = {t: 0.0 for t in TYPE_ORDER}
    for inv, a in allocate(ev, mode).items():
        out[types[inv]] += a
    return out


def measures(reports: pd.DataFrame, types: dict, t: str, mode: str = "lead50", filed_only: bool = False) -> dict:
    """The three measures at date t, from reports public by t."""
    E = events(reports, t)
    if filed_only:
        E = E[E.best_source.isin(["filing", "company"])]
    d = pd.Timestamp(t)
    lo6 = (d - pd.DateOffset(months=6)).strftime("%Y-%m-%d")
    lo12 = (d - pd.DateOffset(months=12)).strftime("%Y-%m-%d")
    win = E[(E.first_public > lo6) & (E.first_public <= t)]
    eq = win[win.instrument.isin(EQUITY) & win.node.isin(LABS | NEOCLOUDS)]
    tot = {k: 0.0 for k in TYPE_ORDER}
    for _, e in eq.iterrows():
        for k, v in by_type(e.to_dict(), types, mode).items():
            tot[k] += v
    s = sum(tot.values())
    a = sum(tot[k] for k in OUTSIDE_RETREAT) / s if s else float("nan")
    priced = eq[(eq.post_money != "") | (eq.pre_money != "")]
    post = lambda e: float(e.post_money) if e.post_money else float(e.pre_money) + e.headline
    down = [post(e) < float(e.prior_post) for _, e in priced.iterrows() if e.prior_post]
    b = sum(down) / len(down) if down else float("nan")
    old = E[(E.first_public > lo12) & (E.first_public <= lo6)]
    c = old.announced_only.sum() / old.headline.sum() if len(old) and old.headline.sum() else float("nan")
    return dict(date=t, a_outside_share=a, a_equity_bn=s, b_down_share=b, b_rounds=len(down), c_not_executed=c,
                c_events=len(old), mode=mode, filed_only=filed_only)


def backfill(reports: pd.DataFrame, types: dict, end: str = "2026-11-30") -> pd.DataFrame:
    rows = []
    for d in pd.date_range("2024-01-31", end, freq="ME"):
        for mode in ("lead50", "equal"):
            rows.append(measures(reports, types, d.strftime("%Y-%m-%d"), mode))
        rows.append(measures(reports, types, d.strftime("%Y-%m-%d"), "lead50", filed_only=True))
    R = pd.DataFrame(rows)
    R["label"] = "reconstructed after the fact: baseline description only, never a light's status"
    return R


def live(reports: pd.DataFrame, types: dict, t: str) -> dict:
    if REGISTERED_ON is None:
        raise RuntimeError("R020's light is not registered: no live measure is computed (r020_acceptance item 7)")
    return measures(reports, types, t)


if __name__ == "__main__":
    reports, types = load()
    errs = check(reports, types)
    if errs:
        raise SystemExit("\n".join(errs))
    E = events(reports)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    E.to_csv(os.path.join(ROOT, "results", "funders_events.csv"), index=False)
    B = backfill(reports, types)
    B.to_csv(os.path.join(ROOT, "results", "funders_backfill.csv"), index=False)
    pd.set_option("display.width", 220)
    print(E[["event", "node", "instrument", "first_public", "headline", "net", "executed", "announced_only", "best_source"]].to_string(index=False))
    print(f"\n{len(E)} events from {len(reports)} reports; backfill is a description only (live measures wait for registration)")
