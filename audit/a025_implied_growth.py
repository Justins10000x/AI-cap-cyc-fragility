"""R025 prototype (audit-built, so not independently checked): what growth do current prices imply?

A reverse DCF on operating profit, for the five, Nvidia and CoreWeave, from data in the snapshot only.
  EV        = price (latest close) x diluted shares (latest quarter) + debt - cash (latest balance sheet)
  NOPAT0    = trailing-4-quarter operating income x (1 - tax), tax 18%
  years 1-10: NOPAT grows at g; reinvestment = g / RONIC of NOPAT, so cash flow = NOPAT x (1 - g/RONIC)
  terminal  : growth 3% from year 11, new capital earns the cost of capital: TV = NOPAT11 x (1 - 0.03/r) / (r - 0.03)
  solve g so that PV = EV.  Central: r = 9%, RONIC = 20%. Grid: r 8/9/10%, RONIC 15/25%.
Reported beside it: trailing operating-income growth (TTM vs TTM a year earlier).
"Priced in" = the 10-year operating-profit growth rate the price needs. It is a statement about
expectations, not a forecast and not a valuation call. Nothing here is investment advice.
Read-only; run from the repo root:  python audit/a025_implied_growth.py -> audit/a025_output.txt"""
import csv, os, sys
sys.path.insert(0, "src")
import circular_funding as cf

TAX, GT = 0.18, 0.03
COS = ["msft", "googl", "amzn", "meta", "orcl", "nvda", "crwv"]

import glob, json
from datetime import datetime, timedelta
_MAN = sorted(p for p in glob.glob("data_manifests/2*.json") if "partial" not in p)[-1]
_CREATED_UTC = datetime.fromisoformat(json.load(open(_MAN))["created"]) - timedelta(hours=13)  # manifest time is NZDT

def last_close(t):
    """Latest complete session: a row dated the download's US date is intraday if the download came
    before 21:00 UTC, so the prior row is used (research's check of R025, 20 Dec)."""
    rows = list(csv.DictReader(open(f"data/{t}_us_d.csv")))
    if rows[-1]["Date"] == _CREATED_UTC.date().isoformat() and _CREATED_UTC.hour < 21:
        rows = rows[:-1]
    return rows[-1]["Date"], float(rows[-1]["Close"])

def latest(s):
    s = s.dropna()
    return (s.index[-1], float(s.iloc[-1])) if len(s) else (None, None)

def shares(f):
    u = f.get("WeightedAverageNumberOfDilutedSharesOutstanding", {}).get("units", {}).get("shares", [])
    q = [x for x in u if "start" in x and 80 <= (cf.pd.Timestamp(x["end"]) - cf.pd.Timestamp(x["start"])).days <= 100]
    q.sort(key=lambda x: (x["end"], x["filed"]))
    return q[-1]["val"] if q else None

def at(f, tag, end):
    s = cf.instant(f, tag).dropna() if tag in f else None
    return float(s[end]) if s is not None and end in s.index else 0.0

def pv(g, nopat0, r, ronic):
    v, n = 0.0, nopat0
    for t in range(1, 11):
        n *= 1 + g
        v += n * (1 - g / ronic) / (1 + r) ** t
    n11 = n * (1 + GT)
    return v + n11 * (1 - GT / r) / (r - GT) / (1 + r) ** 10

def solve(ev, nopat0, r, ronic):
    if nopat0 <= 0: return None
    lo, hi = -0.3, ronic * 0.999        # growth above RONIC would need reinvestment above earnings
    if ev > pv(hi, nopat0, r, ronic): return float("inf")
    if ev < pv(lo, nopat0, r, ronic): return float("-inf")
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pv(mid, nopat0, r, ronic) < ev else (lo, mid)
    return (lo + hi) / 2


def pv_years(n_years, nopat0, r, ronic, g=0.15):
    v, n = 0.0, nopat0
    for t in range(1, n_years + 1):
        n *= 1 + g
        v += n * (1 - g / ronic) / (1 + r) ** t
    n1 = n * (1 + GT)
    return v + n1 * (1 - GT / r) / (r - GT) / (1 + r) ** n_years

def years_of_15(ev, nopat0, r=0.09, ronic=0.20):
    """Years of 15% growth (RONIC 20%) before the 3% terminal that the EV implies. No ceiling, unlike g."""
    if nopat0 <= 0: return None
    prev = pv_years(0, nopat0, r, ronic)
    if ev <= prev: return 0.0
    for n in range(1, 61):
        cur = pv_years(n, nopat0, r, ronic)
        if cur >= ev: return n - 1 + (ev - prev) / (cur - prev)
        prev = cur
    return float("inf")

