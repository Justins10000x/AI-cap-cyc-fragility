"""
A072 (29 Dec 2026): "no investment-grade AI bond in more than six weeks" (Bank of America, 17 December, by press). Is the window shut, or is it the time of year?

    ~/auditenv2/bin/python -B audit/bonds/a072_drought.py > audit/bonds/a072_output.txt

1  From SEC filings we hold (data/filings/*_submissions.json, snapshot 20261229): the days on which Microsoft, Alphabet, Amazon, Meta or Oracle filed a price sheet (form FWP), and the longest gaps.
   Left out: Meta 26 and 27 October 2026 and Alphabet 1 to 3 June 2026, which were share sales, not bonds. The lists start in 2016 (Oracle), 2020 (Microsoft, Amazon), 2023 (Alphabet), 2024 (Meta).
2  What they sold, by two-month window. 2026: Yield Theory's list, read 29 December. 2025: press (Oracle 18, Meta 30, Alphabet 17.5 and 7.5 in euros, Amazon 15); the list's own 2025 total for the
   four besides Oracle, 82.7, agrees once spring's 12.5 is added. Ordinary bonds in any currency, in US dollars. No convertibles, shares, loans or vehicles.
"""
import json
from datetime import date
NAMES, NOT_BONDS = ("msft", "googl", "amzn", "meta", "orcl"), {("meta", "2026-10-26"), ("meta", "2026-10-27"), ("googl", "2026-06-01"), ("googl", "2026-06-03")}
days = {}
for c in NAMES:
    r = json.load(open(f"data/filings/{c}_submissions.json"))["filings"]["recent"]
    for d, f in zip(r["filingDate"], r["form"]):
        if f == "FWP" and d >= "2025-01-01" and (c, d) not in NOT_BONDS: days.setdefault(d, set()).add(c)
D = sorted(days); gaps = sorted(((date.fromisoformat(b) - date.fromisoformat(a)).days, a, b) for a, b in zip(D, D[1:]))[::-1]
print("1. LONGEST GAPS BETWEEN PRICE SHEETS SINCE 2025");
for g in gaps[:6]: print("  ", *g)
last = date.fromisoformat(D[-1]); print(f"   now: {(date(2026, 12, 29) - last).days} days since {D[-1]} ({', '.join(days[D[-1]])}, Canadian dollars); {(date(2026, 12, 29) - date(2026, 11, 3)).days} since the last in US dollars (Meta, 3 November)")
print(f"   last winter's gap would run out on {date.fromordinal(last.toordinal() + 77)} if it repeated")
DEALS = [("2025-09-24", "Oracle", 18), ("2025-10-30", "Meta", 30), ("2025-11-03", "Alphabet", 25), ("2025-11-17", "Amazon", 15), ("2026-02-02", "Oracle", 25), ("2026-02-09", "Alphabet", 20), ("2026-02-10", "Alphabet", 7.5), ("2026-03-10", "Amazon", 37),
         ("2026-03-11", "Amazon", 16.8), ("2026-04-30", "Meta", 25), ("2026-05-05", "Alphabet", 16.7), ("2026-05-15", "Alphabet", 3.6), ("2026-06-08", "Amazon", 10), ("2026-07-07", "Amazon", 25), ("2026-08-06", "Alphabet", 25), ("2026-09-09", "Amazon", 5.8),
         ("2026-10-29", "Microsoft", 25), ("2026-11-02", "Oracle", 10), ("2026-11-02", "Alphabet", 6.7), ("2026-11-03", "Meta", 15), ("2026-11-04", "Meta", 10.1), ("2026-11-19", "Alphabet", 4.2)]
print("\n2. SOLD BY TWO-MONTH WINDOW, $bn"); W = {}
for d, _, x in DEALS: y, m = d[:4], (int(d[5:7]) - 1) // 2; W[y, m] = W.get((y, m), 0) + x
for (y, m), x in sorted(W.items()): print(f"   {y} {'Jan-Feb Mar-Apr May-Jun Jul-Aug Sep-Oct Nov-Dec'.split()[m]}  {x:5.1f}")
print(f"   2026 in all {sum(x for d, _, x in DEALS if d[:4] == '2026'):.1f}")
for bar in (30, 35, 40, 50): k = sum(x >= bar for x in W.values()); print(f"   {bar} or more: {k} of {len(W)}, rule of succession {(k + 1) / (len(W) + 2):.2f}")
print("   by day in January and February 2026:", [(d, n, x) for d, n, x in DEALS if d[:7] in ("2026-01", "2026-02")])
