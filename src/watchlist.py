"""
watchlist.py -- the warning lights. Pre-registered thresholds for the signals that tend to move
before a capex downturn, evaluated against the latest readings.

THRESHOLDS WERE WRITTEN ON 21 NOVEMBER 2026, before the next readings of any indicator.
Do not edit them to fit later data; add a new, dated version instead.

Inputs: reported/capex_guidance.csv, reported/watchlist_readings.csv (each reading with its
source and grade), plus figures refreshed from SEC/FRED data in data/ when present.
Usage (repo root): python src/watchlist.py
"""
from __future__ import annotations
import csv, os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA_DIR", os.path.join(ROOT, "data"))
PREREGISTERED_ON = "2026-11-21"

GUIDANCE_CUT = -0.10          # T1b: a standing capex guidance midpoint cut by 10% or more
TSMC_YOY_FLOOR = 20.0         # T2: monthly revenue growth below +20% year on year...
TSMC_MONTHS = 2               # ...in two consecutive monthly reports
GPU_DROP = -0.15              # T3: H100 or B200 rate 15% or more below its level 3 months earlier
DRAM_FLOOR = 0.0              # T4: a forecast or reported quarterly DRAM contract price decline
RPO_DROP = -0.03              # T5: backlog down 3% or more in a quarter, or down two quarters running
CDS_CEILING, HY_CEILING = 1500.0, 5.0   # T6: CoreWeave 5y CDS (bp) / US high-yield spread (%)
DSO_CEILING = 75.0            # T7: Nvidia days sales outstanding
OPENAI_VALUATION = 852.0      # T8: a new OpenAI round below the March 2026 post-money ($bn)
CRWV_INTEREST_CEILING = 0.30  # T9: CoreWeave interest expense above 30% of quarterly revenue

# ---- v1.1, added 21 November 2026 (after depreciation v1; before any filing for the
# October-December 2026 quarter). The v1 thresholds above are unchanged.
V11_ON = "2026-11-21"
HYPERSCALERS = ("msft", "googl", "amzn", "meta", "orcl")
E1_BREADTH = 2                # E1b: this many of the five in the squeeze in the same calendar quarter
# E1a: the five's COMBINED operating income below the same calendar quarter a year earlier,
#      while their combined depreciation is above it (only quarters in which all five have reported).
# Operating income is GAAP as filed, no adjustments for one-off charges (no discretion after the fact).

# ---- v1.2, added 24 November 2026 (after returns v1; before any October-December 2026 filing).
# E2: the five's combined pre-tax return on the last year's new capital (change in 4-quarter
#     operating income / change in net PP&E incl. finance leases, over 4 quarters; returns.py)
#     below E2_FLOOR, the top of the assumed 10-12% pre-tax hurdle. Quarters with all five only.
V12_ON = "2026-11-24"
E2_FLOOR = 0.12

# ---- v1.3, added 30 November 2026 (after seller_quality.py; before Nvidia's October-quarter
# 10-Q, due ~4 Dec 2026). The Cisco-2001 check on the seller side. Earlier lights unchanged.
V13_ON = "2026-11-30"
S1_INVENTORY_DAYS = 150.0     # inventory / quarterly cost of revenue x 91 (2022 downturn: 147 then 212)
S2_CASH_CONVERSION = 0.70     # 4q operating cash flow / 4q net income ex after-tax investment gains
#     S3: supply and capacity commitments (10-Q/10-K text) lower than the previous quarter-end
S4_PROVISIONS = 0.06          # inventory and purchase-commitment provisions / quarterly revenue

# ---- v1.4, added 2 December 2026 (after market.py; M1 BEFORE the AI-basket prices were first
# downloaded, so its data has never been seen). Earlier lights unchanged.
V14_ON = "2026-12-02"
M1_AR_SHIFT = 1.0             # absorption ratio of the 12-name AI basket: standardised 15-day vs 1-year
                              # shift at or above +1 (the signal level in Kritzman et al. 2011)
M2_CRWV_DD = 1.0              # CoreWeave Merton distance to default below 1.0

# ---- v1.5, added 4 December 2026 (after history.py). Long-history US analogues, rules IDENTICAL to
# the back-test in src/history.py (no tuning after scoring). Evidence from that test noted per light.
V15_ON = "2026-12-04"
H_LIGHTS = {  # code: (history.py signal, description, evidence)
    "H1": ("orders_core", "core capital-goods orders below a year earlier (3-month sums)",
           "warned before 5 of 6 computer-investment downturns; not significant once the test is corrected (A038)"),
    "H2": ("credit", "Baa spread 1pt above its 12-month low",
           "mostly arrives with the downturn (lead 2m); not significant (A038)"),
    "H3": ("capex_decel", "IT investment growth below half its 2-year high",
           "lost its Nasdaq record on the right series; not significant (X054, A038)"),
    "H4": ("earnings_squeeze", "corporate profits below a year earlier while IT investment grows",
           "warned before all 7 downturns, 2 false alarms in 10; close to significant, but partly built from the events it predicts (A007, A038)"),
}

# ---- v1.6, added 8 December 2026: EASING lights. Evidence for a durable build-out (F1) against an
# overbuild (F2), registered before each light's next reading. Drafted by the audit chat (cruxes
# X1-X8, audit/steelman_H1_2026-12-07.md) and amended by the research chat. Each light has an easing
# side (favours F1) and a stress side (favours F2). A reading in between is uninformative. Lights that
# share data with an older light form one block with it and count once (HYPOTHESES.md).
V16_ON = "2026-12-08"
X1_VACANCY = (3.0, 5.0)         # CBRE primary-market vacancy, %: easing below 3, stress above 5
X1_PRELEASED = (70.0, 60.0)     # share of capacity under construction preleased, %: easing >= 70, stress < 60
X2_H100_FLOOR = 3.00            # $/GPU-hour: about -25% a year from Nov 2026's $3.52 (easing at or above)
X3_GROWTH = (30.0, 20.0)        # Azure + Google Cloud + AWS revenue, % y/y: easing >= 30; stress < 20 two quarters running
X4_GROWTH = (20.0, 10.0)        # Microsoft commercial backlog excluding OpenAI, % y/y: easing >= 20, stress < 10
X5_SPEND = 25.0                 # OpenRouter spend growth over two quarters, %: easing at or above;
                                # stress: spend flat or down over two quarters while tokens grow
