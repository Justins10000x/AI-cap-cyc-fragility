"""
expectations.py -- R025: what growth do current prices need, and how unusual is that since 2015?
Built to audit/r024_r029_proposals.md (R025). Same model as the audit's prototype (audit/a025_implied_growth.py),
with tags chosen per company and a point-in-time history.

    EV     = price x diluted shares + debt - cash and short-term securities
    NOPAT  = trailing-4-quarter operating income x (1 - 18%)
    10 years of growth g, reinvesting g / RONIC of NOPAT; 3% after that, new capital earning r
    Central r 9%, RONIC 20%. Grid r 8/9/10% x RONIC 15/20/25%, always reported beside the central case.

Measures:
  implied_g      the 10-year growth in operating profit that makes PV = EV. It can't exceed RONIC, so
  ev_over_max    EV over the largest value the model can give (g -> RONIC) is reported with it;
  years_15       years of 15% growth before the 3% terminal that the price needs. No ceiling: the main measure.
Variants: with lease liabilities; and net of stakes in other companies at carrying value, whose income isn't
in operating profit (Amazon's and Alphabet's are mostly AI labs and SpaceX; Microsoft carries its OpenAI
stake by the equity method, far below any market value, so its variant removes too little).
CONFLICT: Anthropic, which makes the chats that built and check this, is among those stakes.

History: each quarter end from 2015 Q1 uses only filings public by that date, as first reported, in today's
share units. The price files are dividend-adjusted, so the adjustment is undone from cash dividends paid
(undo_dividends). check_float compares the result with the public float each 10-K states.

Limits: the main tables use one discount rate throughout, and the comparison with history depends on it:
valuing the history about 1.2 points lower makes today ordinary (audit A021; rate_sensitivity). So no claim
that prices need less or more growth than usual rests on them. The tax rate is constant too (35% before 2018). Operating income near zero (Amazon to 2017,
CoreWeave) makes every measure extreme or undefined. The seven are survivors of the boom.
A statement about expectations, not a forecast or a valuation call. Not investment advice.

    python src/expectations.py     # -> results/expectations.csv, results/expectations_history.csv
"""
from __future__ import annotations
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import circular_funding as cf   # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA_DIR", os.path.join(ROOT, "data"))
TAX, G_TERM, YEARS = 0.18, 0.03, 10
R, RONIC = 0.09, 0.20
PREMIUM = 0.05                         # X040: added to the 10-year Treasury yield; fixed before the yields were read
GRID = [(r, k) for r in (0.08, 0.09, 0.10) for k in (0.15, 0.20, 0.25)]
FIVE = ["msft", "googl", "amzn", "meta", "orcl"]
COS = FIVE + ["nvda", "crwv"]
LABEL = {"msft": "Microsoft", "googl": "Alphabet", "amzn": "Amazon", "meta": "Meta", "orcl": "Oracle", "nvda": "Nvidia", "crwv": "CoreWeave"}
SPLITS = {"googl": [("2022-07-18", 20)], "amzn": [("2022-06-06", 20)], "nvda": [("2021-07-20", 4), ("2024-06-10", 10)]}
# Each entry is a sum of parts; a part is a list of alternative tags, the first with a value at the balance
# date wins, and a part with none counts as zero.
LTD = "LongTermDebt"
DEBT = {"msft": [[LTD], ["CommercialPaper", "ShortTermBorrowings"]],
        "googl": [["LongTermDebtNoncurrent", LTD], ["LongTermDebtCurrent", "DebtCurrent"], ["CommercialPaper"]],
        "amzn": [[LTD], ["ShortTermBorrowings"]],
        "meta": [["LongTermDebtNoncurrent"], ["LongTermDebtCurrent"]],
        "orcl": [["LongTermNotesAndLoans", "LongTermNotesPayable"], ["NotesPayableCurrent", "DebtCurrent"]],
        "nvda": [[LTD, "LongTermDebtNoncurrent"], ["CommercialPaper"]],
        "crwv": [["DebtInstrumentCarryingAmount"]]}
