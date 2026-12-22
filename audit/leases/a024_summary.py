"""A024: what the balance sheets leave out, first reading (audit, 22 Dec 2026). Read-only.
    python -B audit/leases/a024_summary.py     -> audit/leases/a024_output.txt
Inputs: a024_reading.csv (read from the 10-Qs through a page fetch), SEC company facts in snapshot 20261218."""
import csv, json, sys
sys.path.insert(0, "src")
import circular_funding as cf
KEY = {"Microsoft": "msft", "Alphabet": "googl", "Amazon": "amzn", "Meta": "meta", "Oracle": "orcl", "CoreWeave": "crwv"}
R = list(csv.DictReader(open("audit/leases/a024_reading.csv", encoding="utf-8")))
val = lambda c, item, new: next((float(r["usd_bn"]) for r in R if r["company"] == c and r["item"] == item and (r["period"] >= "2026") == new), None)
F = {c: json.load(open(f"data/{k}_companyfacts.json"))["facts"]["us-gaap"] for c, k in KEY.items()}
def tag(c, t, e): return next((u["val"] / 1e9 for u in F[c].get(t, {}).get("units", {}).get("USD", []) if u["end"] == e and "start" not in u), None)
out = []; P = lambda s="": (out.append(s), print(s))
P("1. Cross-check against SEC tags, where one exists")
n = 0
for c, item, e, t in (("Meta","leases_not_commenced","2026-09-30","UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount"),("Meta","leases_not_commenced","2025-09-30","UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount"),
    ("Alphabet","leases_not_commenced","2025-09-30","UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount"),("Meta","purchase_commitments","2026-09-30","ContractualObligation"),("Meta","purchase_commitments","2025-09-30","ContractualObligation"),
    ("Oracle","purchase_commitments","2026-11-30","UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount"),("Oracle","purchase_commitments","2025-11-30","UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount"),("CoreWeave","purchase_commitments","2026-09-30","ContractualObligation")):
    r = float(next(r["usd_bn"] for r in R if (r["company"], r["item"], r["period"]) == (c, item, e))); v = tag(c, t, e); ok = v is not None and abs(v - r) < .06; n += ok
    P(f"   {c:9} {item:22} {e}  read {r:7.1f}  tag {v if v is None else round(v,1)}  {'ok' if ok else 'DIFFERS'}")
rows = [294254,121492,17955,11565,164922,159640,94759,18994]; P(f"   Amazon's table rows sum to {sum(rows)/1e3:.1f}; its tagged total is {tag('Amazon','ContractualObligation','2026-09-30'):.1f}")
P("\n2. Leases signed but not started, against cash flow and the debt already counted ($B)")
mk = {r["node"] + r["quarter_end"]: r for r in csv.DictReader(open("results/census_minsky.csv"))}
# rough present value: level rent over the mid term, starting at the mid delay, at a rate by borrower
T = {"Microsoft": (15, 2.5, .05), "Alphabet": (15, 2, .05), "Amazon": (13, 1.5, .05), "Meta": (18, 3, .055), "Oracle": (17, 1.5, .065), "CoreWeave": (13, 1, .10)}
pvf = lambda y, d, r: (1 - (1 + r) ** -y) / r / y / (1 + r) ** d
P(f"   {'':10}{'year ago':>9}{'now':>8}{'growth':>8}{'x cash flow':>12}{'debt':>8}{'rough PV':>10}")
S = dict(a=0, b=0, ocf=0, ocf0=0, debt=0, pv=0, lo=0, hi=0); five = dict(S)
for c, k in KEY.items():
    a, b = val(c, "leases_not_commenced", False), val(c, "leases_not_commenced", True)
    q = cf.quarterly(cf.load_facts(f"data/{k}_companyfacts.json"), "NetCashProvidedByUsedInOperatingActivities").dropna(); o, o0 = q.iloc[-4:].sum() / 1e9, q.iloc[-8:-4].sum() / 1e9
    d = float([r for kk, r in sorted(mk.items()) if r["node"] == k][-1]["debt_incl_finance_leases"]) / 1e9
    y, w, r = T[c]; pv = b * pvf(y, w, r); lo, hi = b * pvf(y + 3, w + 1, r + .015), b * pvf(y - 3, max(w - 1, 0), r - .01)
    for D in ([S, five] if c != "CoreWeave" else [S]):
        for x, v in zip(("a", "b", "ocf", "ocf0", "debt", "pv", "lo", "hi"), (a, b, o, o0, d, pv, lo, hi)): D[x] += v
    P(f"   {c:10}{a:9.1f}{b:8.1f}{b/a-1:+8.0%}{b/o:12.1f}{d:8.1f}{pv:10.0f}")
P(f"   {'all six':10}{S['a']:9.1f}{S['b']:8.1f}{S['b']/S['a']-1:+8.0%}{S['b']/S['ocf']:12.1f}{S['debt']:8.1f}{S['pv']:10.0f}   (PV range {S['lo']:.0f} to {S['hi']:.0f} on longer/later/dearer and shorter/sooner/cheaper terms)")
P(f"   the five: leases {five['b']/five['a']-1:+.0%} on the year, operating cash flow {five['ocf']/five['ocf0']-1:+.0%} (4 quarters to the latest)")
P(f"\n3. Promises to cover others' data-centre obligations: Alphabet {val('Alphabet','backstops',False):.1f} -> {val('Alphabet','backstops',True):.1f} (plus {val('Alphabet','other_guarantees',True):.1f} of other guarantees); Meta residual value guarantees 28.1 (Dec 2025) -> 41.5. All maxima, not expected losses.")
P("4. Purchase commitments (spending promised, not debt): " + "; ".join(f"{r['company']} {float(r['usd_bn']):.0f}" for r in R if r["item"] == "purchase_commitments" and r["period"] > "2026") + ". Microsoft's was not found in the part read.")
open("audit/leases/a024_output.txt", "w").write("\n".join(out) + "\n")
