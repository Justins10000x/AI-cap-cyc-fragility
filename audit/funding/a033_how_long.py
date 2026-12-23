"""A033 (audit, exploratory): attack on X051 (src/closed_window.py), 23 Dec 2026. Read-only. python -B audit/funding/a033_how_long.py
X051 asks who can pay for ONE year. This recomputes its inputs a different way (year to date + last full year - year to date a year ago), then asks HOW LONG each lasts,
sizes what it leaves out (stakes in the labs, leases that start), and bounds how much of the giants' cash flow rests on labs that live on new money.
CONFLICT: the audit is Claude, made by Anthropic, which is in part 4. Its figures are through relays of its filings; Astra is asked to check them.
Outside inputs (read 23 Dec 2026): Amazon 10-Q to 30 Sep 2026: 'acquisitions, non-marketable investments and other' $65.2B in twelve months, $50.0B of it OpenAI stock in 2026; $15-20B still
drawable by Anthropic. Alphabet 10-Q: non-marketable securities bought $24.2B in nine months. Anthropic: cash and short-term investments about $131.8B at 30 Sep plus about $117B net from the
November offering and placement; $70.7B of commitments due in twelve months; operating cash flow +$6.6B in nine months. OpenAI (The Information, WSJ, via relays, not filed): cash over $100B
or over $130B at 30 Sep; burn about $45B in 2026 and $40B planned for 2027, on revenue tripling to $105B."""
import json, sys, datetime as D; sys.path.insert(0, "src"); import csv
out = []; P = lambda s="": (out.append(s), print(s))
CO = {"Microsoft": ("msft", "PaymentsToAcquirePropertyPlantAndEquipment"), "Alphabet": ("googl", "PaymentsToAcquirePropertyPlantAndEquipment"), "Amazon": ("amzn", "PaymentsToAcquireProductiveAssets"), "Meta": ("meta", "PaymentsToAcquirePropertyPlantAndEquipment"), "Oracle": ("orcl", "PaymentsToAcquirePropertyPlantAndEquipment"), "CoreWeave": ("crwv", "PaymentsToAcquirePropertyPlantAndEquipment")}
d = D.date.fromisoformat
def flows(f, tag): return {(d(x["start"]), d(x["end"])): x["val"] / 1e9 for x in sorted(f.get(tag, {}).get("units", {}).get("USD", []), key=lambda x: x["filed"]) if "start" in x}
def ttm(v, end):
    """Twelve months to `end` = year to date + last full year - the same year to date a year before."""
    ytd = {k: x for k, x in v.items() if k[1] == end}; s = min(ytd, default=None)
    if s is None: return None
    n = (end - s[0]).days
    if n > 350: return v[s]
    fy = next((x for k, x in v.items() if abs((k[1] - s[0]).days) <= 3 and (k[1] - k[0]).days > 350), None); py = next((x for k, x in v.items() if abs((k[1] - end).days + 365) <= 4 and abs((k[1] - k[0]).days - n) <= 4), None)
    return None if fy is None or py is None else v[s] + fy - py
X = {r["company"]: {k: float(r[k]) for k in ("cash_flow", "liquid", "due", "dividends", "own_money", "spending", "covered", "at_risk")} | {"end": d(r["as_of"])} for r in csv.DictReader(open("results/closed_window.csv"))}
F = {c: json.load(open(f"data/{k}_companyfacts.json"))["facts"]["us-gaap"] for c, (k, _) in CO.items()}
P("1. X051's inputs, recomputed another way"); S12 = {}
for c, (k, t) in CO.items():
    e = X[c]["end"]; o = ttm(flows(F[c], "NetCashProvidedByUsedInOperatingActivities"), e); S12[c] = ttm(flows(F[c], t), e); m = X[c]
    own = max(0, m["cash_flow"] + .75 * m["liquid"] - m["due"] - m["dividends"]); P(f"   {c:9s} cash flow {o:6.1f} (theirs {m['cash_flow']:6.1f}); own money {own:6.1f} ({m['own_money']:6.1f}); covered {own/m['spending']:.2f} ({m['covered']:.2f}); spending, twelve months {S12[c]:.0f}, latest quarter x 4 {m['spending']:.0f}")
P("2. How long the money lasts, keeping 25% of the cash. One year flatters: it spends a pile of cash that isn't there the next year")
def years(c, spend, go=0., gs=0.):
    m = X[c]; cash = .75 * m["liquid"]; o, s = m["cash_flow"], spend
    for q in range(1, 41):
        o *= (1 + go) ** .25; s *= (1 + gs) ** .25; cash += (o - s - m["dividends"] - m["due"]) / 4
        if cash < 0: return q / 4
    return None