CASH0 = ["CashAndCashEquivalentsAtCarryingValue"]
AFS, AFS_D = "AvailableForSaleSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent"
CASH = {"msft": [CASH0, ["ShortTermInvestments", AFS]], "googl": [CASH0, ["MarketableSecuritiesCurrent", AFS]],
        "amzn": [CASH0, ["MarketableSecuritiesCurrent"]], "meta": [CASH0, ["MarketableSecuritiesCurrent", AFS_D]],
        "orcl": [CASH0, [AFS_D, AFS]], "nvda": [CASH0, ["MarketableSecuritiesCurrent", "DebtSecuritiesCurrent"]],
        "crwv": [CASH0, ["MarketableSecuritiesCurrent"]]}
PRIVATE = "EquitySecuritiesWithoutReadilyDeterminableFairValueAmount"
STAKES = {"msft": [["LongTermInvestments"]], "googl": [[PRIVATE]], "amzn": [[PRIVATE]], "meta": [[PRIVATE], ["EquityMethodInvestments"]],
          "orcl": [[PRIVATE]], "nvda": [[PRIVATE], ["EquitySecuritiesFvNi"]], "crwv": [[PRIVATE]]}
LEASES = {co: [["OperatingLeaseLiability"], ["FinanceLeaseLiability"]] for co in COS}
LEASES["meta"] = [["OperatingLeaseLiabilityNoncurrent"], ["OperatingLeaseLiabilityCurrent"]]    # totals stop at Dec 2025
DIVIDENDS = ["PaymentsOfDividendsCommonStock", "PaymentsOfDividends", "PaymentsOfOrdinaryDividends"]


# ---------------------------------------------------------------- the model
def pv(g: float, nopat: float, r: float = R, ronic: float = RONIC, years: int = YEARS) -> float:
    """Value of NOPAT growing at g for `years`, then G_TERM with new capital earning r."""
    t = np.arange(1, years + 1)
    n = nopat * (1 + g) ** t
    last = nopat * (1 + g) ** years
    return float((n * (1 - g / ronic) / (1 + r) ** t).sum() + last * (1 + G_TERM) * (1 - G_TERM / r) / (r - G_TERM) / (1 + r) ** years)


def implied_g(ev: float, nopat: float, r: float = R, ronic: float = RONIC) -> float:
    """g with PV = EV; +inf if even g = RONIC is not enough; nan if NOPAT <= 0."""
    if not nopat > 0:
        return float("nan")
    lo, hi = -0.5, ronic
    if ev >= pv(hi, nopat, r, ronic):
        return float("inf")
    if ev <= pv(lo, nopat, r, ronic):
        return float("-inf")
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pv(mid, nopat, r, ronic) < ev else (lo, mid)
    return (lo + hi) / 2


def years_15(ev: float, nopat: float, g: float = 0.15, r: float = R) -> float:
    """Years of growth at g (interpolated) before the terminal that EV needs; inf past 60."""
    if not nopat > 0:
        return float("nan")
    v = [pv(g, nopat, r, years=n) for n in range(61)]
    if ev <= v[0]:
        return 0.0
    return float(np.interp(ev, v, range(61))) if ev <= v[-1] else float("inf")


def measures(ev: float, nopat: float) -> dict:
    return dict(implied_g=implied_g(ev, nopat), ev_over_max=ev / pv(RONIC, nopat) if nopat > 0 else float("nan"), years_15=years_15(ev, nopat))


# ---------------------------------------------------------------- point-in-time inputs
def as_of(facts: dict, t: pd.Timestamp) -> dict:
    """The facts public by date t."""
    day = t.strftime("%Y-%m-%d")
    out = {}
    for tag, v in facts.items():
        units = {u: [x for x in xs if x["filed"] <= day] for u, xs in v["units"].items()}
        units = {u: xs for u, xs in units.items() if xs}
        if units:
            out[tag] = {"units": units}
    return out