X6_REVENUE = (13.6, 12.0)       # OpenAI Oct-Dec 2026 revenue, $bn: easing >= 13.6 (plan), stress < 12
X7_POINTS = (4.0, 1.0)          # Census BTOS AI-use share, change over 12 months, points: easing >= 4, stress < 1
# first BTOS period on the current question wording: Census updated the instrument from the 19 Oct 2026
# collection (Executive Order 14434; the period ending 1 Nov 2026). Readings before it never pair with
# readings after it, so X7 waits until a year of the current wording exists.
X7_WORDING_SINCE = "2026-11-01"
X8_RETURN = (0.20, 0.12)        # the five's return on new capital, 2 years with capital lagged a year
X_LIGHTS = {  # code: (signal, block, stress twin)
    "X1": ("idle capacity: data-centre vacancy and preleasing (CBRE)", "capacity", "none: new"),
    "X2": ("GPU rents hold up (H100 level; no T3 trip)", "pricing", "T3, C1 (same data: one block)"),
    "X3": ("cloud revenue growth: Azure + Google Cloud + AWS", "demand", "T5"),
    "X4": ("Microsoft backlog growth excluding OpenAI", "demand", "T5"),
    "X5": ("inference spending keeps up with token volume (OpenRouter)", "demand", "none: thin source, low weight"),
    "X6": ("OpenAI revenue against its plan, Oct-Dec 2026", "labs", "T8"),
    "X7": ("business AI adoption (Census BTOS)", "demand", "none: new"),
    "X8": ("return on new capital, capital lagged a year", "earnings", "E2 (same measure family)"),
}

# ---- v1.7, added 9 December 2026: CREDIT-STRUCTURE lights, F3 (a credit-amplified bust) against F2
# (an overbuild that stays contained). Drafted by the audit chat (cruxes Y1-Y8,
# audit/steelman_F3_2026-12-08.md) and amended by the research chat. Stress favours F3, easing F2.
# Event lights count only events dated after V17_ON, so nothing already public is scored.
V17_ON = "2026-12-08"
Y3_SOFTBANK_CDS = (350.0, 700.0)     # bp, month-end: easing below 350, stress above 700
Y9_ORACLE_CDS = (200.0, 500.0)       # bp, month-end (v1.10, 22 Dec 2026): easing at or below 200, stress at or above 500
Y5_DISCOUNT = (0.05, 0.20)           # three largest listed BDCs, average discount to NAV: easing < 5%, stress >= 20%
V112_ON, Y11_CUT, Y11_END = "2026-12-24", 0.10, "2027-08-31"   # v1.12: only cuts announced after this day; 10% below the highest plan of the last two rounds
V111_ON, Y10_YIELD = "2026-12-22", (8.0, 13.0)   # v1.11: only deals priced after this day; easing below 8%, stress at or above 13%
BDC_CANDIDATES = ("ARCC", "OBDC", "BXSL", "FSK", "GBDC", "MAIN")
Y_LIGHTS = {  # code: (signal, kind, block)
    "Y1": ("CoreWeave's new unsecured debt: yield at issue (stress >= 13%, easing < 10%)", "event", "neocloud credit (T6, T9, M2)"),
    "Y2": ("OpenAI's next equity raise (stress: down round or abandoned raise; easing: >= $20B at >= $1.25T)", "event", "labs (T8, X6)"),
    "Y3": ("SoftBank 5-year CDS, OpenAI's largest backer", "reading", "backers (new)"),
    "Y4": ("Oracle's ratings (stress: any agency below investment grade, or S&P outlook cut to negative; easing: upgrade or Moody's outlook to stable)", "event", "Oracle credit (K)"),
    "Y5": ("price / NAV of the three largest listed BDCs (private credit)", "reading", "private credit (new)"),
    "Y6": ("Nvidia guarantee or capacity backstop paid, drawn or accrued", "event", "backstops (new)"),
    "Y7": ("off-balance-sheet build vs the five's operating cash flow (R005)", "reading", "off-balance-sheet (R005)"),
    "Y9": ("Oracle 5-year CDS, the market's view of its credit (stress >= 500bp, easing <= 200bp, at a month-end)", "reading", "Oracle credit (K)"),
    "Y10": ("new campus notes from data-centre landlords, junk-rated: yield at issue (stress >= 13% or a launched deal pulled, easing < 8%)", "event", "neocloud credit (T6, T9, M2)"),
    "Y11": ("AI clouds (CoreWeave, Nebius, IREN) cut a standing yearly spending plan by 10% or more and blame money (stress: two of the three within two results rounds in a row)", "event", "neocloud credit (T6, T9, M2)"),
    "Y8": ("neocloud GPU- or contract-backed facilities (stress >= SOFR+600 or covenant breach; easing <= SOFR+300)", "event", "neocloud credit (T6, T9, M2)"),
}


def _facts_series(facts: dict, tag: str, unit: str, cutoff: str | None = None) -> pd.Series:
    """First-filed value for each period end of a us-gaap instant tag, optionally only filings up to cutoff."""
    rows = facts.get("facts", {}).get("us-gaap", {}).get(tag, {}).get("units", {}).get(unit, [])
    d = {}
    for x in sorted(rows, key=lambda x: x["filed"]):
        if cutoff and x["filed"] > cutoff:
            continue
        d.setdefault((x["end"], x["filed"]), x["val"])
    out = {}
    for (end, filed), v in d.items():          # keep, for each period end, the earliest filing
        if end not in out or filed < out[end][0]:
            out[end] = (filed, v)
    return pd.Series({pd.Timestamp(e): v for e, (f, v) in out.items()}).sort_index(), \
        pd.Series({pd.Timestamp(e): pd.Timestamp(f) for e, (f, v) in out.items()}).sort_index()


