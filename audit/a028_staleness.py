"""R028 prototype (audit-built, so not independently checked): how old is every light's input?
For each registered light, the inputs it reads, the as-of date of the newest observation in each, the
age against the snapshot date, and a status:
  OK       newest observation within the input's allowed age
  STALE    older than allowed: a download failed, or a by-hand reading was not entered
  MISSING  the file or indicator does not exist
Allowed ages follow each series' publication cadence plus its usual lag (stated below). A light is
as fresh as its stalest required input. Read-only; run from the repo root:
    python audit/a028_staleness.py  ->  audit/a028_staleness_output.txt
"""
import csv, glob, json, os
from datetime import date, timedelta

SNAP = sorted(os.path.basename(p)[:-5] for p in glob.glob("data_manifests/2*.json") if "partial" not in p)[-1]
TODAY = date(int(SNAP[:4]), int(SNAP[4:6]), int(SNAP[6:8]))

def d(s):
    s = s.strip()
    if len(s) == 7: s += "-01"
    return date.fromisoformat(s[:10])

def csv_last(path, col=0):
    if not os.path.exists(path): return None
    rows = [r for r in csv.reader(open(path, encoding="utf-8")) if r]
    vals = []
    for r in rows[1:]:
        try: vals.append(d(r[col]))
        except Exception: pass
    return max(vals) if vals else None

def facts_last(path):
    """Newest period end among 10-Q/10-K facts, and the filing date that carried it."""
    if not os.path.exists(path): return None
    g = json.load(open(path))["facts"].get("us-gaap", {})
    best = None
    for tag in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "OperatingIncomeLoss",
                "NetIncomeLoss", "Assets"):
        for u in g.get(tag, {}).get("units", {}).get("USD", []):
            if u.get("form") in ("10-Q", "10-K"):
                e = d(u["end"])
                if best is None or e > best: best = e
    return best

REP = {}
for r in csv.DictReader(open("reported/watchlist_readings.csv", encoding="utf-8")):
    try:
        k = r["indicator"]; v = d(r["date"])
        REP[k] = max(REP.get(k, v), v)
    except Exception: pass
GPU = csv_last("reported/gpu_rent_history.csv", 1)

# input -> (as-of date, allowed age in days, why)
def price(t): return (csv_last(f"data/{t}_us_d.csv"), 5, "daily close")
def facts(c): return (facts_last(f"data/{c}_companyfacts.json"), 135, "quarterly filing: quarter end + ~45 days to file + 90")
def rep(k, age, why): return (REP.get(k), age, why)
def fred(f, age, why): return (csv_last(f"data/{f}"), age, why)

BASKET = ["nvda", "amd", "avgo", "tsm", "asml", "amat", "mu", "msft", "googl", "amzn", "meta", "orcl"]
LIGHTS = {
    "T2": {"TSMC monthly revenue (reported)": rep("tsmc_revenue_yoy_pct", 45, "monthly, posted by the 10th")},
    "T3/X2/C1": {"GPU rents (reported)": rep("gpu_h100_usd_hr", 45, "monthly"),
                 "GPU rent history": (GPU, 45, "monthly")},
    "T4": {"DRAM price forecast (reported)": rep("dram_next_quarter_price_change_low_pct", 45, "TrendForce monthly")},
    "T5": {f"{c} backlog (filed)": facts(c) for c in ("msft", "googl", "orcl", "crwv")},
    "T6a": {"CoreWeave 5y CDS (reported)": rep("crwv_cds_5y_bp", 10, "daily market quote, entered by hand")},
    "T6b/B11": {"US high-yield OAS (FRED)": fred("hy_spread.csv", 5, "daily")},
    "T7/S1-S4": {"Nvidia filings": facts("nvda")},
    "T9": {"CoreWeave filings": facts("crwv")},
    "E1a/E1b/E2/X8": {f"{c} filings": facts(c) for c in ("msft", "googl", "amzn", "meta", "orcl")},
    "M1": {f"{t} close": price(t) for t in BASKET},
    "M2": {"CoreWeave close": price("crwv"), "CoreWeave filings": facts("crwv")},
    "H1": {"core capex orders (FRED, monthly, dated month start)": fred("hist_orders_core_capex.csv", 80, "monthly, ~4-week lag")},
    "H2": {"Baa - 10y spread (FRED)": fred("hist_baa_spread.csv", 5, "daily")},
    "H3": {"IT equipment investment (BEA, dated quarter start)": fred("hist_invest_info_equipment.csv", 200, "quarterly, ~2-month lag")},
    "H4": {"corporate profits (BEA, dated quarter start)": fred("hist_corporate_profits.csv", 270, "quarterly, ~3-month lag"),
           "IT equipment investment": fred("hist_invest_info_equipment.csv", 200, "quarterly")},
    "X1": {"CBRE vacancy (reported)": rep("cbre_vacancy_pct", 250, "half-yearly, ~2-month lag")},
    "X3": {"cloud revenue (reported)": rep("cloud_azure_yoy_pct", 135, "quarterly")},
    "X4": {"Microsoft backlog ex OpenAI (reported)": rep("msft_rpo_ex_openai_yoy_pct", 135, "quarterly, when stated")},
    "X7": {"BTOS AI use (reported)": rep("btos_ai_use_pct", 21, "biweekly")},
    "Y3": {"SoftBank 5y CDS (reported)": rep("softbank_cds_5y_bp", 10, "daily market quote, entered by hand")},
    "Y5": {**{f"{b} filings": facts(f"bdc_{b}") for b in ("arcc", "obdc", "bxsl")},
           **{f"{b} close": price(b) for b in ("arcc", "obdc", "bxsl")}},
    "(other) FX for the census": {f: fred(f, 5, "daily") for f in ("fx_usd_per_eur.csv", "fx_usd_per_gbp.csv", "fx_jpy_per_usd.csv")},
    "(other) Fed funds": {"FEDFUNDS (dated month start)": fred("fedfunds.csv", 62, "monthly")},
    "(other) EBP (History v2)": {"excess bond premium": fred("hist_ebp.csv", 75, "monthly")},
}
out = [f"Snapshot {SNAP}: input ages against {TODAY}", ""]
summary = []
for light, ins in LIGHTS.items():
    worst = "OK"
    lines = []
    for name, (asof, allowed, why) in ins.items():
        if asof is None: st, age = "MISSING", None
        else:
            age = (TODAY - asof).days
            st = "OK" if age <= allowed else "STALE"
        if st != "OK": worst = "MISSING" if st == "MISSING" or worst == "MISSING" else "STALE"
        lines.append(f"    {st:7} {name}: as of {asof or '-'}, age {age if age is not None else '-'} d, allowed {allowed} d ({why})")
    out.append(f"{light:28} {worst}")
    out += lines if worst != "OK" else []
    summary.append((light, worst))
out += ["", "Lights with a stale or missing input: " + ", ".join(l for l, w in summary if w != "OK")]
txt = "\n".join(out)
open("audit/a028_staleness_output.txt", "w").write(txt + "\n")
print(txt)
