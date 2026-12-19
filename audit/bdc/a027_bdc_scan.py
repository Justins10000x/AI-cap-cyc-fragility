"""R027 step 2 (audit-built, so not independently checked): scan each BDC's schedule of investments for
loans to data-centre, GPU-cloud and AI-compute borrowers. Standard library only.
    python3 audit/bdc/a027_bdc_scan.py      (after a027_bdc_fetch.py)
      -> audit/bdc/a027_candidates.csv   every matched holding row, for a person to review
      -> audit/bdc/a027_summary.txt      per BDC: matched fair value, total investments, share
Method:
  - Every table row becomes a list of cell texts. A "block" is a portfolio company: it starts at a row
    whose first non-empty cell is text, and continuation rows (first cell empty) join it.
  - A block matches if its text matches a borrower name or a sector phrase (below). Names are exact
    companies; phrases are candidates (e.g. "data center" in a business description).
  - Fair value per row = the last number in the row that is not a percentage; amortised cost = the one
    before it. Schedules are usually in thousands; the summary reports the filing's own units and
    divides by the filing's own "Total investments" row when one is found.
This is a candidate list, not a measurement: a person confirms each match before any figure is used.
"""
import csv, glob, html, json, os, re
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, "_raw")
NAMES = ["CoreWeave", "Lambda", "Crusoe", "Applied Digital", "Vantage Data", "Aligned Data", "Switch, Inc", "Switch Ltd",
         "QTS", "Stack Infrastructure", "CyrusOne", "DataBank", "Flexential", "EdgeConneX", "Cologix", "TierPoint",
         "Evoque", "Prime Data Centers", "Novva", "Lancium", "Nscale", "Fluidstack", "Together AI", "Voltage Park",
         "TensorWave", "Vultr", "Nebius", "IREN", "TeraWulf", "Cipher Mining", "Hut 8", "Core Scientific", "Cyxtera",
         "Digital Realty", "Equinix", "Iron Mountain Data", "Sabey", "Compass Datacenters", "CloudHQ", "Yondr"]
PHRASES = [r"data ?cent(?:er|re)s?", r"digital infrastructure", r"\bGPUs?\b", r"\bcompute\b", r"\bAI infrastructure",
           r"high[- ]performance computing", r"\bHPC\b", r"colocation", r"hyperscale", r"cloud infrastructure"]
NAME_RE = re.compile("|".join(re.escape(n) for n in NAMES), re.I)
PHRASE_RE = re.compile("|".join(PHRASES), re.I)
NUM_RE = re.compile(r"\(?\$?\s*\d[\d,]*(?:\.\d+)?\)?\s*%?")

class Rows(HTMLParser):
    def __init__(self):
        super().__init__(); self.rows, self.row, self.cell, self.in_cell = [], None, [], False
    def handle_starttag(self, tag, a):
        if tag == "tr": self.row = []
        elif tag in ("td", "th") and self.row is not None: self.in_cell, self.cell = True, []
    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.row is not None and self.in_cell:
            self.row.append(re.sub(r"\s+", " ", "".join(self.cell)).strip()); self.in_cell = False
        elif tag == "tr" and self.row is not None:
            if any(c for c in self.row): self.rows.append(self.row)
            self.row = None
    def handle_data(self, d):
        if self.in_cell: self.cell.append(d)

FOOT = re.compile(r"^(?:\(\s*\d{1,2}\s*\))+$")      # footnote markers such as (2) or (2)(6)(9)

MILLIONS = [False]                                   # set per filing by scan(): footnote rule only in $M filings

def numbers(cells):
    out = []
    for c in cells:
        c = c.replace("\u2014", "").replace("$", "").strip()
        if not c or c.endswith("%"): continue
        if MILLIONS[0] and FOOT.match(c.replace(" ", "")): continue
        m = re.fullmatch(r"\(?\s*(\d[\d,]*(?:\.\d+)?)\s*\)?", c)
        if m:
            v = float(m.group(1).replace(",", "")); out.append(-v if c.startswith("(") else v)
    return out

def trailing_pct(r):
    cells = [c for c in r if c.strip()]
    return bool(cells) and cells[-1].replace(" ", "").endswith("%")