EXTRA = []
out = ["Implied 10-year growth in operating profit (reverse DCF; assumptions in the docstring)", "",
       f"{'co':6}{'close':>16}{'EV $B':>9}{'TTM OI $B':>11}{'trail g':>9}{'implied g':>11}  grid r8/9/10 x RONIC15/25"]
agg = {"ev": 0.0, "oi": 0.0, "oi_prev": 0.0}
for c in COS:
    f = cf.load_facts(f"data/{c}_companyfacts.json")
    oi = cf.quarterly(f, "OperatingIncomeLoss").dropna()
    ttm, ttm_prev = oi.iloc[-4:].sum(), oi.iloc[-8:-4].sum()
    bal_end = cf.instant(f, "CashAndCashEquivalentsAtCarryingValue").dropna().index[-1]
    debt, how = 0.0, "none found"
    for tags in (("LongTermDebt",), ("LongTermDebtNoncurrent", "LongTermDebtCurrent"),
                 ("LongTermNotesAndLoans", "NotesPayableCurrent"), ("DebtInstrumentCarryingAmount",)):
        v = sum(at(f, t, bal_end) for t in tags)
        if v > 0:
            debt, how = v, "+".join(tags); break
    debt += at(f, "CommercialPaper", bal_end)
    cash = at(f, "CashCashEquivalentsAndShortTermInvestments", bal_end) or (
        at(f, "CashAndCashEquivalentsAtCarryingValue", bal_end) + max(at(f, "MarketableSecuritiesCurrent", bal_end),
        at(f, "ShortTermInvestments", bal_end), at(f, "AvailableForSaleSecuritiesDebtSecuritiesCurrent", bal_end)))
    day, px = last_close(c)
    sh = shares(f)
    ev = px * sh + debt - cash
    n0 = ttm * (1 - TAX)
    g = solve(ev, n0, 0.09, 0.20)
    grid = [solve(ev, n0, r, ro) for r in (0.08, 0.09, 0.10) for ro in (0.15, 0.25)]
    tr = ttm / ttm_prev - 1 if ttm_prev > 0 else float("nan")
    leases = at(f, "OperatingLeaseLiability", bal_end) + at(f, "FinanceLeaseLiability", bal_end)
    if n0 > 0:
        pvmax = pv(0.20 * 0.999, n0, 0.09, 0.20)
        y, yl = years_of_15(ev, n0), years_of_15(ev + leases, n0)
        EXTRA.append("%-6s EV/PVmax %5.2f   years of 15%% growth implied %5.1f   with leases %5.1f (leases %.0fB)"
                     % (c, ev / pvmax, y, yl, leases / 1e9))
    else:
        EXTRA.append("%-6s n/a (operating income about zero)" % c)
    fmt = lambda x: "n/a" if x is None else (f">{0:.0f}" if False else (">RONIC" if x == float("inf") else ("<-30%" if x == float("-inf") else f"{x:+.0%}")))
    out.append(f"{c:6}{day:>11} {px:>7.2f}{ev/1e9:>9.0f}{ttm/1e9:>11.1f}{tr:>+9.0%}{fmt(g):>11}  "
               + " ".join(fmt(x) for x in grid) + f"   (OI to {oi.index[-1].date()}, debt {debt/1e9:.0f} [{how}], cash {cash/1e9:.0f})")
    if c in ("msft", "googl", "amzn", "meta", "orcl"):
        agg["ev"] += ev; agg["oi"] += ttm; agg["oi_prev"] += ttm_prev
g5 = solve(agg["ev"], agg["oi"] * (1 - TAX), 0.09, 0.20)
out += ["", f"The five combined: EV ${agg['ev']/1e12:.2f}T, TTM operating income ${agg['oi']/1e9:.0f}B, "
        f"trailing growth {agg['oi']/agg['oi_prev']-1:+.0%}, implied 10-year growth " + (f"{g5:+.1%} a year" if g5 is not None else "outside the solver range"),
        "", "Reading: 'implied g' is the yearly operating-profit growth for 10 years that the price needs at a 9% cost",
        "of capital and a 20% return on new capital. Where implied growth is far above what the business can plausibly",
        "deliver, a beat can still disappoint (expectations, not results, set the price)."]
y5 = years_of_15(agg["ev"], agg["oi"] * (1 - TAX))
out += ["", "No-ceiling measures (added after research's check of 20 Dec). In this model implied g cannot exceed",
        "RONIC (20%), so g near 16-20% mostly says how close EV is to the model's maximum value (EV/PVmax near 1).",
        "'Years of 15% growth' has no ceiling: how many years operating profit must grow 15% a year, earning 20% on",
        "new capital, before fading to 3%, for the price to be fair at a 9% cost of capital.", ""] + EXTRA + [
        "the five combined: years of 15%% growth implied %.1f" % y5]
txt = "\n".join(out); open("audit/a025_output.txt", "w").write(txt + "\n"); print(txt)