def bdc_discount(data_dir: str = None, registered_on: str = V17_ON) -> tuple:
    """(names, monthly average price/NAV - 1 of the three largest BDCs by assets as filed by registered_on).
    NAV at each month-end is the latest NAV per share filed by then; price is the month-end close."""
    import json
    data_dir = data_dir or DATA
    assets, nav = {}, {}
    for t in BDC_CANDIDATES:
        p = os.path.join(data_dir, f"bdc_{t.lower()}_companyfacts.json")
        if not os.path.exists(p) or not os.path.exists(os.path.join(data_dir, f"{t.lower()}_us_d.csv")):
            continue
        f = json.load(open(p))
        a, _ = _facts_series(f, "Assets", "USD", registered_on)
        v, filed = _facts_series(f, "NetAssetValuePerShare", "USD/shares")
        if len(a) and len(v):
            assets[t], nav[t] = a.iloc[-1], (v, filed)
    if len(assets) < 3:
        return [], pd.Series(dtype=float)
    top = sorted(assets, key=assets.get, reverse=True)[:3]
    ratios = []
    for t in top:
        px = pd.read_csv(os.path.join(data_dir, f"{t.lower()}_us_d.csv"), parse_dates=["Date"]).set_index("Date")["Close"]
        m = px.groupby(px.index.to_period("M")).last().dropna()
        last = px.dropna().index.max()
        if last < (last + pd.offsets.BMonthEnd(0)).normalize():
            m = m[m.index < last.to_period("M")]       # the current month has no month-end close yet
        m.index = m.index.to_timestamp(how="end").normalize()
        v, filed = nav[t]
        # NAV by the date it became public; if one filing reports several period ends, keep the latest
        k = pd.DataFrame({"filed": filed.values, "end": v.index, "nav": v.values}).sort_values(["filed", "end"])
        known = k.drop_duplicates("filed", keep="last").set_index("filed").nav
        navm = known.reindex(known.index.union(m.index)).ffill().reindex(m.index)
        ratios.append((m / navm).rename(t))
    r = pd.concat(ratios, axis=1).dropna()
    return top, (r.mean(axis=1) - 1)


def plan_cuts(plans: pd.DataFrame, after: str = V112_ON, size: float = Y11_CUT) -> pd.DataFrame:
    """Y11: every plan announced after that day whose midpoint is `size` or more below the highest plan in force at the end of either of the last two results rounds, or just
    before it. A round is a calendar quarter. What a plan was before the light began doesn't count, so repeating a plan is never a cut. An empty plan is a withdrawn one."""
    p = plans[plans.given_on.fillna("").str.len() == 10].copy()
    p["on"], p["mid"] = pd.to_datetime(p.given_on), ((p.low_usd_bn + p.high_usd_bn) / 2).fillna(0.0)
    rows, start = [], pd.Timestamp(after)
    for (co, period), g in p.sort_values("on").groupby(["company", "period"], sort=False):
        s = g.set_index("on").mid
        for x in g[(g.on > start) & (g.on <= pd.Timestamp(Y11_END))].itertuples():
            rd = x.on.to_period("Q")
            stood = [s[s.index <= max((rd - k).end_time, start)] for k in (1, 2)] + [s[(s.index < x.on)]]
            ref = max((q.iloc[-1] for q in stood if len(q)), default=0.0)
            if ref > 0 and x.mid <= (1 - size) * ref + 1e-9:
                rows.append(dict(company=co, period=period, on=x.on, round=rd.ordinal, before=ref, after=x.mid, research=x.cause_research, audit=x.cause_audit))
    return pd.DataFrame(rows, columns=["company", "period", "on", "round", "before", "after", "research", "audit"])


def y11(plans: pd.DataFrame) -> tuple:
    """(status, latest, note). Both chats must have read money as a reason."""
    c = plan_cuts(plans)
    money = c[(c.research == "money") & (c.audit == "money")]
    pairs = any(a.company != b.company and abs(a.round - b.round) <= 1 for a in money.itertuples() for b in money.itertuples())
    say = lambda t: "; ".join(f"{x.company} {x.on.date()}: ${x.before:g}B to ${x.after:g}B" for x in t.itertuples())
    rest = c.drop(money.index)
    note = "Not in the 7 February update. One before the rule: IREN, 5 Nov 2026" + (f". Cuts for other or unclear reasons: {say(rest)}" if len(rest) else "")
    return "STRESS" if pairs else "neither" if len(money) else "no event yet", say(money) or "none since registration", note


def structure(r: pd.DataFrame, events: pd.DataFrame | None = None, bdc: tuple | None = None, notes: pd.DataFrame | None = None, plans: pd.DataFrame | None = None) -> pd.DataFrame:
    """v1.7 lights on the latest readings and on events dated after V17_ON. notes: qualifying campus notes (Y10)."""
    out = []
    def row(code, latest, status, note=""):
        sig, kind, block = Y_LIGHTS[code]
        out.append(dict(code=code, signal=sig, latest=latest, status=status, block=block, note=note))
    ev = events if events is not None and len(events) else pd.DataFrame(columns=["date", "light", "side", "description"])
    ev = ev[ev.date > V17_ON]
    for code in ("Y1", "Y2", "Y4", "Y6", "Y8"):
        e = ev[ev.light == code]
        st = "STRESS" if (e.side == "stress").any() else "easing" if (e.side == "easing").any() else "no event yet"
        row(code, "; ".join(f"{d.date} {d.side}: {d.description}" for d in e.itertuples()) or "none since registration", st)
    c = series(r, "softbank_cds_5y_bp")
    if len(c):
        x = c.iloc[-1]
        row("Y3", f"{x:.0f}bp ({c.index[-1]})",
            "STRESS" if x > Y3_SOFTBANK_CDS[1] else "easing" if x < Y3_SOFTBANK_CDS[0] else "neither",
            "month-end readings resolve; others are indicative")
    else:
        row("Y3", "n/a", "waiting for data")
    names, d = bdc if bdc is not None else ([], pd.Series(dtype=float))
    if len(d):
        x = d.iloc[-1]
        row("Y5", f"average {x:+.1%} vs NAV ({d.index[-1].date()}; {', '.join(names)})",
            "STRESS" if x <= -Y5_DISCOUNT[1] else "easing" if x > -Y5_DISCOUNT[0] else "neither")
    else:
        row("Y5", "n/a", "waiting for data", "needs BDC company facts (fetch_data.py)")
    row("Y7", "n/a", "waiting for data", "built by R005")
    c = series(r, "orcl_cds_5y_bp")
    if len(c):
        x = c.iloc[-1]
        row("Y9", f"{x:.0f}bp ({c.index[-1]})",
            "STRESS" if x >= Y9_ORACLE_CDS[1] else "easing" if x <= Y9_ORACLE_CDS[0] else "neither",
            "month-end readings resolve; others are indicative. Not in the 7 February update")
    else:
        row("Y9", "n/a", "waiting for data")
    if notes is None:
        import landlord_yields as ly
        notes = ly.qualifying(ly.load())
    new = notes[notes.date > V111_ON]
    pulled = ev[(ev.light == "Y10") & (ev.side == "stress") & (ev.date > V111_ON)]
    last = notes.iloc[-1] if len(notes) else None
    row("Y10", "n/a" if last is None else f"{last.yield_pct:.1f}% ({last.issuer}, {last.date.date()})" + ("" if len(new) else ", before registration"),
        "STRESS" if len(pulled) or (new.yield_pct >= Y10_YIELD[1]).any() else "easing" if (new.yield_pct < Y10_YIELD[0]).any() else
        "neither" if len(new) else "no event yet", "; ".join(pulled.description) or "Not in the 7 February update")
    if plans is None:
        plans = pd.read_csv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reported", "neocloud_plans.csv"))
    st, latest, note = y11(plans)
    row("Y11", latest, st, note)
    return pd.DataFrame(out)