def needed(facts: dict) -> dict:
    tags = {"OperatingIncomeLoss", "WeightedAverageNumberOfDilutedSharesOutstanding", "CommonStockSharesOutstanding", *DIVIDENDS}
    for spec in (DEBT, CASH, STAKES, LEASES):
        for parts in spec.values():
            tags |= {t for p in parts for t in p}
    return {t: facts[t] for t in tags if t in facts}


def amount(facts: dict, parts: list, end: pd.Timestamp, max_age: int = 0) -> tuple:
    """(sum in USD, tags used). Each part takes its newest value at the balance date or up to max_age days
    before it; between tags of the same date, the first listed."""
    tot, used = 0.0, []
    for alternatives in parts:
        best = None
        for tag in alternatives:
            s = cf.instant(facts, tag) if tag in facts else pd.Series(dtype=float)
            s = s[(s.index <= end) & (s.index >= end - pd.Timedelta(days=max_age))] if len(s) else s
            if len(s) and (best is None or s.index[-1] > best[0]):
                best = (s.index[-1], float(s.iloc[-1]), tag)
        if best:
            tot += best[1]
            used.append(best[2])
    return tot, used


def split_factor(co: str, filed: str) -> float:
    """Multiply a share count filed on `filed` by this to get today's units."""
    return float(np.prod([k for d, k in SPLITS.get(co, []) if filed < d]))


def shares(facts: dict, co: str) -> tuple:
    """(diluted shares in today's units, period end) from the newest quarter or year public; share count
    outstanding where no diluted figure is tagged (Alphabet before 2023)."""
    best = None
    for tag in ("WeightedAverageNumberOfDilutedSharesOutstanding", "CommonStockSharesOutstanding"):
        xs = facts.get(tag, {}).get("units", {}).get("shares", [])
        rows = []
        for x in xs:
            days = (pd.Timestamp(x["end"]) - pd.Timestamp(x["start"])).days if "start" in x else 90
            if 80 <= days <= 100 or 350 <= days <= 380:
                rows.append((x["end"], days < 101, [-ord(c) for c in x["filed"]], x))       # newest end, quarter first, first filed
        if rows:
            x = max(rows, key=lambda r: r[:3])[3]
            if best is None or pd.Timestamp(x["end"]) > best[1] + pd.Timedelta(days=100):
                best = (x["val"] * split_factor(co, x["filed"]), pd.Timestamp(x["end"]))
    return best if best else (float("nan"), None)


def last_session(co: str, data: str = DATA, created_utc: str | None = None) -> pd.Series:
    """Adjusted closes, without a final row still trading when the snapshot was taken (the US session
    ends at 21:00 UTC in winter)."""
    d = pd.read_csv(os.path.join(data, f"{co}_us_d.csv"))
    s = pd.Series(d.Close.values, index=pd.to_datetime(d.Date))
    if created_utc and str(s.index[-1].date()) == created_utc[:10] and int(created_utc[11:13]) < 21:
        s = s.iloc[:-1]
    return s


def undo_dividends(adj: pd.Series, dividends: pd.Series, share_count) -> pd.Series:
    """Closes without the dividend adjustment. An adjusted close is the raw close times the product, over
    later dividends, of (1 - dividend / price). Walking back from the last date, each quarter's cash
    dividend per share (cash paid / shares, at the quarter's end) is removed in turn."""
    f, factor = 1.0, pd.Series(1.0, index=adj.index)
    for q, cash in dividends.sort_index(ascending=False).items():
        before = adj.index <= q
        if not before.any() or before.all() or not cash > 0:
            continue
        d = cash / share_count(q)
        f *= 1 - d / (adj[before].iloc[-1] / f + d)      # adj / f there is the raw price less this dividend
        factor[before] = f
    return adj / factor