def block_values(b):
    """Fair value and cost of a portfolio company's block. Where a row ends in a % of net assets, the two
    numbers before that % are its cost and fair value (ARCC prints the company's totals there, after the
    loan's own columns); only such rows count. Otherwise every row's last two numbers count."""
    pct = [r for r in b if trailing_pct(r)]
    use = pct or b
    fv = sum(numbers(r)[-1] for r in use if numbers(r))
    cost = sum(numbers(r)[-2] for r in use if len(numbers(r)) > 1)
    return fv, cost

def norm(name):
    return re.sub(r"\s+", " ", re.sub(r"\(\s*\d{1,2}\s*\)", "", name)).strip(" ,.").lower()

def blocks(rows):
    cur = None
    for r in rows:
        first = r[0] if r else ""                     # continuation rows leave the company cell empty
        if first and not numbers([first]) and not first.lower().startswith(("total", "subtotal")):
            if cur: yield cur
            cur = [r]
        elif cur is not None:
            if first.lower().startswith(("total", "subtotal")): yield cur; cur = None
            else: cur.append(r)
    if cur: yield cur

def total_investments(rows):
    for r in rows:
        t = " ".join(r).lower()
        if re.match(r"\s*total investments", t) or "total investments" in t[:40]:
            n = numbers(r)
            if n: return n[-1] if n[-1] > 1000 else (n[-2] if len(n) > 1 else None)
    return None

def scan(path):
    p = Rows(); p.feed(html.unescape(open(path, encoding="utf-8", errors="ignore").read()))
    cells = [c.strip() for r in p.rows for c in r]
    dec = sum(bool(re.fullmatch(r"\d{1,3}(?:,\d{3})*\.\d", c)) for c in cells)
    thou = sum(bool(re.fullmatch(r"\d{1,3}(?:,\d{3})+", c)) for c in cells)
    MILLIONS[0] = dec > thou                         # ARCC/FSK print $M with one decimal; the rest print $000
    hits = []
    for b in blocks(p.rows):
        text = " | ".join(" ".join(c for c in r if c) for r in b)
        m = NAME_RE.search(text) or PHRASE_RE.search(text)
        if not m: continue
        fv, cost = block_values(b)
        hits.append(dict(company=next((c for c in b[0] if c), "")[:120], match=m.group(0),
                         kind="name" if NAME_RE.search(text) else "phrase", rows=len(b),
                         cost=cost, fair_value=fv, text=text[:400]))
    return hits, total_investments(p.rows), len(p.rows)

def main():
    man = json.load(open(os.path.join(RAW, "manifest.json"))) if os.path.exists(os.path.join(RAW, "manifest.json")) else {}
    allrows, summ = [], []
    for path in sorted(glob.glob(os.path.join(RAW, "*.htm"))):
        b = os.path.basename(path).split("_")[0]
        hits, tot, n = scan(path)
        # one schedule appears per balance date (current and prior); keep each company's first occurrence
        seen, uniq = set(), []
        for h in hits:
            k = norm(h["company"])                   # first occurrence = the current schedule; later ones are
            if k in seen: continue                   # the prior-period schedule or the commitments note
            seen.add(k); uniq.append(h)
        for h in uniq: allrows.append(dict(bdc=b, file=os.path.basename(path), **h))
        fv = sum(h["fair_value"] for h in uniq); named = sum(h["fair_value"] for h in uniq if h["kind"] == "name")
        share = f"{fv / tot:.2%}" if tot else "n/a (no total row found)"
        summ.append(f"{b.upper():5} {man.get(b, {}).get('form', '?')} {man.get(b, {}).get('filed', '?')}: "
                    f"{len(uniq)} candidate companies ({sum(h['kind']=='name' for h in uniq)} by name), matched fair value "
                    f"{fv:,.0f} (by name {named:,.0f}) vs total investments {tot:,.0f}" if tot else
                    f"{b.upper():5}: {len(uniq)} candidates, matched fair value {fv:,.0f}, total not found")
        summ[-1] += f"  -> share {share}   [{n} table rows parsed]"
    with open(os.path.join(HERE, "a027_candidates.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["bdc", "file", "company", "match", "kind", "rows", "cost", "fair_value", "text"])
        w.writeheader(); w.writerows(allrows)
    txt = "\n".join(["BDC loan-book scan (candidates; confirm each before use). Units are each filing's own (usually $000).", ""] + summ)
    open(os.path.join(HERE, "a027_summary.txt"), "w").write(txt + "\n"); print(txt)

if __name__ == "__main__":
    main()
