"""A024 step 2 (audit-built): leases signed but not started, in the filing's own words, for the last 9 quarters.
The founder runs it on the Mac, because the audit's shell can't reach sec.gov. Standard library only, about 2-3 minutes:
    python3 audit/leases/a024_fetch.py --sec-contact "Your Name you@example.com"
For each of the six companies it downloads the last 9 10-Qs/10-Ks, finds the one sentence (or, for Amazon, the table row) that gives
the amount, and writes audit/leases/a024_history.csv with the figure, the sentence, the accession number and the file's SHA-256.
The SHA-256 is of the page without the script the SEC's site adds at the end, which changes with every download (A047).
It fails closed: no match, or two different amounts, is written as an error, never as a number. The filings are not kept."""
import argparse, csv, hashlib, html, json, os, re, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
CIK = {"msft": 789019, "googl": 1652044, "amzn": 1018724, "meta": 1326801, "orcl": 1341439, "crwv": 1769628}
B = r"\$\s*([\d.,]+)\s*billion"
PAT = {"msft": [r"additional leases[^.]{0,80}not yet commenced of " + B, r"additional operating and finance leases[^.]{0,80}not yet commenced of " + B],
       "googl": [r"future lease payments of " + B], "meta": [r"lease obligations were approximately " + B],
       "orcl": [B + r" of additional lease commitments"],
       "crwv": [r"estimated future undiscounted lease payments associated with such leases is " + B],
       "amzn": [r"Leases not yet commenced\s*(?:\(\d\))?\s*((?:\$?\s*[\d,]+\s+){3,})"]}
TAIL = re.compile(rb'<script[^>]*src="/[^"]{20,}"[^>]*>\s*</script>(?=\s*</body>\s*</html>\s*$)', re.I)
def text(raw):
    t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(ix:header|script|style).*?</\1>", " ", raw.decode("utf-8", "ignore"))))
    return re.sub(r"\s+", " ", t)
def find(co, t):
    """(amount in $B, sentence) or (None, reason)"""
    hits = []
    for p in PAT[co]:
        for m in re.finditer(p, t):
            if co == "amzn":
                v = [int(x.replace(",", "")) for x in re.findall(r"[\d,]*\d", m.group(1))]
                if abs(sum(v[:-1]) - v[-1]) > 2: continue           # a row's years must add to its total
                a = v[-1] / 1e3
            else: a = float(m.group(1).replace(",", "").rstrip("."))
            if co in ("msft", "googl"):                              # older wording: "$7.4 billion and $108.7 billion, respectively"
                m2 = re.match(r"\s*and " + B + r",? respectively", t[m.end():]); a = round(a + float(m2.group(1).replace(",", "")), 3) if m2 else a
            hits.append((a, t[max(0, m.start() - 160):m.end() + 200].strip()))
    if not hits: return None, "no match: wording changed"
    if len({h[0] for h in hits}) > 1: return None, "two different amounts: " + ", ".join(str(h[0]) for h in hits)
    return hits[0]
def get(url, contact):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": contact, "Accept-Encoding": "identity"}), timeout=90) as r: return r.read()
        except Exception:
            if k == 3: raise
            time.sleep(2 ** (k + 1))
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--sec-contact", required=True); a = ap.parse_args(); rows = []
    for co, cik in CIK.items():
        r = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", a.sec_contact))["filings"]["recent"]
        idx = [i for i, f in enumerate(r["form"]) if f in ("10-Q", "10-K")][:9]
        for i in idx:
            url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{r['accessionNumber'][i].replace('-', '')}/{r['primaryDocument'][i]}"
            try:
                raw = get(url, a.sec_contact); amt, s = find(co, text(raw)); sha = hashlib.sha256(TAIL.sub(b"", raw)).hexdigest()
            except Exception as e: amt, s, sha = None, f"download failed: {e}", ""
            rows.append(dict(company=co, period=r["reportDate"][i], form=r["form"][i], filed=r["filingDate"][i], usd_bn="" if amt is None else amt,
                             status="ok" if amt is not None else s, sentence=s if amt is not None else "", accession=r["accessionNumber"][i], url=url, sha256=sha))
            print(f"  {co.upper():5} {r['reportDate'][i]}  {amt if amt is not None else s}"); time.sleep(.4)
    with open(os.path.join(HERE, "a024_history.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"{sum(r['status'] == 'ok' for r in rows)} of {len(rows)} read -> audit/leases/a024_history.csv")
if __name__ == "__main__": main()