def dividends_paid(facts: dict) -> pd.Series:
    out = pd.Series(dtype=float)
    for tag in DIVIDENDS:
        if tag in facts:
            out = out.combine_first(cf.quarterly(facts, tag))
    return out


def observe(co: str, facts: dict, raw: pd.Series, t: pd.Timestamp) -> dict | None:
    """Every input public by date t, and the EV built from them."""
    f = as_of(facts, t)
    if "OperatingIncomeLoss" not in f or CASH0[0] not in f:
        return None
    oi = cf.quarterly(f, "OperatingIncomeLoss").dropna()
    px = raw[raw.index <= t]
    if len(oi) < 4 or not len(px) or (oi.index[-1] - oi.index[-4]).days > 300 or (t - oi.index[-1]).days > 150:
        return None
    prior = oi.iloc[-8:-4].sum() if len(oi) >= 8 and (oi.index[-1] - oi.index[-8]).days < 670 else float("nan")
    bal = cf.instant(f, CASH0[0]).index[-1]
    n, _ = shares(f, co)
    debt, debt_tags = amount(f, DEBT[co], bal, 370)       # Alphabet tagged its debt yearly in some years
    cash, cash_tags = amount(f, CASH[co], bal, 100)
    stakes, _ = amount(f, STAKES[co], bal, 100)
    leases, _ = amount(f, LEASES[co], bal, 100)
    cap = float(px.iloc[-1]) * n
    return dict(company=LABEL[co], date=str(t.date()), price_date=str(px.index[-1].date()), price=float(px.iloc[-1]), shares_m=n / 1e6,
                balance_date=str(bal.date()), market_cap_bn=cap / 1e9, debt_bn=debt / 1e9, cash_bn=cash / 1e9, stakes_bn=stakes / 1e9,
                leases_bn=leases / 1e9, debt_tags="+".join(debt_tags) or "none", cash_tags="+".join(cash_tags),
                ev_bn=(cap + debt - cash) / 1e9, oi_ttm_bn=float(oi.iloc[-4:].sum()) / 1e9, oi_to=str(oi.index[-1].date()),
                trailing_g=float(oi.iloc[-4:].sum() / prior - 1) if prior > 0 else float("nan"))


def load(co: str, data: str = DATA, created_utc: str | None = None) -> tuple:
    f = needed(cf.load_facts(os.path.join(data, f"{co}_companyfacts.json")))
    n = lambda q: shares(as_of(f, q + pd.Timedelta(days=100)), co)[0]
    return f, undo_dividends(last_session(co, data, created_utc), dividends_paid(f), n)


def snapshot_time() -> str:
    """The current snapshot's creation time in UTC (manifest times are the founder's local NZDT)."""
    import snapshot
    label = snapshot.current() or sorted(x[:-5] for x in os.listdir(os.path.join(ROOT, "data_manifests")) if x.startswith("2") and x.endswith(".json"))[-1]
    c = json.load(open(os.path.join(ROOT, "data_manifests", f"{label}.json")))["created"]
    return (pd.Timestamp(c) - pd.Timedelta(hours=13)).strftime("%Y-%m-%dT%H:%M")


def combine(rows: list) -> dict | None:
    """The five as one company; None unless all five are there."""
    if len(rows) < len(FIVE):
        return None
    k = ("market_cap_bn", "debt_bn", "cash_bn", "stakes_bn", "leases_bn", "ev_bn", "oi_ttm_bn")
    d = {c: sum(r[c] for r in rows) for c in k}
    prior = [r["oi_ttm_bn"] / (1 + r["trailing_g"]) for r in rows]
    return dict(company="the five", date=rows[0]["date"], **d, trailing_g=d["oi_ttm_bn"] / sum(prior) - 1)