def load_csv(path):
    return pd.DataFrame(list(csv.DictReader(open(path))))


def guidance_changes(g: pd.DataFrame) -> pd.DataFrame:
    g = g.copy()
    if "change_vs_prior" in g:          # spending under plan is not a cut to the plan (rows marked "actual")
        g = g[~g.change_vs_prior.astype(str).str.startswith("actual")]
    g["mid"] = (g.low_usd_bn.astype(float) + g.high_usd_bn.astype(float)) / 2
    g = g.sort_values("given_on")
    rows = []
    for (co, per), x in g.groupby(["company", "period"]):
        if len(x) >= 2:
            a, b = x.iloc[-2], x.iloc[-1]
            rows.append(dict(company=co, period=per, prev=a["mid"], latest=b["mid"],
                             change=b["mid"] / a["mid"] - 1, given_on=b["given_on"]))
    return pd.DataFrame(rows, columns=["company", "period", "prev", "latest", "change", "given_on"])


def next_year_below_this_year(g: pd.DataFrame) -> list:
    """T1a: a company guides next year's capex below this year's."""
    g = g.copy(); g["mid"] = (g.low_usd_bn.astype(float) + g.high_usd_bn.astype(float)) / 2
    if g.empty:
        return []
    latest = g.sort_values("given_on").groupby(["company", "period"]).last().reset_index()
    out = []
    for co, x in latest.groupby("company"):
        yrs = {p: m for p, m in zip(x.period, x.mid)}
        for p, m in yrs.items():
            nxt = p[:-4] + str(int(p[-4:]) + 1)
            if nxt in yrs and yrs[nxt] < m:
                out.append(f"{co}: {nxt} {yrs[nxt]:.0f} < {p} {m:.0f}")
    return out


def series(r: pd.DataFrame, name: str) -> pd.Series:
    x = r[r.indicator == name]
    return pd.Series(x.value.astype(float).values, index=x.date.values).sort_index()


def refresh_filed(r: pd.DataFrame) -> pd.DataFrame:
    """Add readings computed from SEC company facts and FRED, if data/ is present."""
    import circular_funding as cf
    add = []
    for co in ("msft", "googl", "orcl", "crwv"):
        p = os.path.join(DATA, f"{co}_companyfacts.json")
        if os.path.exists(p):
            s = cf.instant(cf.load_facts(p), "RevenueRemainingPerformanceObligation")
            for d, v in s.tail(3).items():
                add.append(dict(indicator=f"rpo_{co}_usd_bn", date=str(d.date()), value=v / 1e9, unit="USD bn",
                                source="SEC company facts", grade="filed"))
    p = os.path.join(DATA, "crwv_companyfacts.json")
    if os.path.exists(p):
        f = cf.load_facts(p)
        i = cf.quarterly(f, "InterestExpenseDebt"); rv = cf.quarterly(f, "RevenueFromContractWithCustomerExcludingAssessedTax")
        d = i.index.intersection(rv.index)[-1]
        add.append(dict(indicator="crwv_interest_share", date=str(d.date()), value=i[d] / rv[d], unit="share",
                        source="SEC company facts", grade="filed"))
    p = os.path.join(DATA, "hy_spread.csv")
    if os.path.exists(p):
        h = pd.read_csv(p).dropna(); h = h[pd.to_numeric(h.iloc[:, 1], errors="coerce").notna()]
        add.append(dict(indicator="us_high_yield_spread_pct", date=str(h.iloc[-1, 0]), value=float(h.iloc[-1, 1]),
                        unit="%", source="FRED BAMLH0A0HYM2", grade="filed"))
    return pd.concat([r, pd.DataFrame(add)], ignore_index=True)


def earnings_panel() -> pd.DataFrame | None:
    """Quarterly operating income and depreciation for the five, by calendar quarter
    (Oracle's fiscal quarter ending 30 Nov counts as Q4), from SEC company facts in data/."""
    import circular_funding as cf
    from depreciation import DEP_TAG
    rows = []
    for co in HYPERSCALERS:
        p = os.path.join(DATA, f"{co}_companyfacts.json")
        if not os.path.exists(p):
            return None
        f = cf.load_facts(p)
        x = pd.DataFrame({"op_income": cf.quarterly(f, "OperatingIncomeLoss"),
                          "depreciation": cf.quarterly(f, DEP_TAG[co])}).dropna()
        x["quarter"] = pd.PeriodIndex(x.index, freq="Q")
        x["company"] = co
        rows.append(x.reset_index(drop=True))
    return pd.concat(rows, ignore_index=True)


