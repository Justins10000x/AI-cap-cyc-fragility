"""
a047_hashes.py -- why the SHA-256s in a024_history.csv don't match the filings in data/filings (Astra, AS011).

The SEC's site adds a script to the end of every page it serves, and its address changes from one download to the next. So a hash of the whole page can't be repeated.
This shows it on filings saved more than once, then gives each filing a hash with that script taken out, and reads A024's amounts again from the saved copies.

    python3 -B audit/leases/a047_hashes.py      -> a047_hashes.csv, a047_output.txt
"""
from pathlib import Path
import csv
import hashlib
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "audit/leases"))
from a024_fetch import find, text  # noqa: E402

TAIL = re.compile(rb'<script[^>]*src="/[^"]{20,}"[^>]*>\s*</script>(?=\s*</body>\s*</html>\s*$)', re.I)
sha = lambda b: hashlib.sha256(b).hexdigest()


def main():
    out = []; say = lambda s="": (out.append(s), print(s))
    copies = {}
    for d in [ROOT / "data/filings"] + sorted((ROOT / "data/snapshots").glob("*/filings")):
        for f in d.glob("*.htm"):
            copies.setdefault(f.name, []).append((d.parent.name, f.read_bytes()))
    say("1. The same filing saved on different days")
    same_page = same_core = multi = 0
    for name, cs in sorted(copies.items()):
        raw = {sha(b) for _, b in cs}
        if len(raw) < 2:
            continue
        multi += 1; core = {sha(TAIL.sub(b"", b)) for _, b in cs}; same_core += len(core) == 1
        if multi <= 4:
            say(f"   {name}: {len(cs)} copies, {len(raw)} different pages, {len(core)} once the script is removed")
    say(f"   filings with more than one version of the page: {multi}; identical once the script is removed: {same_core}")
    a = next((b for n, cs in copies.items() for _, b in cs if TAIL.search(b)), b""); m = TAIL.search(a)
    say("   the script: " + (m.group(0)[:150].decode() + "..." if m else "none found"))
    say(f"   pages with the script: {sum(bool(TAIL.search(b)) for cs in copies.values() for _, b in cs)} of {sum(len(c) for c in copies.values())}")
    say("2. A024's filings, read again from the saved copies")
    rows = []
    for r in csv.DictReader(open(ROOT / "audit/leases/a024_history.csv", encoding="utf-8")):
        name = f"{r['company']}_{r['form']}_{r['filed']}.htm"
        if name not in copies:
            continue
        b = copies[name][0][1]; core = TAIL.sub(b"", b); amt, _ = find(r["company"], text(b)); amt2, _ = find(r["company"], text(core))
        rows.append(dict(company=r["company"], period=r["period"], form=r["form"], accession=r["accession"], usd_bn_a024=r["usd_bn"], usd_bn_saved_copy=amt, sha256_page_a024=r["sha256"], sha256_page_saved_copy=sha(b), sha256_without_script=sha(core)))
        same = amt is not None and amt == amt2 and abs(float(r["usd_bn"]) - amt) < 1e-9
        why = "same" if same else (f"A024 took it from the SEC tag; the sentence in the saved copy says {r['usd_bn']} too" if r["usd_bn"] and re.search(re.escape(r["usd_bn"]) + r" billion", text(core)) else f"no amount in A024 either ({r['status']})")
        say(f"   {r['company']:5s} {r['period']} {r['form']:4s} A024 {r['usd_bn'] or '-':>8s}  saved copy {str(amt or '-'):>8s}  {why}")
    with open(ROOT / "audit/leases/a047_hashes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    open(ROOT / "audit/leases/a047_output.txt", "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