def full(row: dict) -> dict:
    n = row["oi_ttm_bn"] * (1 - TAX)
    out = {**row, **measures(row["ev_bn"], n)}
    out["years_15_net_of_stakes"] = years_15(row["ev_bn"] - row["stakes_bn"], n)
    out["years_15_if_oi_down_20pct"] = years_15(row["ev_bn"], 0.8 * n)
    out["years_15_with_leases"] = years_15(row["ev_bn"] + row["leases_bn"], n)
    return out


def check_float(co: str, raw: pd.Series, facts: dict, data: str = DATA) -> pd.DataFrame:
    """Rebuilt market value against each 10-K's stated public float (which leaves out insiders)."""
    dei = json.load(open(os.path.join(data, f"{co}_companyfacts.json")))["facts"].get("dei", {}).get("EntityPublicFloat", {}).get("units", {}).get("USD", [])
    rows = {}
    for x in dei:
        d = pd.Timestamp(x["end"])
        px = raw[raw.index <= d]
        if d >= pd.Timestamp("2014-06-01") and len(px):
            cap = float(px.iloc[-1]) * shares(as_of(facts, d + pd.Timedelta(days=60)), co)[0]
            if cap == cap and x["val"] > 0:
                rows[d] = dict(company=LABEL[co], date=str(d.date()), float_bn=x["val"] / 1e9, rebuilt_cap_bn=cap / 1e9, float_share=x["val"] / cap)
    return pd.DataFrame(rows.values())


def moving_rate(data: str = DATA) -> pd.Series | None:
    """Discount rate by day: the 10-year Treasury yield (FRED DGS10) + PREMIUM; None until downloaded."""
    p = os.path.join(data, "dgs10.csv")
    if not os.path.exists(p):
        return None
    d = pd.read_csv(p)
    s = pd.Series(pd.to_numeric(d.iloc[:, 1], errors="coerce").values, index=pd.to_datetime(d.iloc[:, 0])).dropna()
    return s / 100 + PREMIUM


def rate_sensitivity(h: pd.DataFrame, now: pd.DataFrame, rates: pd.Series | None = None) -> pd.DataFrame:
    """The five's reading against its history under other discount rates (audit A021): the history at a
    lower constant rate while today stays at 9%, and, once available, both at the 10-year yield + PREMIUM."""
    g, cur = h[h.company == "the five"], now[now.company == "the five"].iloc[0]
    rows = []
    for r in (0.09, 0.085, 0.08, 0.075, 0.07):
        v = np.array([years_15(e, o * (1 - TAX), r=r) for e, o in zip(g.ev_bn, g.oi_ttm_bn)])
        rows.append(dict(history_rate=f"{r:.1%}", today_rate="9.0%", today=cur.years_15, median=float(np.median(v)), share_at_or_above_now=float((v >= cur.years_15).mean())))
    if rates is not None:
        at = lambda d: float(rates[rates.index <= pd.Timestamp(d)].iloc[-1])
        v = np.array([years_15(e, o * (1 - TAX), r=at(d)) for e, o, d in zip(g.ev_bn, g.oi_ttm_bn, g.date)])
        t = years_15(cur.ev_bn, cur.oi_ttm_bn * (1 - TAX), r=at(cur.date))
        rows.append(dict(history_rate=f"10-year + {PREMIUM:.0%}", today_rate=f"{at(cur.date):.1%}", today=t, median=float(np.median(v)), share_at_or_above_now=float((v >= t).mean())))
    return pd.DataFrame(rows)


