"""A026 step 1 (audit-built): which US funds hold CoreWeave's and Oracle's debt? From the SEC's free Form N-PORT data sets (mutual funds,
ETFs, closed-end funds; not insurers, pension funds, banks, hedge funds or private credit). The founder runs it on the Mac, because the
audit's shell can't reach sec.gov. Standard library only. The download is several hundred MB and is deleted afterwards:
    python3 audit/holders/a026_nport.py --sec-contact "Your Name you@example.com"
Writes audit/holders/a026_holdings.csv (every debt holding of the two) and a026_meta.json (file, SHA-256, counts). Column names are read from
the file's own header; if one it needs is missing it stops and prints the header, rather than guessing."""
import argparse, collections, csv, datetime, hashlib, io, json, os, re, tempfile, urllib.error, urllib.request, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = "https://www.sec.gov/files/dera/data/form-n-port-data-sets/{}_nport.zip"
WHO = {"CoreWeave": re.compile(r"core\s?weave", re.I), "Oracle": re.compile(r"^oracle\b(?!.*\b(japan|financial services software|power)\b)", re.I)}
NEED = {"FUND_REPORTED_HOLDING.tsv": ["ACCESSION_NUMBER", "HOLDING_ID", "ISSUER_NAME", "ISSUER_TITLE", "ISSUER_CUSIP", "BALANCE", "UNIT", "CURRENCY_VALUE", "PERCENTAGE", "PAYOFF_PROFILE", "ASSET_CAT"],
        "REGISTRANT.tsv": ["ACCESSION_NUMBER", "REGISTRANT_NAME"], "SUBMISSION.tsv": ["ACCESSION_NUMBER", "REPORT_DATE"], "FUND_REPORTED_INFO.tsv": ["ACCESSION_NUMBER", "SERIES_NAME", "SERIES_ID"]}
def table(z, name):
    m = next((n for n in z.namelist() if n.upper().endswith(name.upper())), None)
    if not m: raise SystemExit(f"{name} is not in the zip: {z.namelist()}")
    r = csv.DictReader(io.TextIOWrapper(z.open(m), encoding="utf-8", errors="replace"), delimiter="\t", quoting=csv.QUOTE_NONE)
    miss = [c for c in NEED[name] if c not in (r.fieldnames or [])]
    if miss: raise SystemExit(f"{name}: missing {miss}. Header: {r.fieldnames}")
    return r
def scan(path):
    """Long debt holdings of the two issuers; only from each fund series' newest report."""
    csv.field_size_limit(10 ** 8); z = zipfile.ZipFile(path); hits, n = [], 0
    def day(s):
        for f in ("%d-%b-%Y", "%Y-%m-%d", "%m/%d/%Y"):
            try: return datetime.datetime.strptime(s.title() if f == "%d-%b-%Y" else s, f).date().isoformat()
            except ValueError: pass
        raise SystemExit(f"unknown date format {s!r}")
    # each series' newest report of all, before looking at what it holds, so a fund that has sold is not counted (research, 22 Dec)
    reg = {r["ACCESSION_NUMBER"]: r["REGISTRANT_NAME"] for r in table(z, "REGISTRANT.tsv")}; sub = {r["ACCESSION_NUMBER"]: day(r["REPORT_DATE"]) for r in table(z, "SUBMISSION.tsv")}; best, info = {}, {}
    for r in table(z, "FUND_REPORTED_INFO.tsv"):
        a = r["ACCESSION_NUMBER"]; sid = r["SERIES_ID"] if r["SERIES_ID"] not in ("", "N/A") else r["SERIES_NAME"]; info[a] = (r["SERIES_NAME"], sid); k = (reg[a], sid); best[k] = max(best.get(k, ("", "")), (sub[a], a))
    newest = {a for _, a in best.values()}
    for r in table(z, "FUND_REPORTED_HOLDING.tsv"):
        n += 1; name = f"{r['ISSUER_NAME']}"; a = r["ACCESSION_NUMBER"]
        who = next((w for w, p in WHO.items() if p.search(name) or (w == "CoreWeave" and p.search(r["ISSUER_TITLE"] or ""))), None)
        if who and a in newest and (r["ASSET_CAT"] or "").upper() in ("DBT", "LON") and (r["PAYOFF_PROFILE"] or "Long").lower().startswith("long"):
            hits.append(dict(issuer=who, registrant=reg[a], series=info[a][0], series_id=info[a][1], report_date=sub[a], **{c: r[c] for c in NEED["FUND_REPORTED_HOLDING.tsv"]}))
    return hits, n
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--sec-contact", required=True); ap.add_argument("--file"); a = ap.parse_args(); tmp = None; path, src = a.file, a.file
    if not path:
        d = datetime.date.today(); y, q = d.year, (d.month - 1) // 3 + 1
        for _ in range(5):
            src = BASE.format(f"{y}q{q}")
            try: r = urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": a.sec_contact}), timeout=120)
            except urllib.error.HTTPError as e:
                print(f"  {y}q{q}: HTTP {e.code}, trying the quarter before"); y, q = (y, q - 1) if q > 1 else (y - 1, 4); continue
            print(f"  downloading {src} ({int(r.headers.get('Content-Length') or 0)/1e6:.0f} MB)"); fd, tmp = tempfile.mkstemp(suffix=".zip"); path = tmp
            with os.fdopen(fd, "wb") as f:
                while b := r.read(1 << 20): f.write(b)
            break
        else: raise SystemExit("no data set found")
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(1 << 20): sha.update(b)
    rows, n = scan(path); cols = ["issuer", "registrant", "series", "series_id", "report_date"] + NEED["FUND_REPORTED_HOLDING.tsv"]
    with open(os.path.join(HERE, "a026_holdings.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows({c: h[c] for c in cols} for h in rows)
    tot = collections.Counter()
    for h in rows: tot[h["issuer"]] += float(h["CURRENCY_VALUE"] or 0)
    json.dump(dict(source=src, sha256=sha.hexdigest(), holdings_scanned=n, kept=len(rows), value_usd_bn={k: round(v / 1e9, 3) for k, v in tot.items()}), open(os.path.join(HERE, "a026_meta.json"), "w"), indent=1)
    if tmp: os.remove(tmp)
    print(f"  {n:,} holdings scanned; " + "; ".join(f"{k} ${v/1e9:.1f}B" for k, v in tot.items()) + " -> audit/holders/a026_holdings.csv")
if __name__ == "__main__": main()
