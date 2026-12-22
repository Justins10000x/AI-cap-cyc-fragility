"""A029 (audit, exploratory): US funds' data-centre landlord debt, sorted by WHO PAYS THE RENT, then added to direct CoreWeave and Oracle debt.
    python -B audit/holders/a029_tenants.py [2026q3 2025q3]   -> a029_output_<quarter>.txt, a029_issuers_<quarter>.csv
The issuer list was written while looking at the 2026 Q3 file, so this describes; it does not test. Neutral-named vehicles are missed: a floor.
Tenants, read 22 Dec 2026: RD Michigan, Oracle, guaranteed (KBRA); Vantage Oracle TX/WI, by name; APLD ComputeCo, CoreWeave (company release via Investing.com);
Core Scientific and Edged (CoreWeave, Edged part Alibaba), Bloomberg via Advisor Perspectives; Hut 8 DC, Fluidstack with a Google backstop (Hut 8 10-Q);
WULF and Flash, Fluidstack with a Google backstop (company releases); Black Pearl and Stingray, Amazon (The Block, TNW); Beacon Point, unnamed, AA- or
better (company). Galaxy Helios, CoreWeave (CryptoSlate); Cipher Compute, Fluidstack with a Google guarantee (its indenture, The Block); Beignet, Meta (IFR). Corrected 23 Dec: ComputeCo 3, CoreWeave (Applied Digital 10-K to 31 May 2026; research's catch); ComputeCo 2, Oracle (its 8-Ks of 4 and 10 March 2026).
CONFLICT: the audit is Claude, made by Anthropic, reported to be the end user of some Fluidstack sites."""
import collections, csv, re, sys; sys.path.insert(0, "audit/holders"); import zipfile, a026_nport as n
R = [("CoreWeave", "direct", r"core\s?weave", ""), ("Oracle", "direct", r"^(t/l )?oracle corp", "68389X 6840C3 68401B"),
 ("Oracle", "RD Michigan", r"\brd mi(chigan)?\b", "74941Y"), ("Oracle", "Vantage Oracle", r"vantage oracle|databank oracle", ""), ("Oracle", "Abilene", r"abilene dc", ""), ("Oracle", "APLD ComputeCo 2", r"^apld computeco 2", "03772C"), ("CoreWeave", "APLD ComputeCo 3", r"^apld computeco 3", "03790N"),
 ("CoreWeave", "APLD ComputeCo", r"^apld computeco,? llc", "00202D"), ("CoreWeave", "Core Scientific Finance", r"core scientific fin", "21874L"), ("CoreWeave", "Edged Compute", r"^edged compute", "28002A"), ("CoreWeave", "Galaxy Helios", r"galaxy helios", "36322D"),
 ("Google-backed", "WULF Compute", r"^wulf compute", "982911"), ("Google-backed", "Flash Compute", r"^flash compute", "33853Q"), ("Google-backed", "Hut 8 DC", r"^hut 8 dc", "44813D"), ("Google-backed", "Cipher Compute", r"^cipher compute", "17253N"),
 ("Amazon", "Black Pearl", r"black pearl comp", "09216N"), ("Amazon", "Stingray", r"^stingray compute", "86083A"), ("Meta", "Beignet", r"beignet", "076912"),
 ("Unnamed or many", "Beacon Point", r"^beacon point dc", "07367A"), ("Unnamed or many", "Yondr", r"^yondr", "985925"),
 ("Unnamed or many", "Data-centre securitisations and operators", r"\bqts\b|vantage data|compass data|aligned data|^switch abs|cyrusone|databank issuer|stack infra|edgeconnex|cologix|sabey data|centersquare", "")]
R = [(t, i, re.compile(p, re.I), set(c.split())) for t, i, p, c in R]
def who(name, cusip):
    c = (cusip or "")[:6].upper()
    return next(((t, i) for t, i, p, s in R if c in s), None) or next(((t, i) for t, i, p, s in R if p.search(name or "")), None)