def earnings_squeeze(p: pd.DataFrame) -> dict:
    """E1a on the latest quarter all five have reported; E1b on the latest quarter any has."""
    n = p.groupby("quarter").company.nunique()
    out = dict(full_quarter=None, oi_yoy=None, dep_yoy=None, e1a=None, breadth_quarter=None, squeezed=[], e1b=None)
    tot = p.groupby("quarter")[["op_income", "depreciation"]].sum()
    full = [q for q in n.index if n[q] == len(HYPERSCALERS) and (q - 4) in n.index and n[q - 4] == len(HYPERSCALERS)]
    if full:
        q = max(full)
        a, b = tot.loc[q], tot.loc[q - 4]
        out.update(full_quarter=str(q), oi_yoy=a.op_income / b.op_income - 1,
                   dep_yoy=a.depreciation / b.depreciation - 1)
        out["e1a"] = bool(a.op_income < b.op_income and a.depreciation > b.depreciation)
        nxt = q + 1                      # the bar the next quarter has to clear: its year-ago combined figure
        out["next_quarter"], out["next_bar"] = str(nxt), (tot.loc[nxt - 4].op_income if n.get(nxt - 4) == len(HYPERSCALERS) else None)
        out["latest_combined"] = a.op_income
    w = p.set_index(["quarter", "company"])
    q = p.quarter.max()
    sq = []
    for co in p[p.quarter == q].company:
        if (q - 4, co) in w.index:
            now, then = w.loc[(q, co)], w.loc[(q - 4, co)]
            if now.op_income < then.op_income and now.depreciation > then.depreciation:
                sq.append(co)
    out.update(breadth_quarter=str(q), squeezed=sq, e1b=len(sq) >= E1_BREADTH, reported=int(n[q]))
    return out


def returns_combined() -> pd.DataFrame | None:
    """The five hyperscalers combined, by calendar quarter, from returns.py (needs data/)."""
    if not all(os.path.exists(os.path.join(DATA, f"{c}_companyfacts.json")) for c in HYPERSCALERS):
        return None
    import returns as rt
    return rt.combined(pd.concat([rt.company(c) for c in HYPERSCALERS]))


def marginal_return(c: pd.DataFrame) -> dict:
    """E2 on the latest quarter with all five, plus the 4-quarter operating income the next
    quarter needs to stay clear if capital grows as much as it did in the latest quarter."""
    q = c.incremental_4q.last_valid_index()      # keep earlier rows: the next-quarter bar needs them
    cur = c.loc[q]
    base = c.loc[q - 3] if (q - 3) in c.index else None
    bar = None
    if base is not None and (q - 1) in c.index:
        k_next = cur.capital + (cur.capital - c.loc[q - 1].capital)
        bar = base.op_income_4q + E2_FLOOR * (k_next - base.capital)
    return dict(quarter=str(q), value=float(cur.incremental_4q), tripped=bool(cur.incremental_4q < E2_FLOOR),
                next_quarter=str(q + 1), next_bar=bar, op_income_4q=float(cur.op_income_4q))


def seller_panel() -> pd.DataFrame | None:
    """Nvidia's earnings-quality panel from seller_quality.py (needs data/)."""
    if not os.path.exists(os.path.join(DATA, "nvda_companyfacts.json")):
        return None
    import seller_quality as sq
    return sq.nvda_panel()


def market_readings() -> dict:
    """Latest M1/M2 inputs from market.py, where the price files exist."""
    import market as mk
    out = {}
    have = [t for t in mk.AI_BASKET if os.path.exists(os.path.join(DATA, f"{t.lower()}_us_d.csv"))]
    if len(have) == len(mk.AI_BASKET):
        import numpy as np
        R = np.log(pd.concat([mk.prices(t) for t in have], axis=1, sort=True)).diff().dropna()
        R = R[R.index >= "2015-01-01"]
        sh = mk.ar_shift(mk.absorption_ratio(R, k=round(len(have) / 5))).dropna()
        out["ar_shift"], out["ar_date"] = float(sh.iloc[-1]), str(sh.index[-1].date())
    if os.path.exists(os.path.join(DATA, "crwv_us_d.csv")) and os.path.exists(os.path.join(DATA, "fedfunds.csv")):
        ff = pd.read_csv(os.path.join(DATA, "fedfunds.csv"))
        rate = float(pd.to_numeric(ff.iloc[:, 1], errors="coerce").dropna().iloc[-1]) / 100
        x = mk.borrower_dd("crwv", "CRWV", rate)
        out["crwv_dd"], out["crwv_dd_date"] = float(x["merton_dd"]), x["price_date"]
    return out


def history_readings() -> pd.DataFrame | None:
    """Latest monthly signals from history.py, if the FRED histories are in data/."""
    import history as h
    if not all(os.path.exists(os.path.join(DATA, f)) for f in h.FILES.values()):
        return None
    return h.signals({k: h.load(k) for k in h.FILES})


