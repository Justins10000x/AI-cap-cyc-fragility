"""A019: do Astra's three R006 input failures (astra/STATUS.md, AS001) touch the live inputs today?
Reads the revenue inputs only. It does NOT compute A, any charge or any ratio. Run from the repo root:
    python -B audit/a019_r006_inputs.py"""
import csv, collections
m = list(csv.DictReader(open("reported/ai_revenue_map.csv", encoding="utf-8")))
items = [r["item"] for r in m if r["counts"] == "yes" and r["series_in_ai_revenue_csv"] == "yes"]
rows = [r for r in csv.DictReader(open("reported/ai_revenue.csv", encoding="utf-8")) if r["item"] in items and r["kind"] == "actual"]
print("counted series:", items)
print("1. counted series with no actual at all:", [i for i in items if not any(r["item"] == i for r in rows)] or "none")
n = collections.Counter((r["item"], r["period"]) for r in rows)
print("2. duplicate actuals for one series and quarter:", {k: v for k, v in n.items() if v > 1} or "none")
by = collections.defaultdict(set)
for r in rows: by[r["period"]].add(r["item"])
print("   quarters with every counted series:", sorted(p for p, s in by.items() if s == set(items)))
print("   quarters missing one:", sorted(p for p, s in by.items() if s != set(items)) or "none")
