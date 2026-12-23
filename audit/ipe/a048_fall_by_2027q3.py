"""
a048_fall_by_2027q3.py -- base rates for two questions on computer investment (FRED Y034) through 2027 Q3, asked for by research because light H4's window runs to September 2027.
Data: data/hist_invest_ipe.csv (revised, to 2026 Q3).   python3 -B audit/ipe/a048_fall_by_2027q3.py
"""
import csv
v = [(d, float(x)) for d, x in list(csv.reader(open("data/hist_invest_ipe.csv")))[1:] if x not in ("", ".")]
lab, x = [d for d, _ in v], [b for _, b in v]
g = [None] * 4 + [x[i] / x[i - 4] - 1 for i in range(4, len(x))]
print(f"latest {lab[-1]} {x[-1]}; growth on the year {g[-1]:+.1%}, on the quarter {x[-1] / x[-2] - 1:+.1%}")
def rate(name, starts, cut):
    s = [i for i in starts if i + 4 < len(x)]
    k = sum(any(g[j] < cut for j in range(i + 1, i + 5)) for i in s)
    runs = sum(1 for n, i in enumerate(s) if n == 0 or s[n - 1] != i - 1)
    print(f"   {name}: {k} of {len(s)} quarters ({runs} separate spells); rule of succession {(k + 1) / (len(s) + 2):.3f}")
everything = range(4, len(x)); late = [i for i in everything if lab[i] >= "1986"]
for cut, what in ((0, "below a year earlier"), (.15, "below 15%")):
    print(f"Growth on the year {what} in at least one of the next four quarters")
    rate("any quarter since 1948", everything, cut); rate("any quarter since 1986", late, cut)
    for lo in (.15, .20, .25):
        rate(f"growth of {lo:.0%} or more now, since 1948", [i for i in everything if g[i] >= lo], cut)
print("   spells of growth of 20% or more:", ", ".join(lab[i][:7] for i in everything if g[i] >= .20 and (g[i - 1] is None or g[i - 1] < .20)))
print("What each quarter must fall below ($B a year): below a year earlier / growth under 15%")
q = ["2026Q4", "2027Q1", "2027Q2", "2027Q3"]
for n, i in enumerate(range(len(x) - 4 + 0, len(x))):
    j = i  # year-ago quarter
    print(f"   {q[n]}: {x[j]:.0f} ({x[j] / x[-1] - 1:+.0%} from now) / {x[j] * 1.15:.0f} ({x[j] * 1.15 / x[-1] - 1:+.0%})")