def evaluate(r: pd.DataFrame, g: pd.DataFrame, earn: pd.DataFrame | None = None,
             ret: pd.DataFrame | None = None, seller: pd.DataFrame | None = None,
             mkt: dict | None = None, hist: pd.DataFrame | None = None) -> pd.DataFrame:
    out = []
    def row(code, name, reading, threshold, tripped, note=""):
        # bool() matters: numpy's True is not Python's True, so "is True" would hide real trips
        status = "waiting for data" if tripped is None else ("TRIPPED" if bool(tripped) else "clear")
        out.append(dict(code=code, signal=name, latest=reading, threshold=threshold, status=status, note=note))

    ch = guidance_changes(g)
    cuts = ch[ch.change < 0]
    worst = ch.change.min() if len(ch) else None
    row("T1a", "capex guided down year on year", "no next-year figures yet", "any company", None if not len(g) else bool(next_year_below_this_year(g)),
        "first 2027 figures due on Jan/Feb calls")
    row("T1b", "standing capex guidance cut", f"worst change {worst:+.1%}" if worst is not None else "n/a", f"{GUIDANCE_CUT:.0%}",
        bool(worst is not None and worst <= GUIDANCE_CUT), "; ".join(f"{c.company} {c.change:+.1%}" for c in cuts.itertuples()))
    rounds = cuts.assign(q=pd.PeriodIndex(pd.to_datetime(cuts.given_on), freq="Q")).groupby("q").company.nunique() if len(cuts) else pd.Series(dtype=int)
    row("T1c", "two or more companies cut in the same round", f"{int(rounds.max()) if len(rounds) else 0} in a round", "2", bool(len(rounds) and rounds.max() >= 2))

    t = series(r, "tsmc_revenue_yoy_pct")
    row("T2", "TSMC monthly revenue growth", f"{t.iloc[-1]:+.1f}% ({t.index[-1]})" if len(t) else "n/a",
        f"< +{TSMC_YOY_FLOOR:.0f}% for {TSMC_MONTHS} months", None if len(t) < TSMC_MONTHS and not len(t) else bool(len(t) >= TSMC_MONTHS and (t.tail(TSMC_MONTHS) < TSMC_YOY_FLOOR).all()))

    gpu = []
    for name in ("gpu_h100_usd_hr", "gpu_b200_usd_hr"):
        s = series(r, name)
        if len(s) >= 4:
            gpu.append(s.iloc[-1] / s.iloc[-4] - 1)
    h, b = series(r, "gpu_h100_usd_hr"), series(r, "gpu_b200_usd_hr")
    gpu_trip = (min(gpu) <= GPU_DROP) if gpu else None
    row("T3", "GPU rental prices", f"H100 ${h.iloc[-1]:.2f} ({h.index[-1]}), B200 ${b.iloc[-1]:.2f} ({b.index[-1]})", f"{GPU_DROP:.0%} vs 3 months earlier",
        gpu_trip, "needs 4 monthly readings; Oct to Nov rose 7-8%")

    m = series(r, "dram_next_quarter_price_change_low_pct")
    dram_trip = bool(len(m) and m.iloc[-1] < DRAM_FLOOR)
    row("T4", "memory (DRAM) contract prices", f"next quarter {m.iloc[-1]:+.0f}% or more ({m.index[-1]})", "a forecast or actual decline",
        dram_trip, "increases narrowing through 2027 (TrendForce)")
    row("C1", "early warning: GPU rents AND memory prices falling", "", "T3 and T4 together",
        None if gpu_trip is None else bool(gpu_trip and dram_trip))

    rpo_notes, rpo_trip = [], False
    for co in ("msft", "googl", "orcl", "crwv"):
        s = series(r, f"rpo_{co}_usd_bn")
        if len(s) >= 2:
            c1 = s.iloc[-1] / s.iloc[-2] - 1
            two = len(s) >= 3 and s.iloc[-1] < s.iloc[-2] < s.iloc[-3]
            rpo_trip |= (c1 <= RPO_DROP) or two
            rpo_notes.append(f"{co.upper()} {c1:+.1%} ({s.index[-1]})")
    row("T5", "cloud backlog (remaining performance obligations)", ", ".join(rpo_notes) or "n/a", f"{RPO_DROP:.0%} in a quarter or 2 declines",
        rpo_trip if rpo_notes else None)

    cds, hy = series(r, "crwv_cds_5y_bp"), series(r, "us_high_yield_spread_pct")
    row("T6", "neocloud and broad credit", f"CoreWeave CDS {cds.iloc[-1]:.0f}bp ({cds.index[-1]}); HY spread {hy.iloc[-1]:.2f}% ({hy.index[-1]})"
        if len(hy) else f"CoreWeave CDS {cds.iloc[-1]:.0f}bp ({cds.index[-1]})",
        f"> {CDS_CEILING:.0f}bp or > {HY_CEILING:.1f}%", bool(cds.iloc[-1] > CDS_CEILING or (len(hy) and hy.iloc[-1] > HY_CEILING)))
    d = series(r, "nvda_dso_days")
    row("T7", "Nvidia days to collect", f"{d.iloc[-1]:.0f} days ({d.index[-1]})", f"> {DSO_CEILING:.0f}", bool(d.iloc[-1] > DSO_CEILING))
    v = series(r, "openai_round_valuation_usd_bn")
    row("T8", "OpenAI funding", f"last round ${v.iloc[-1]:.0f}B ({v.index[-1]})", "down-round, failed raise, or 2026 revenue < $30B",
        bool(v.iloc[-1] < OPENAI_VALUATION), "2026 revenue not yet reported")
    ci = series(r, "crwv_interest_share")
    row("T9", "CoreWeave interest / revenue", f"{ci.iloc[-1]:.0%} ({ci.index[-1]})" if len(ci) else "n/a", f"> {CRWV_INTEREST_CEILING:.0%}",
        bool(ci.iloc[-1] > CRWV_INTEREST_CEILING) if len(ci) else None)

    # v1.1 (21 Nov 2026): earnings running out of steam
    e = earnings_squeeze(earn) if earn is not None else None
    if e is None or e["full_quarter"] is None:
        row("E1a", "five hyperscalers: operating income down y/y while depreciation rises", "n/a",
            "combined, same calendar quarter", None, "v1.1; needs SEC data in data/")
    else:
        row("E1a", "five hyperscalers: operating income down y/y while depreciation rises",
            f"op. income {e['oi_yoy']:+.1%}, depreciation {e['dep_yoy']:+.1%} ({e['full_quarter']})",
            "combined, same calendar quarter", e["e1a"],
            f"v1.1; {e['next_quarter']} trips if combined op. income < ${e['next_bar']/1e9:.1f}B "
            f"({e['full_quarter']}: ${e['latest_combined']/1e9:.1f}B)" if e.get("next_bar") else "v1.1")
    if e is not None:
        row("E1b", "...the same squeeze at two or more of the five", f"{len(e['squeezed'])} of {e['reported']} reported ({e['breadth_quarter']})",
            f">= {E1_BREADTH} in a calendar quarter", e["e1b"],
            "v1.1; " + (", ".join(c.upper() for c in e["squeezed"]) or "none"))
    else:
        row("E1b", "...the same squeeze at two or more of the five", "n/a", f">= {E1_BREADTH} in a calendar quarter", None, "v1.1")

    # v1.2 (24 Nov 2026): return on new capital
    m = marginal_return(ret) if ret is not None else None
    if m is None:
        row("E2", "five hyperscalers: pre-tax return on last year's new capital", "n/a", f"< {E2_FLOOR:.0%}",
            None, "v1.2; needs SEC data in data/")
    else:
        note = "v1.2"
        if m["next_bar"] is not None:
            note += (f"; {m['next_quarter']} trips if 4-quarter op. income < ${m['next_bar']/1e9:.0f}B "
                     f"(now ${m['op_income_4q']/1e9:.0f}B), if capital grows as in {m['quarter']}")
        row("E2", "five hyperscalers: pre-tax return on last year's new capital",
            f"{m['value']:.1%} ({m['quarter']})", f"< {E2_FLOOR:.0%}", m["tripped"], note)

    # v1.3 (30 Nov 2026): seller-side earnings quality (Nvidia)
    def latest(col):
        if seller is None or col not in seller or seller[col].dropna().empty:
            return None, None
        x = seller[col].dropna()
        return float(x.iloc[-1]), str(x.index[-1].date())
    v, d = latest("inventory_days")
    row("S1", "Nvidia inventory days", "n/a" if v is None else f"{v:.0f} days ({d})", f"> {S1_INVENTORY_DAYS:.0f}",
        None if v is None else v > S1_INVENTORY_DAYS, "v1.3; 2022 downturn 147 then 212; 2024-25 boom 59-106")
    v, d = latest("cash_conversion_ex_gains")
    row("S2", "Nvidia cash conversion, ex investment gains", "n/a" if v is None else f"{v:.2f} ({d})",
        f"< {S2_CASH_CONVERSION:.2f}", None if v is None else v < S2_CASH_CONVERSION, "v1.3; 2024-25 boom 0.89-1.00")
    c = series(r, "nvda_supply_commitments_usd_bn")
    row("S3", "Nvidia supply and capacity commitments", f"${c.iloc[-1]:.0f}B ({c.index[-1]})" if len(c) else "n/a",
        "lower than the previous quarter-end", None if len(c) < 2 else bool(c.iloc[-1] < c.iloc[-2]),
        "v1.3; " + " -> ".join(f"{x:.0f}" for x in c.values) if len(c) else "v1.3")
    v, d = latest("provisions_pct_revenue")
    row("S4", "Nvidia inventory and commitment provisions / revenue", "n/a" if v is None else f"{v:.1%} ({d})",
        f"> {S4_PROVISIONS:.0%}", None if v is None else v > S4_PROVISIONS, "v1.3; 2022 downturn up to 8.5%; Apr 2025 export charge 5.2%")

    # v1.4 (2 Dec 2026): market prices
    mkt = mkt or {}
    a = mkt.get("ar_shift")
    row("M1", "AI basket absorption ratio, standardised shift", "n/a" if a is None else f"{a:+.2f} ({mkt['ar_date']})",
        f">= +{M1_AR_SHIFT:.1f}", None if a is None else a >= M1_AR_SHIFT, "v1.4; 12 names, k=2 (Kritzman et al. 2011)")
    dd = mkt.get("crwv_dd")
    row("M2", "CoreWeave distance to default (Merton)", "n/a" if dd is None else f"{dd:.2f} ({mkt['crwv_dd_date']})",
        f"< {M2_CRWV_DD:.1f}", None if dd is None else dd < M2_CRWV_DD, "v1.4; peak 1.63 (Jun 2026)")

    # v1.5 (4 Dec 2026): long-history analogues, tested in history.py
    for code, (col, desc, evidence) in H_LIGHTS.items():
        x = hist[col].dropna() if hist is not None and col in hist else pd.Series(dtype=float)
        row(code, desc, f"{'on' if x.iloc[-1] == 1 else 'off'} ({x.index[-1]:%Y-%m})" if len(x) else "n/a",
            "on", None if not len(x) else bool(x.iloc[-1] == 1), "v1.5; " + evidence)
    return pd.DataFrame(out)


