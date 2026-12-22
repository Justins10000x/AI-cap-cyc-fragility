"""
staleness.py -- R028: how old is each light's input, and is it too old to count?

The audit's prototype (audit/a028_staleness.py, session 16) showed that a failed download or a by-hand
reading not entered leaves a light showing an old value as if it were current. This module is research's
build of R028 (audit/r024_r029_proposals.md):
  1. every row of the watch-list tables carries `as_of`, the period end of its newest input;
  2. a light with any required input older than its allowed age reads "stale" (its computed status is
     kept in `status_if_current`);
  3. refresh.py prints and saves the stale and missing inputs (results/staleness.csv);
  4. in the update, a stale light counts as no_reading (blocks.NO_READING), and blocks.py lists them.

Dates are period ends, not period starts: a monthly reading "2026-11" is as of 30 Nov, a FRED monthly
value dated 2026-10-01 is as of 31 Oct, a quarterly one dated at the quarter's start is as of its end.
Allowed ages run from that period end to when the *next* reading should have arrived, plus a few days'
grace, so the newest published reading is never stale while its successor isn't due:
    daily close 5 d; daily quote entered by hand 10 d; monthly posted by the 10th 46 d; H2's monthly mean
    of a daily series 36 d from the last month the file covers;
    biweekly BTOS 25 d; monthly FRED orders 66 d; monthly EBP 80 d; Fed funds 40 d;
    each company's filings: its own gap last year + 7 d (filing_age; 150 d without one); BEA IT investment 140 d; BEA corporate profits 200 d; half-yearly CBRE 260 d.
Three corrections to the prototype: monthly readings dated at the month's end (TSMC November is current
until December's is due, about 10 Jan); T6b reads the newer of the FRED file and a by-hand reading of the
same series, as the light itself does; and X4, disclosed only when Microsoft states it, reads
"not disclosed" when Microsoft has filed a later quarter without stating it (void under X4's rule, which
also counts as no_reading), not stale. Event lights (T1a-c, T8, X6, Y1, Y2, Y4, Y6, Y8) have no
cadence and are never stale. The reference date is the current data snapshot's.

    python src/staleness.py         # -> results/staleness.csv, and the stale lights
"""
from __future__ import annotations
import calendar
import csv
import glob
import json
import os
import re
from datetime import date, datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("DATA_DIR", os.path.join(ROOT, "data"))
OUT = os.path.join(ROOT, "results", "staleness.csv")
AGE = {"close": 5, "by_hand_daily": 10, "monthly_by_10th": 46, "biweekly": 25, "fred_orders": 66, "ebp": 80,
       "fedfunds": 40, "quarterly_filing": 150, "bea_it": 140, "bea_profits": 200, "half_yearly": 260, "fred_daily": 5,
       "monthly_mean": 36}
BASKET = ["nvda", "amd", "avgo", "tsm", "asml", "amat", "mu", "msft", "googl", "amzn", "meta", "orcl"]


def month_end(y: int, m: int) -> date:
    return date(y, m, calendar.monthrange(y, m)[1])


def period_end(s: str, kind: str = "day") -> date | None:
    """'2026-11' -> 30 Nov; '2026-10-01' with kind month_start -> 31 Oct; quarter_start -> quarter's end."""
    s = str(s).strip()
    try:
        if len(s) == 7:
            return month_end(int(s[:4]), int(s[5:7]))
        d = date.fromisoformat(s[:10])
    except ValueError:
        return None
    if kind == "month_start":
        return month_end(d.year, d.month)
    if kind == "quarter_start":
        m = d.month + 2
        return month_end(d.year + (m > 12), (m - 1) % 12 + 1)
    return d


def read_on(source: str, month: str) -> date | None:
    """The day a month-to-date reading was taken, from its source text ('month to date to 18 Dec')."""
    m = re.search(r"month to date to (\d{1,2}) ([A-Z][a-z]{2})", source)
    return datetime.strptime(f"{m[1]} {m[2]} {month[:4]}", "%d %b %Y").date() if m else None


def reported(path: str) -> dict:
    out = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        e = period_end(r["date"])
        taken = read_on(r.get("source") or "", r["date"])
        e = min(e, taken) if e and taken else e          # a part-month is as old as the day it was read (A021)
        if e and (r["indicator"] not in out or e > out[r["indicator"]]):
            out[r["indicator"]] = e
    return out


def csv_last(path: str, col: int = 0, kind: str = "day", value_col: int | None = 1) -> date | None:
    """Newest date in a CSV with a non-empty value (FRED writes '.' for missing days)."""
    if not os.path.exists(path):
        return None
    best = None
    for r in list(csv.reader(open(path, encoding="utf-8")))[1:]:
        if not r or (value_col is not None and (len(r) <= value_col or r[value_col].strip() in ("", "."))):
            continue
        e = period_end(r[col], kind)
        if e and (best is None or e > best):
            best = e
    return best


