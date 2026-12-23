"""
a034b_ceilings.py -- X052's 2027 ceilings rebuilt by the audit's own route, then with the lease costs X052 leaves out.

Flows: year to date + last full year - year to date a year ago (as in A033), not T1's quarter panels. Liquid funds and debt due are X051's, checked in A033.
Leases: reported/hidden_obligations.csv, read separately by the audit in A024.

    python3 -B audit/leases/a034b_ceilings.py
"""
import csv, datetime as D, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CO = {"Microsoft": "msft", "Alphabet": "googl", "Amazon": "amzn", "Meta": "meta", "Oracle": "orcl", "CoreWeave": "crwv"}
FOUR = ("Microsoft", "Alphabet", "Amazon", "Meta")
day = D.date.fromisoformat


def flows(facts: dict, tag: str) -> dict:
    u = sorted(facts.get(tag, {}).get("units", {}).get("USD", []), key=lambda x: x["filed"])
    return {(day(x["start"]), day(x["end"])): x["val"] / 1e9 for x in u if "start" in x}


def ttm(v: dict, end: D.date, off: int = 0):
    """twelve months to `end`, or to the same date `off` years earlier"""
    ends = [k[1] for k in v if abs((end - k[1]).days - 365.25 * off) <= 5]
    if not ends:
        return None
    e = ends[0]
    s = min(k for k in v if k[1] == e)
    n = (e - s[0]).days
    if n > 350:
        return v[s]
    fy = next((x for k, x in v.items() if abs((k[1] - s[0]).days) <= 3 and (k[1] - k[0]).days > 350), None)
    py = next((x for k, x in v.items() if abs((k[1] - e).days + 365) <= 4 and abs((k[1] - k[0]).days - n) <= 4), None)
    return None if fy is None or py is None else v[s] + fy - py


def rent(full: float, wait: float, a: float, b: float) -> float:
    """leases start evenly over 0 to 2 x wait years; rent paid between years a and b"""
    n = 1000
    return full * (b - a) * sum(min(1.0, (a + (b - a) * (i + .5) / n) / (2 * wait)) for i in range(n)) / n


def main() -> None:
    x = {r["company"]: r for r in csv.DictReader(open(ROOT / "results/closed_window.csv"))}
    w = {(r["company"], r["growth_case"]): r for r in csv.DictReader(open(ROOT / "results/window_forward.csv"))}
    h = {r["node"]: r for r in csv.DictReader(open(ROOT / "reported/hidden_obligations.csv")) if r["item"] == "leases_not_commenced"}
    print("$B, middle case (half of last year's growth)\n            growth (T1)     ceiling (T1)   steady (T1) | rent: T1's 12 months, calendar 2027, 2028, all started | finance-lease principal paid, 12 months")
    tot = [0.0] * 8
    for c, k in CO.items():
        f = json.load(open(ROOT / f"data/{k}_companyfacts.json"))["facts"]["us-gaap"]
        r, end = x[c], day(x[c]["as_of"])
        v = flows(f, "NetCashProvidedByUsedInOperatingActivities")
        now, was = ttm(v, end), ttm(v, end, 1)
        g = now / was - 1
        full, wait = float(h[k]["usd_bn"]) / float(h[k]["terms_years"]), float(h[k]["start_years"])
        lag = (D.date(2026, 12, 31) - end).days / 365.25
        r0, r27, r28 = rent(full, wait, 0, 1), rent(full, wait, lag, lag + 1), rent(full, wait, lag + 1, lag + 2)
        cf = now * (1 + (g if g < 0 else g / 2))
        steady = cf - float(r["dividends"]) - r0
        ceil = steady + .75 * float(r["liquid"]) - float(r["due"])
        fl = ttm(flows(f, "FinanceLeasePrincipalPayments"), end)
        t = w[(c, "half")]
        print(f"  {c:9s} {g:6.1%} ({float(t['growth_last_year']):.1%})  {ceil:7.1f} ({float(t['ceiling']):7.1f})  {steady:6.1f} ({float(t['steady']):6.1f}) | {r0:5.1f} {r27:5.1f} {r28:5.1f} {full:5.1f} | {'no tag' if fl is None else f'{fl:.1f}'}")
        if c in FOUR:
            for i, z in enumerate((ceil, float(t["ceiling"]), steady, float(t["steady"]), r0, r27, r28, fl or 0)):
                tot[i] += z
    print(f"  the four            {tot[0]:7.1f} ({tot[1]:7.1f})  {tot[2]:6.1f} ({tot[3]:6.1f}) | {tot[4]:5.1f} {tot[5]:5.1f} {tot[6]:5.1f}       | {tot[7]:.1f}")
    print(f"  The four with calendar-2027 rent and finance-lease principal taken off: ceiling {tot[0] + tot[4] - tot[5] - tot[7]:.0f}, steady {tot[2] + tot[4] - tot[5] - tot[7]:.0f}")


if __name__ == "__main__":
    main()