show = lambda y: "10+" if y is None else f"{y:.2g}" if y > .25 else "under 0.3"
CASES = (("flat, latest pace", "spending", 0, 0), ("flat, last year's pace", "ttm", 0, 0), ("spending +30%, cash flow +20% a year", "spending", .2, .3), ("spending +15%, cash flow +20%", "spending", .2, .15))
P("   " + " " * 10 + " | ".join(n for n, *_ in CASES))
for c in CO: P(f"   {c:9s} " + " | ".join(f"{show(years(c, X[c]['spending'] if w == 'spending' else S12[c], a, b)):>{len(n)}s}" for n, w, a, b in CASES) + "   years")
P("   Year by year, flows only (cash flow less dividends, over spending at the latest pace): " + ", ".join(f"{c} {(X[c]['cash_flow']-X[c]['dividends'])/X[c]['spending']:.2f}" for c in CO))
G = ("Microsoft", "Alphabet", "Amazon", "Meta"); P(f"   the four giants on flows alone {sum(X[c]['cash_flow']-X[c]['dividends'] for c in G)/sum(X[c]['spending'] for c in G):.2f}; with a year of cash {sum(X[c]['own_money'] for c in G)/sum(X[c]['spending'] for c in G):.2f}")
P("3. What X051 leaves out")
m = X["Amazon"]; P(f"   Stakes in the labs: Amazon put $65.2B into these in twelve months, over half of the $124B it raised. If it had to keep going, covered falls from {m['covered']:.2f} to {m['own_money']/(m['spending']+65.2):.2f}. It doesn't: OpenAI's $50B is fully paid. Still drawable by Anthropic: $15-20B")
for c in CO:
    v = [ttm(flows(F[c], t), X[c]["end"]) for t in ("RightOfUseAssetObtainedInExchangeForOperatingLeaseLiability", "RightOfUseAssetObtainedInExchangeForFinanceLeaseLiability")]
    if any(v): r = sum(x or 0 for x in v); P(f"   Leases begun in twelve months, {c}: ${r:.0f}B. First-year rent on as much again, starting evenly: about ${r*.119*.5:.1f}B")
P("4. How much of the giants' cash rests on labs that need new money")
six = sum(X[c]["cash_flow"] for c in CO)
P(f"   Anthropic: cash of about ${131.8+117:.0f}B against $70.7B of commitments due in a year, {(131.8+117)/70.7:.1f} years even with no revenue; it brings in more cash than it spends")
for cash in (100, 130):
    P(f"   OpenAI with ${cash}B: " + ", ".join(f"{cash/b:.1f} years at a burn of ${b}B" for b in (40, 45, 75)) + " (75 = 2027 revenue doubles, not triples, with spending as planned)")
P(f"   So at most OpenAI's burn, about $45B a year, is paid with new money: {45/six:.0%} of the six's ${six:.0f}B of cash flow, and not at risk for one to three years")
open("audit/funding/a033_output.txt", "w").write("\n".join(out) + "\n")
P("5. 'Own money' includes borrowed cash, so borrowing raises the score. The giants, by quarter: X051's rule, and flows alone (cash flow less dividends, over spending)")
import closed_window as cw, pandas as pd
PN = {c: cw.panel(CO[c][0]) for c in G}; rows = []
for q in pd.date_range("2022-12-31", "2026-09-30", freq="QE"):
    z = [p[:q].tail(4) for p in PN.values()]
    if any(len(t) < 4 or t.index[-1] != q for t in z): continue
    cf4 = sum(t.ocf.sum() - t.dividends.fillna(0).sum() for t in z); lat = 4 * sum(t.capex.iloc[-1] for t in z); yr = sum(t.capex.sum() for t in z)
    own = [cw.fund(p[:q], **cw.CENTRAL) for p in PN.values()]; rows.append((str(q.to_period("Q")), sum(o["own_money"] for o in own) / lat if all(own) else None, cf4 / lat, cf4 / yr, sum(t.liquid.iloc[-1] for t in z)))
for q, a, b, c_, l in rows[-12:]: P(f"   {q}: X051 {'n/a ' if a is None else f'{a:.2f}'}; flows over latest pace {b:.2f}; flows over the year's spending {c_:.2f}; liquid funds ${l:.0f}B")
g = PN["Alphabet"].tail(4); r = (g.fin + g.dividends.fillna(0) + g.buybacks.fillna(0)).sum(); m = X["Alphabet"]
P(f"   Alphabet raised ${r:.0f}B in the year and holds ${m['liquid']:.0f}B. Without that money its covered is {(m['own_money']-.75*r)/m['spending']:.2f}, not {m['covered']:.2f}; Amazon's {(X['Amazon']['own_money']-.75*min(124.1, X['Amazon']['liquid']))/X['Amazon']['spending']:.2f}, not {X['Amazon']['covered']:.2f}")
open("audit/funding/a033_output.txt", "w").write("\n".join(out) + "\n")