def last_complete_month(d: date | None) -> date | None:
    """The last month end a daily file covers: H2 reads monthly means, so a file to 4 Dec makes the
    November reading complete and current until December's mean is due."""
    if d is None:
        return None
    end = month_end(d.year, d.month)
    if d >= end:
        return end
    return month_end(d.year - (d.month == 1), 12 if d.month == 1 else d.month - 1)


def facts_last(path: str) -> date | None:
    """Newest 10-Q or 10-K period end in an SEC company-facts file."""
    if not os.path.exists(path):
        return None
    g = json.load(open(path))["facts"].get("us-gaap", {})
    best = None
    for tag in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "OperatingIncomeLoss", "Assets",
                "InvestmentOwnedAtFairValue"):
        for u in g.get(tag, {}).get("units", {}).get("USD", []):
            if u.get("form") in ("10-Q", "10-K"):
                e = period_end(u["end"])
                if e and (best is None or e > best):
                    best = e
    return best


def filing_age(path: str) -> int:
    """Allowed age of a company's newest filed quarter: last year, days from the same quarter's end to the
    filing that carried the next one, plus 7 (A021). The general 150 days without that history."""
    if not os.path.exists(path):
        return AGE["quarterly_filing"]
    first = {}
    g = json.load(open(path))["facts"].get("us-gaap", {})
    for u in g.get("Assets", {}).get("units", {}).get("USD", []):
        if u.get("form") in ("10-Q", "10-K"):
            e, f = period_end(u["end"]), period_end(u["filed"])
            if e and f and (f - e).days < 100:             # the filing for that quarter, not a later comparative
                first[e] = min(f, first.get(e, f))
    if not first:
        return AGE["quarterly_filing"]
    ends, last = sorted(first), max(first)
    same = [e for e in ends if abs((last - e).days - 365) <= 20]
    nxt = [e for e in ends if same and 60 <= (e - same[0]).days <= 120]
    return (first[nxt[0]] - same[0]).days + 7 if nxt else AGE["quarterly_filing"]


def inputs(rep: dict, data: str = DATA) -> dict:
    """light -> {input name: (as-of date, allowed age key, required)}."""
    own = lambda c: filing_age(os.path.join(data, f"{c}_companyfacts.json"))
    f = lambda c: (facts_last(os.path.join(data, f"{c}_companyfacts.json")), own(c))
    px = lambda t: (csv_last(os.path.join(data, f"{t}_us_d.csv"), value_col=4), "close")
    r = lambda k, a: (rep.get(k), a)
    hy_file = csv_last(os.path.join(data, "hy_spread.csv"))
    hy = max([x for x in (hy_file, rep.get("us_high_yield_spread_pct")) if x], default=None)
    gpu = {"H100 rent": r("gpu_h100_usd_hr", "monthly_by_10th"), "B200 rent": r("gpu_b200_usd_hr", "monthly_by_10th")}
    filers = {c: f(c) for c in ("msft", "googl", "amzn", "meta", "orcl")}
    return {
        "T2": {"TSMC monthly revenue": r("tsmc_revenue_yoy_pct", "monthly_by_10th")},
        "T3": gpu, "X2": {"H100 rent": gpu["H100 rent"]},
        "T4": {"DRAM contract price forecast": r("dram_next_quarter_price_change_low_pct", "monthly_by_10th")},
        "C1": {**gpu, "DRAM contract price forecast": r("dram_next_quarter_price_change_low_pct", "monthly_by_10th")},
        "T5": {f"{c} backlog": f(c) for c in ("msft", "googl", "orcl", "crwv")},
        "T6": {"CoreWeave 5y CDS": r("crwv_cds_5y_bp", "by_hand_daily"), "US high-yield OAS": (hy, "fred_daily")},
        "T6a": {"CoreWeave 5y CDS": r("crwv_cds_5y_bp", "by_hand_daily")},
        "T6b": {"US high-yield OAS": (hy, "fred_daily")},
        "T7": {"Nvidia filings": f("nvda")}, "S1": {"Nvidia filings": f("nvda")}, "S2": {"Nvidia filings": f("nvda")},
        "S3": {"Nvidia filings": f("nvda")}, "S4": {"Nvidia filings": f("nvda")},
        "T9": {"CoreWeave filings": f("crwv")},
        "E1a": filers, "E1b": filers, "E2": filers, "X8": filers,
        "M1": {f"{t} close": px(t) for t in BASKET},
        "M2": {"CoreWeave close": px("crwv"), "CoreWeave filings": f("crwv")},
        "H1": {"core capital-goods orders": (csv_last(os.path.join(data, "hist_orders_core_capex.csv"), kind="month_start"), "fred_orders")},
        "H2": {"Baa - 10-year spread, monthly mean": (last_complete_month(csv_last(os.path.join(data, "hist_baa_spread.csv"))), "monthly_mean")},
        "H3": {"IT equipment investment": (csv_last(os.path.join(data, "hist_invest_info_equipment.csv"), kind="quarter_start"), "bea_it")},
        "H4": {"corporate profits": (csv_last(os.path.join(data, "hist_corporate_profits.csv"), kind="quarter_start"), "bea_profits"),
               "IT equipment investment": (csv_last(os.path.join(data, "hist_invest_info_equipment.csv"), kind="quarter_start"), "bea_it")},
        "X1": {"CBRE vacancy": r("cbre_vacancy_pct", "half_yearly")},
        "X3": {"cloud revenue growth": r("cloud_azure_yoy_pct", own("msft"))},
        "X4": {"Microsoft backlog ex OpenAI": r("msft_rpo_ex_openai_yoy_pct", own("msft"))},
        "X7": {"BTOS AI use": r("btos_ai_use_pct", "biweekly")},
        "Y3": {"SoftBank 5y CDS": r("softbank_cds_5y_bp", "by_hand_daily")},
        "Y9": {"Oracle 5y CDS": r("orcl_cds_5y_bp", "by_hand_daily")},
        "Y5": {**{f"{b} filings": f(f"bdc_{b}") for b in ("arcc", "obdc", "bxsl")},
               **{f"{b} close": px(b) for b in ("arcc", "obdc", "bxsl")}},
    }