def easing(r: pd.DataFrame, ret: pd.DataFrame | None = None, openai: pd.DataFrame | None = None) -> pd.DataFrame:
    """v1.6 easing lights on the latest readings: 'easing', 'STRESS', 'neither' or 'waiting for data'."""
    out = []
    def row(code, latest, ease_if, stress_if, ease, stress, note=""):
        status = ("waiting for data" if ease is None and stress is None else
                  "STRESS" if stress else "easing" if ease else "neither")
        sig, block, twin = X_LIGHTS[code]
        out.append(dict(code=code, signal=sig, latest=latest, easing_if=ease_if, stress_if=stress_if,
                        status=status, block=block, stress_twin=twin, note=note))

    v, pr = series(r, "cbre_vacancy_pct"), series(r, "cbre_preleased_pct")
    if len(v) and len(pr):
        row("X1", f"vacancy {v.iloc[-1]:.1f}%, preleased {pr.iloc[-1]:.1f}% ({v.index[-1]})",
            f"vacancy < {X1_VACANCY[0]:.0f}% and preleased >= {X1_PRELEASED[0]:.0f}%",
            f"vacancy > {X1_VACANCY[1]:.0f}% or preleased < {X1_PRELEASED[1]:.0f}%",
            v.iloc[-1] < X1_VACANCY[0] and pr.iloc[-1] >= X1_PRELEASED[0],
            v.iloc[-1] > X1_VACANCY[1] or pr.iloc[-1] < X1_PRELEASED[1], "half-yearly")
    else:
        row("X1", "n/a", "", "", None, None)

    h = series(r, "gpu_h100_usd_hr")
    drops = [s.iloc[-1] / s.iloc[-4] - 1 for s in (h, series(r, "gpu_b200_usd_hr")) if len(s) >= 4]
    if len(h):
        trip = bool(drops) and min(drops) <= GPU_DROP
        row("X2", f"H100 ${h.iloc[-1]:.2f} ({h.index[-1]})", f"H100 >= ${X2_H100_FLOOR:.2f} and no T3 trip",
            "T3 trips", (h.iloc[-1] >= X2_H100_FLOOR) and not trip, trip,
            "" if drops else "3-month change needs 4 monthly readings")
    else:
        row("X2", "n/a", "", "", None, None)

    comps = ("azure", "gcloud", "aws")
    rev = {c: series(r, f"cloud_{c}_rev_usd_bn") for c in comps}
    yoy = {c: series(r, f"cloud_{c}_yoy_pct") for c in comps}
    dates = sorted(set.intersection(*(set(rev[c].index) & set(yoy[c].index) for c in comps)))
    g = [(sum(rev[c][d] for c in comps) / sum(rev[c][d] / (1 + yoy[c][d] / 100) for c in comps) - 1) * 100 for d in dates]
    if g:
        row("X3", f"{g[-1]:+.1f}% y/y ({dates[-1]})", f">= +{X3_GROWTH[0]:.0f}%",
            f"< +{X3_GROWTH[1]:.0f}% two quarters running", g[-1] >= X3_GROWTH[0],
            len(g) >= 2 and g[-1] < X3_GROWTH[1] and g[-2] < X3_GROWTH[1], "prior year = revenue / (1 + reported growth)")
    else:
        row("X3", "n/a", "", "", None, None)

    x = series(r, "msft_rpo_ex_openai_yoy_pct")
    row("X4", f"{x.iloc[-1]:+.0f}% y/y ({x.index[-1]})" if len(x) else "n/a", f">= +{X4_GROWTH[0]:.0f}%",
        f"< +{X4_GROWTH[1]:.0f}%", (x.iloc[-1] >= X4_GROWTH[0]) if len(x) else None,
        (x.iloc[-1] < X4_GROWTH[1]) if len(x) else None, "not disclosed: void, not stress")

    sp, tk = series(r, "openrouter_spend_2q_growth_pct"), series(r, "openrouter_tokens_2q_growth_pct")
    row("X5", f"spend {sp.iloc[-1]:+.0f}%, tokens {tk.iloc[-1]:+.0f}% over 2 quarters ({sp.index[-1]})" if len(sp) and len(tk) else "n/a",
        f"spend >= +{X5_SPEND:.0f}%", "spend <= 0 while tokens grow",
        (sp.iloc[-1] >= X5_SPEND) if len(sp) else None,
        (sp.iloc[-1] <= 0 and tk.iloc[-1] > 0) if len(sp) and len(tk) else None, "information only: thin source")

    q4 = None
    if openai is not None and len(openai):
        m = openai[(openai["item"] == "revenue") & (openai["period"] == "2026Q4") & (openai["kind"] == "actual")]
        q4 = float(m.value_usd_bn.astype(float).iloc[-1]) if len(m) else None
    row("X6", f"${q4:.1f}B (2026Q4)" if q4 is not None else "n/a (Oct-Dec 2026 not yet reported)",
        f">= ${X6_REVENUE[0]:.1f}B", f"< ${X6_REVENUE[1]:.1f}B",
        None if q4 is None else q4 >= X6_REVENUE[0], None if q4 is None else q4 < X6_REVENUE[1])

    a = series(r, "btos_ai_use_pct")
    a.index = pd.to_datetime(a.index)
    same = a[a.index >= pd.Timestamp(X7_WORDING_SINCE)] if len(a) and a.index[-1] >= pd.Timestamp(X7_WORDING_SINCE) else a
    old = same[same.index <= a.index[-1] - pd.Timedelta(days=350)] if len(a) else a
    ch = (a.iloc[-1] - old.iloc[-1]) if len(old) else None
    row("X7", f"{a.iloc[-1]:.1f}% ({a.index[-1].date()})" + (f", {ch:+.1f} pts in a year" if ch is not None else "") if len(a) else "n/a",
        f"+{X7_POINTS[0]:.0f} pts in 12 months", f"< +{X7_POINTS[1]:.0f} pt in 12 months",
        None if ch is None else ch >= X7_POINTS[0], None if ch is None else ch < X7_POINTS[1],
        "" if ch is not None else "needs readings a year apart on the same question wording")

    lag = ret.incremental_8q_lag4.dropna() if ret is not None and "incremental_8q_lag4" in ret else pd.Series(dtype=float)
    row("X8", f"{lag.iloc[-1]:.1%} ({lag.index[-1]})" if len(lag) else "n/a", f">= {X8_RETURN[0]:.0%}",
        f"< {X8_RETURN[1]:.0%}", (lag.iloc[-1] >= X8_RETURN[0]) if len(lag) else None,
        (lag.iloc[-1] < X8_RETURN[1]) if len(lag) else None, "E2's measure with capital lagged a year")
    return pd.DataFrame(out)


