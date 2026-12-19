"""R027 step 1 (audit-built): download the latest 10-Q or 10-K of six listed BDCs, for the loan-book scan.
Run by the founder on the Mac, because the audit's shell cannot reach sec.gov. Standard library only.
    python3 audit/bdc/a027_bdc_fetch.py --sec-contact "Your Name you@example.com"
Saves audit/bdc/_raw/<bdc>_<form>_<filed>.htm (git-ignored: they are large) and a manifest
audit/bdc/_raw/manifest.json with each file's accession number, filing date and SHA-256.
CIKs are read from the companyfacts files already in data/ (bdc_<x>_companyfacts.json)."""
import argparse, hashlib, json, os, time, urllib.request

BDCS = ["arcc", "obdc", "bxsl", "fsk", "gbdc", "main"]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(HERE, "_raw")

def get(url, contact):
    for k in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": contact, "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            if k == 3: raise
            time.sleep(2 ** (k + 1))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--sec-contact", required=True)
    a = ap.parse_args()
    os.makedirs(RAW, exist_ok=True)
    man = {}
    for b in BDCS:
        try:
            cik = json.load(open(os.path.join(ROOT, "data", f"bdc_{b}_companyfacts.json")))["cik"]
            cik = str(cik).zfill(10)
            sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik}.json", a.sec_contact))
            r = sub["filings"]["recent"]
            i = next(i for i, f in enumerate(r["form"]) if f in ("10-Q", "10-K"))
            form, filed, acc, doc = r["form"][i], r["filingDate"][i], r["accessionNumber"][i], r["primaryDocument"][i]
            url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}/{doc}"
            raw = get(url, a.sec_contact)
            path = os.path.join(RAW, f"{b}_{form}_{filed}.htm")
            open(path, "wb").write(raw)
            man[b] = dict(form=form, filed=filed, accession=acc, url=url, file=os.path.basename(path),
                          bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
            print(f"  {b.upper():5} {form} filed {filed}  {len(raw)/1e6:5.1f} MB")
            time.sleep(0.5)                      # SEC fair-access: well under 10 requests a second
        except Exception as e:
            print(f"  {b.upper():5} FAILED: {e}")
    json.dump(man, open(os.path.join(RAW, "manifest.json"), "w"), indent=1)
    print(f"done: {len(man)} of {len(BDCS)} -> {RAW}. Next: tell the audit chat, or run audit/bdc/a027_bdc_scan.py")

if __name__ == "__main__":
    main()
