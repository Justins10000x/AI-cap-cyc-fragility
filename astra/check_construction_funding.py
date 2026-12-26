"""AS041-043. USD thousands. Core Scientific 2026 10-Q schedules."""
import csv
import sys

out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(
    "quarter MW receipts billed unbilled deferred_change cashflow_line difference".split()
)

prior = (0, 0, 0, 553878, 0)
for q, mw, *row in [
    (1, 225, 129952, 22530, 8590, 652710, 98832),
    (2, 395, 181149, 58710, 24029, 652288, 98409),
    (3, 485, 181937, 113440, 49346, 573029, 19151),
]:
    cash, billed, unbilled, delta, flow = [
        v-p for v, p in zip(row, prior)
    ]
    assert cash-billed-unbilled == delta
    assert abs(delta-flow) <= 1
    out.writerow([
        q, mw, cash, billed, unbilled, delta, flow, delta-flow
    ])
    prior = row

assert 282659-250596 == 32063
assert 216*9500+70*10500 == 2787000
assert 4039900-288600-980800 == 2770500
assert round(4039900*.745-288600*.165-980800*.225,1)==2741426.5
