"""A015: independent check of circular_funding.quarterly's first-reported rule (DECISIONS 2026-12-18).
Written by the audit from the rule's text, without reusing its code: for every quarter end, candidates are
(a) a directly reported 80-100-day fact, from the filing that first carried that (start, end), and
(b) YTD(k) - YTD(k-1) within one fiscal-year start, each YTD from its first filing, dated by the later
of the two filings. The earliest-dated candidate wins; on a tie the direct fact wins.
Compares with src/circular_funding.quarterly on every us-gaap USD duration tag of every non-BDC
companyfacts file in data/. Read-only. Run from the repo root:
    python audit/a015_first_reported_check.py   (snapshot named in the output)"""
import glob, json, os, sys
from datetime import date
sys.path.insert(0, "src")
import circular_funding as cf

def d(s): return date.fromisoformat(s)

def mine(units):
    first = {}
    for x in units:
        if "start" not in x: continue
        k = (x["start"], x["end"])
        if k not in first or x["filed"] < first[k]["filed"]: first[k] = x
    best = {}
    def offer(end, filed, pr, val):
        if end not in best or (filed, pr) < best[end][:2]: best[end] = (filed, pr, val)
    for (s, e), x in first.items():
        if 80 <= (d(e) - d(s)).days <= 100: offer(e, x["filed"], 0, float(x["val"]))
    by_start = {}
    for (s, e), x in first.items():
        if (d(e) - d(s)).days > 80: by_start.setdefault(s, []).append((e, x))
    for s, lst in by_start.items():
        lst.sort()
        for (e0, x0), (e1, x1) in zip(lst, lst[1:]):
            if 80 <= (d(e1) - d(e0)).days <= 100:
                offer(e1, max(x0["filed"], x1["filed"]), 1, float(x1["val"]) - float(x0["val"]))
        if lst and 80 <= (d(lst[0][0]) - d(s)).days <= 100:
            pass  # first YTD leg of a chain is itself a ~90-day fact, offered above as direct
    return {e: v[2] for e, v in best.items()}

snap = sorted(glob.glob("data_manifests/2*.json"))[-1]
tot = diff = 0; worst = []
for p in sorted(glob.glob("data/*_companyfacts.json")):
    if os.path.basename(p).startswith("bdc_"): continue
    facts = cf.load_facts(p)
    for tag, body in facts.items():
        u = body.get("units", {}).get("USD")
        if not u or not any("start" in x for x in u): continue
        a = mine(u)
        try: b = cf.quarterly(facts, tag)
        except Exception as ex: print("quarterly() failed", p, tag, ex); continue
        bd = {k.strftime("%Y-%m-%d"): float(v) for k, v in b.dropna().items()}
        for e in set(a) | set(bd):
            tot += 1
            va, vb = a.get(e), bd.get(e)
            if va is None or vb is None or abs(va - vb) > 0.5:
                diff += 1; worst.append((os.path.basename(p)[:-18], tag, e, va, vb))
print(f"snapshot {os.path.basename(snap)[:-5]}: {tot} company-tag-quarters compared, {diff} differ")
for w in worst[:40]: print("  ", w)