if __name__ == "__main__":
    r = load_csv(os.path.join(ROOT, "reported", "watchlist_readings.csv"))
    r = refresh_filed(r)
    g = load_csv(os.path.join(ROOT, "reported", "capex_guidance.csv"))
    ret = returns_combined()
    e = evaluate(r, g, earnings_panel(), ret, seller_panel(), market_readings(), history_readings())
    x = easing(r, ret, load_csv(os.path.join(ROOT, "reported", "openai.csv")))
    ce = os.path.join(ROOT, "reported", "credit_events.csv")
    y = structure(r, load_csv(ce) if os.path.exists(ce) else None, bdc_discount())
    import staleness                              # R028: as-of dates, and "stale" for inputs too old to count
    _, fresh, ref_day = staleness.run(ROOT)
    e, x, y = (staleness.annotate(t, fresh) for t in (e, x, y))
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    e.to_csv(os.path.join(ROOT, "results", "watchlist_status.csv"), index=False)
    x.to_csv(os.path.join(ROOT, "results", "watchlist_easing.csv"), index=False)
    y.to_csv(os.path.join(ROOT, "results", "watchlist_structure.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70)
    import snapshot
    print(f"data snapshot: {snapshot.current() or 'none matches data/ (run: python src/snapshot.py make)'}")
    print(f"thresholds pre-registered {PREREGISTERED_ON} (v1); E1a/E1b added {V11_ON} (v1.1); E2 added {V12_ON} (v1.2); S1-S4 added {V13_ON} (v1.3); M1-M2 added {V14_ON} (v1.4); H1-H4 added {V15_ON} (v1.5)\n")
    print(e.to_string(index=False))
    print(f"\n{(e.status == 'TRIPPED').sum()} tripped, {(e.status == 'clear').sum()} clear, {(e.status == 'waiting for data').sum()} waiting, "
          f"{(e.status == 'stale').sum()} stale (inputs older than allowed on {ref_day}; see results/staleness.csv)")
    print(f"\nEasing lights (v1.6, {V16_ON}): favour F1 when 'easing', F2 when 'STRESS'\n")
    print(x.drop(columns=["stress_twin"]).to_string(index=False))
    print(f"\n{(x.status == 'easing').sum()} easing, {(x.status == 'STRESS').sum()} stress, "
          f"{(x.status == 'neither').sum()} neither, {(x.status == 'waiting for data').sum()} waiting")
    print(f"\nCredit-structure lights (v1.7, {V17_ON}): favour F3 when 'STRESS', F2 when 'easing'\n")
    print(y.to_string(index=False))
