"""A026 step 2 (audit): what US funds hold of CoreWeave's and Oracle's debt, and what a failure would cost them. Read-only.
    python3 -B audit/holders/a026_analysis.py    -> audit/holders/a026_output.txt
Holdings: a026_holdings.csv (Form N-PORT data set 2026 Q3, each fund's report dated between end-May and end-July 2026). Debt totals: CoreWeave 10-Q
30 Jun 2026 ($35.6B), Oracle 10-K 31 May 2026 ($128.1B). Written before looking at research's reader."""
import collections, csv, re
R = list(csv.DictReader(open("audit/holders/a026_holdings.csv", encoding="utf-8"))); f = lambda x: float(x or 0)
FAM = [("Vanguard", r"vanguard"), ("BlackRock / iShares", r"blackrock|ishares|bif |master bond|global allocation portfolio"), ("Capital Group", r"american balanced|bond fund of america|income fund of america|american funds|capital group|capital world|intermediate bond fund|short.term bond fund|investment company of america|new world|capital income builder|american high.income|strategic bond fund|corporate bond fund"),
       ("Fidelity", r"fidelity|variable insurance products"), ("PIMCO", r"pimco"), ("State Street", r"spdr|state street|ssga"), ("Prudential / PGIM", r"prudential|pgim"), ("Lord Abbett", r"lord abbett"), ("Dodge & Cox", r"dodge"), ("Franklin", r"franklin|western asset|legg mason|putnam"),
       ("Invesco", r"invesco|aim "), ("JPMorgan", r"jpmorgan|jp morgan|j\.p\. morgan"), ("Carlyle", r"carlyle"), ("T. Rowe Price", r"t\. ?rowe|price "), ("Schwab", r"schwab"), ("Nuveen / TIAA", r"nuveen|tiaa"), ("Baird", r"baird"), ("Metropolitan West / TCW", r"metropolitan west|tcw"), ("Calamos", r"calamos"), ("MFS", r"\bmfs\b"), ("SEI", r"\bsei\b")]
fam = lambda n: next((k for k, p in FAM if re.search(p, n, re.I)), n)
out = []; P = lambda s="": (out.append(s), print(s)); DEBT = {"CoreWeave": 35.6, "Oracle": 128.1}
val = lambda X: sum(f(r["CURRENCY_VALUE"]) for r in X) / 1e9; par = lambda X: sum(f(r["BALANCE"]) for r in X) / 1e9; key = lambda r: (r["registrant"], r["series_id"])
pct, name = collections.defaultdict(lambda: collections.defaultdict(float)), {}
for r in R: pct[r["issuer"]][key(r)] += f(r["PERCENTAGE"]); name[key(r)] = f"{r['series'] if r['series'] not in ('N/A', '') else r['registrant']} ({fam(r['registrant'])})"
for w in ("CoreWeave", "Oracle"):
    X = [r for r in R if r["issuer"] == w]; n = {key(r) for r in X}; P(f"\n{w}: {len(n)} funds hold ${par(X):.1f}B face, ${val(X):.1f}B at market ({val(X)/par(X):.0%}); {par(X)/DEBT[w]:.0%} of its ${DEBT[w]}B of debt then")
    if w == "CoreWeave":
        L = [r for r in X if r["ASSET_CAT"] == "LON" or re.search(r"ddtl|delayed|acqu|cac iv|financing", r["ISSUER_NAME"] + r["ISSUER_TITLE"], re.I)]; ids = {r["HOLDING_ID"] for r in L}; C = [r for r in X if r["HOLDING_ID"] not in ids and re.search("conv", r["ISSUER_TITLE"], re.I)]
        P(f"   secured loans and chip-backed notes ${par(L):.1f}B; the rest, unsecured notes and convertibles, ${par(X)-par(L):.1f}B")
    c = collections.Counter()
    for r in X: c[fam(r["registrant"])] += f(r["CURRENCY_VALUE"]) / 1e9
    P("   by manager: " + ", ".join(f"{k} {v:.2f}" for k, v in c.most_common(9)) + f"   (top five {sum(v for _, v in c.most_common(5))/val(X):.0%})")
    v = sorted(pct[w].values(), reverse=True); P(f"   share of the fund's own assets: median {v[len(v)//2]:.2f}%; funds above 2%: {sum(x > 2 for x in v)}, above 5%: {sum(x > 5 for x in v)}")
    for k, x in sorted(pct[w].items(), key=lambda t: -t[1])[:8]: P(f"      {x:5.1f}%  {name[k][:95]}")
    P("   loss if it recovers 25 / 40 / 60 cents: " + " / ".join(f"${val(X)-q*par(X):.1f}B" for q in (.25, .4, .6)))
a, b = set(pct["CoreWeave"]), set(pct["Oracle"]); P(f"\nHold both: {len(a & b)} funds, {len(a & b)/len(a):.0%} of CoreWeave's holders and {len(a & b)/len(b):.0%} of Oracle's")
tot = sorted(((pct["CoreWeave"][k] + pct["Oracle"][k], k) for k in a & b), key=lambda t: -t[0]); P("   largest combined share of assets: " + "; ".join(f"{x:.1f}% {name[k][:60]}" for x, k in tot[:5]))
hit = {k: pct["CoreWeave"][k] * .6 + pct["Oracle"][k] * .6 for k in a | b}; P(f"   if both failed and recovered about 40%, funds losing more than 2% of assets: {sum(v > 2 for v in hit.values())}; more than 5%: {sum(v > 5 for v in hit.values())}, of {len(hit)}")
P(f"\nNot seen here: CoreWeave ${DEBT['CoreWeave']-par([r for r in R if r['issuer']=='CoreWeave']):.0f}B and Oracle ${DEBT['Oracle']-par([r for r in R if r['issuer']=='Oracle']):.0f}B, held by insurers, pension funds, banks, private credit, hedge funds and foreign investors")
open("audit/holders/a026_output.txt", "w").write("\n".join(out) + "\n")