def base_rates(h: pd.DataFrame, now: pd.DataFrame) -> pd.DataFrame:
    """Per company: how often past quarter ends stood at or above today's reading; and, where the price
    then needed five or more years of 15% growth, how often the next five delivered it. (Comparing with
    implied_g fails whenever the price needed more than the model's ceiling, X039.) The windows overlap: the
    history holds about two independent five-year periods, both ending in the boom."""
    rows = []
    for name, g in h.groupby("company", sort=False):
        g = g.sort_values("date").reset_index(drop=True)
        cur = now.loc[now.company == name].iloc[0]
        v = g.years_15.dropna()
        oi = g.set_index(pd.PeriodIndex(g.date, freq="Q")).oi_ttm_bn
        real = {p: (oi[p + 20] / oi[p]) ** 0.2 - 1 for p in oi.index if p + 20 in oi.index and oi[p] > 0 and oi[p + 20] > 0}
        need = g.set_index(pd.PeriodIndex(g.date, freq="Q")).years_15
        got = [r for p, r in real.items() if need[p] >= 5]
        rows.append(dict(company=name, years_15_now=cur.years_15, n_quarters=len(v), first=g.date.iloc[0],
                         median_years_15=float(v.median()) if len(v) else float("nan"),
                         share_at_or_above_now=float((v >= cur.years_15).mean()) if len(v) and cur.years_15 == cur.years_15 else float("nan"),
                         n_5y=len(got), realised_5y_g_median=float(np.median(got)) if got else float("nan"),
                         share_5y_at_15pct=float(np.mean([r >= 0.15 for r in got])) if got else float("nan")))
    return pd.DataFrame(rows)


def main() -> None:
    made = snapshot_time()
    loaded = {co: load(co, created_utc=made) for co in COS}
    t_now = min(raw.index[-1] for _, raw in loaded.values())
    cur = [observe(co, *loaded[co], t_now) for co in COS]
    now = [full(r) for r in cur + [combine(cur[:5])]]
    N = pd.DataFrame(now)
    for r, k in GRID:
        N[f"g_r{r:.0%}_ronic{k:.0%}"] = [implied_g(x["ev_bn"], x["oi_ttm_bn"] * (1 - TAX), r, k) for x in now]
    hist = []
    for q in pd.period_range("2015Q1", pd.Period(t_now, "Q") - 1, freq="Q"):
        t = q.end_time.normalize()
        got = {co: observe(co, *loaded[co], t) for co in COS}
        rows = [r for r in got.values() if r]
        five = combine([got[c] for c in FIVE if got[c]])
        hist += [full(r) for r in rows + ([five] if five else [])]
    H = pd.DataFrame(hist)
    B = base_rates(H, N)
    S = rate_sensitivity(H, N, moving_rate())
    F = pd.concat([check_float(co, loaded[co][1], loaded[co][0]) for co in COS], ignore_index=True)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    for name, d in (("expectations", N), ("expectations_history", H), ("expectations_base_rates", B), ("expectations_float_check", F),
                    ("expectations_rate_sensitivity", S)):
        d.to_csv(os.path.join(ROOT, "results", f"{name}.csv"), index=False, float_format="%.6g", lineterminator="\n")
    pd.set_option("display.width", 230); pd.set_option("display.max_columns", 40)
    print(f"What prices need, at {t_now.date()} (close), filings public by then. Not advice.\n")
    print(N[["company", "price", "ev_bn", "debt_bn", "cash_bn", "stakes_bn", "leases_bn", "oi_ttm_bn", "trailing_g", "implied_g", "ev_over_max", "years_15",
             "years_15_net_of_stakes", "years_15_with_leases", "years_15_if_oi_down_20pct"]].round(3).to_string(index=False))
    print("\nGrid of implied 10-year growth (inf: above RONIC)\n" + N[["company"] + [c for c in N if c.startswith("g_r")]].round(3).to_string(index=False))
    print("\nBase rates since 2015 (quarter ends; described, not a threshold)\n" + B.round(3).to_string(index=False))
    print("\nThe five under other discount rates (A021): the comparison with history depends on this choice\n" + S.round(3).to_string(index=False))
    print("\nPublic float over rebuilt market value\n" + F.groupby("company", sort=False).float_share.agg(["count", "min", "median", "max"]).round(3).to_string())


if __name__ == "__main__":
    main()