def load(q):
    z = zipfile.ZipFile(f"data/nport/{q}_nport.zip"); csv.field_size_limit(10 ** 8); import datetime
    d = lambda s: datetime.datetime.strptime(s.title(), "%d-%b-%Y").date(); sub = {r["ACCESSION_NUMBER"]: d(r["REPORT_DATE"]) for r in n.table(z, "SUBMISSION.tsv")}; reg = {r["ACCESSION_NUMBER"]: r["REGISTRANT_NAME"] for r in n.table(z, "REGISTRANT.tsv")}; best, info = {}, {}
    for r in n.table(z, "FUND_REPORTED_INFO.tsv"):
        a = r["ACCESSION_NUMBER"]; sid = r["SERIES_ID"] if r["SERIES_ID"] not in ("", "N/A") else reg[a] + "|" + r["SERIES_NAME"]; info[a] = (sid, r["SERIES_NAME"] if r["SERIES_NAME"] not in ("", "N/A") else reg[a]); best[sid] = max(best.get(sid, (datetime.date.min, "")), (sub[a], a))
    new = {a for _, a in best.values()}; out = []
    for r in n.table(z, "FUND_REPORTED_HOLDING.tsv"):
        c = (r["ASSET_CAT"] or "").upper()
        if r["ACCESSION_NUMBER"] not in new or not (c in ("DBT", "LON", "STIV") or c.startswith("ABS")) or not (r["PAYOFF_PROFILE"] or "Long").lower().startswith("long"): continue
        w = who(r["ISSUER_NAME"], r["ISSUER_CUSIP"]) or (("CoreWeave", "direct") if re.search(r"core\s?weave", r["ISSUER_TITLE"] or "", re.I) else None)
        if w: out.append((*w, *info[r["ACCESSION_NUMBER"]], float(r["CURRENCY_VALUE"] or 0) / 1e6, float(r["BALANCE"] or 0) / 1e6, float(r["PERCENTAGE"] or 0), r["UNIT"]))
    return out, len(new)
for q in sys.argv[1:] or ["2026q3", "2025q3"]:
    H, N = load(q); L = []; P = lambda x="": (L.append(x), print(x)); P(f"== {q}: {N:,} funds' newest reports")
    V, F, X, S = (collections.defaultdict(float) for _ in range(4)); K = collections.defaultdict(set); nm = {}
    for t, i, s, name, v, b, p, u in H: V[t, i] += v; K[t, i].add(s); K[t].add(s); nm[s] = name; F[s, t] += p; X[s, t, i == "direct"] += p; S[t, i == "direct"] += v
    with open(f"audit/holders/a029_issuers_{q}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["pays_the_rent", "issuer", "value_usd_mn", "funds"]); [w.writerow([*k, round(v, 1), len(K[k])]) for k, v in sorted(V.items(), key=lambda t: -t[1])]
    land = sum(v for (t, i), v in V.items() if i != "direct"); P(f"Landlord debt found: ${land/1e3:.1f}B")
    for t in ("Meta", "Oracle", "CoreWeave", "Google-backed", "Amazon", "Unnamed or many"): P(f"   {t:16s} ${S[t, False]/1e3:5.1f}B landlords  + ${S[t, True]/1e3:5.1f}B its own   ({', '.join(f'{i} {v/1e3:.2f}' for (a, i), v in sorted(V.items(), key=lambda z: -z[1]) if a == t and i != 'direct')})")
    A = set(nm); g = lambda s, *T: sum(F[s, t] for t in T)
    for lab, fn in (("CoreWeave and its landlords", lambda s: g(s, "CoreWeave")), ("Oracle and its landlords", lambda s: g(s, "Oracle")), ("both", lambda s: g(s, "CoreWeave", "Oracle")), ("everything on this list", lambda s: g(s, "CoreWeave", "Oracle", "Google-backed", "Amazon", "Meta", "Unnamed or many"))):
        x = sorted(((fn(s), nm[s]) for s in A), reverse=True); P(f"{lab}: funds with over 2 / 5 / 10% of assets: {sum(a>2 for a,_ in x)} / {sum(a>5 for a,_ in x)} / {sum(a>10 for a,_ in x)}. Largest: " + "; ".join(f"{b[:42]} {a:.1f}%" for a, b in x[:5]))
    for dl, ll in ((.6, .3), (.6, .6)):
        z = [(sum(X[s, t, True] * dl + X[s, t, False] * ll for t in ("CoreWeave", "Oracle")), nm[s]) for s in A]; P(f"both tenants fail; own debt loses {dl:.0%}, their landlords' {ll:.0%}: funds losing over 2 / 5 / 10% of assets: {sum(a>2 for a,_ in z)} / {sum(a>5 for a,_ in z)} / {sum(a>10 for a,_ in z)} of {len(z)}")
    open(f"audit/holders/a029_output_{q}.txt", "w").write("\n".join(L) + "\n")
