"""Base rates for GDP-Q426-IPE-*: quarters since 2012 Q1 in which information processing equipment grew by at least x% (audit, 23 Dec 2026).
    python3 audit/ipe/base_rates.py"""
import csv
v = [(d, float(x)) for d, x in list(csv.reader(open("audit/ipe/y034_fred_page_2026-12-21.csv")))[1:]]
g = [round((b[1] / a[1] - 1) * 100, 1) for a, b in zip(v, v[1:]) if b[0] >= "2012"]
for t in (3, 6, 10):
    k = sum(x >= t for x in g)
    print(f"{t}% or more: {k} of {len(g)}, base rate {(k + 1) / (len(g) + 2):.3f}; last 8: {sum(x >= t for x in g[-8:])}")