def snapshot_date(root: str = ROOT) -> date:
    try:
        import snapshot
        cur = snapshot.current()
    except Exception:
        cur = None
    if not cur:
        files = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(root, "data_manifests", "2*.json")))
        cur = files[-1] if files else date.today().strftime("%Y%m%d")
    return date(int(cur[:4]), int(cur[4:6]), int(cur[6:8]))


def assess(ins: dict, ref: date, msft_last_quarter: date | None = None) -> tuple:
    """(rows, per-light {code: (as_of, state)}); state is ok, stale, missing or not disclosed. A date after
    today is a data error and raises. A by-hand reading newer than the snapshot has age 0."""
    rows, lights = [], {}
    today = max(ref, date.today() + timedelta(days=1))       # New Zealand is a day ahead of UTC
    for code, d in ins.items():
        states, dates = [], []
        for name, (asof, kind) in d.items():
            if asof is None:
                st, age = "missing", None
            else:
                if asof > today:
                    raise ValueError(f"{code}: {name} is dated {asof}, in the future")
                age = max((ref - asof).days, 0)
                st = "ok" if age <= AGE.get(kind, kind) else "stale"
                if st == "stale" and code == "X4" and msft_last_quarter and msft_last_quarter > asof:
                    st = "not disclosed"
                dates.append(asof)
            states.append(st)
            rows.append(dict(light=code, input=name, as_of=asof.isoformat() if asof else "", age_days=age,
                             allowed_days=AGE.get(kind, kind), state=st))
        worst = next((s for s in ("missing", "stale", "not disclosed") if s in states), "ok")
        lights[code] = (max(dates).isoformat() if dates else "", worst)
    return rows, lights


def run(root: str = ROOT, data: str = DATA, ref: date | None = None) -> tuple:
    rep = reported(os.path.join(root, "reported", "watchlist_readings.csv"))
    ref = ref or snapshot_date(root)
    return assess(inputs(rep, data), ref, facts_last(os.path.join(data, "msft_companyfacts.json"))) + (ref,)


def annotate(df, lights: dict):
    """Add as_of; a light whose input is stale or missing reads 'stale', and one not disclosed reads
    'not disclosed'; the computed status moves to status_if_current."""
    df = df.copy()
    df["status_if_current"] = df["status"]
    df["as_of"] = [lights.get(c, ("", "ok"))[0] for c in df.code]
    st = [lights.get(c, ("", "ok"))[1] for c in df.code]
    df["status"] = ["stale" if s in ("stale", "missing") else "not disclosed" if s == "not disclosed" else cur
                    for s, cur in zip(st, df.status)]
    return df


if __name__ == "__main__":
    rows, lights, ref = run()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["light", "input", "as_of", "age_days", "allowed_days", "state"], lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    bad = {c: s for c, (_, s) in lights.items() if s != "ok"}
    print(f"input ages against the snapshot date {ref}")
    for r in rows:
        if r["state"] != "ok":
            print(f"  {r['light']:4} {r['state']:13} {r['input']}: as of {r['as_of'] or '-'}, age {r['age_days']} d, allowed {r['allowed_days']} d")
    print("lights not current: " + (", ".join(f"{c} ({s})" for c, s in bad.items()) or "none"))
    print(f"wrote {OUT}")
