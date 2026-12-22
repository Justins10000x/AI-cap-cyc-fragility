"""A026 step 4: the audit's N-PORT reader against research's, holding by holding (2026 Q3). Read-only. Run after both were written.
    python -B audit/holders/a026_compare.py    -> audit/holders/a026_compare_output.txt"""
import csv, os, re, sys; sys.path.insert(0, "src"); import bond_holders as b
h = b.holdings("data/nport/2026q3_nport.zip"); h = h[~h.derivative]
M = {r["HOLDING_ID"]: r for r in csv.DictReader(open("audit/holders/a026_holdings.csv", encoding="utf-8"))}; out = []; P = lambda x="": (out.append(x), print(x))
def why(r):
    t = f"{r.issuer} {r.title}".lower()
    if re.search(r"vantage|databank|related|landlord|data ?cent", t): return "a landlord's debt on a site leased to Oracle, not Oracle's own"
    if str(r.cusip).startswith("6840C3") or r.category in ("STIV", "ABS-APCP") or " cp " in t: return "Oracle's short-term paper"
    if (r.value or 0) < 0: return "short positions"
    if r.category == "LON" or "t/l" in t: return "a loan the audit's name rule missed"
    return f"other ({r.category})"
for w, n in (("Oracle", "orcl"), ("CoreWeave", "crwv")):
    x = h[h.node == n]; ids = set(x.holding_id); mine = {k: r for k, r in M.items() if r["issuer"] == w}
    P(f"{w}: research ${x.value.sum()/1e9:.2f}B in {x.fund_id.nunique()} funds; audit ${sum(float(r['CURRENCY_VALUE']) for r in mine.values())/1e9:.2f}B; {len(ids & set(mine))} holdings in both; audit only {len(set(mine)-ids)}")
    y = x[~x.holding_id.isin(set(mine))].copy(); y["why"] = [why(r) for r in y.itertuples()]
    for k, g in sorted(y.groupby("why"), key=lambda t: -abs(t[1].value.sum())):
        P(f"   research only, {k}: {len(g)} holdings, ${g.value.sum()/1e9:.3f}B value, ${g.principal.sum()/1e9:.3f}B face. Largest: " + "; ".join(f"{r.issuer[:40]} | {r.title[:40]} | {r.fund[:30]} | {r.value/1e6:.0f}M" for r in g.sort_values("value", ascending=False).head(3).itertuples()))
open("audit/holders/a026_compare_output.txt", "w").write("\n".join(out) + "\n")
