"""
a046_m2_dates.py -- light M2 (CoreWeave's distance to default below 1.0 at a month-end) after market.balance_date. Rebuilt with separate code.

1 which balance sheet each month-end uses, old rule (45 days after the quarter) and new (filed by that day)   2 the reading under both, month by month and on the crossing days
3 the same for Oracle   4 Astra AS013: the "due in twelve months" tag is a calendar-year figure in the June and September reports; how much that matters

    python3 -B audit/m2/a046_m2_dates.py
"""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[2]
R = None


def facts(co):
    return json.load(open(ROOT / f"data/{co}_companyfacts.json"))["facts"]["us-gaap"]


def inst(f, tag):
    """end -> (value first filed, date first filed)"""
    o = {}
    for x in sorted(f.get(tag, {}).get("units", {}).get("USD", []), key=lambda x: x["filed"]):
        if "start" not in x:
            o.setdefault(x["end"], (x["val"], x["filed"]))
    return o


def merton(E, s, F, r):
    """asset value and volatility by nested root finding; distance to default over one year"""
    def V_of(sv):
        g = lambda V: V * norm.cdf(d1(V, sv)) - F * np.exp(-r) * norm.cdf(d1(V, sv) - sv) - E
        return brentq(g, E * .5, E + 3 * F + 1)
    d1 = lambda V, sv: (np.log(V / F) + r + sv * sv / 2) / sv
    h = lambda sv: V_of(sv) * norm.cdf(d1(V_of(sv), sv)) * sv - s * E
    sv = brentq(h, .02, 3)
    V = V_of(sv)
    return (np.log(V / F) + r - sv * sv / 2) / sv


def main():
    sys.path.insert(0, str(ROOT / "src"))
    import market as mk
    px = pd.read_csv(ROOT / "data/crwv_us_d.csv", parse_dates=["Date"]).set_index("Date").Close
    f = facts("crwv")
    A, D, U = inst(f, "Assets"), inst(f, "DebtInstrumentCarryingAmount"), inst(f, "LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths")
    print("   CoreWeave balance sheets:", {k: v[1] for k, v in sorted(A.items())[-6:]})
    print("   debt, due tag ($B):", {k: (round(D[k][0] / 1e9, 2), round(U[k][0] / 1e9, 2)) for k in sorted(set(D) & set(U))[-6:]})
    old = lambda day: max(k for k in A if pd.Timestamp(k) <= day - pd.Timedelta(days=45))
    new = lambda day: max(k for k, v in A.items() if v[1] <= str(day.date()))
    rate = float(pd.read_csv(ROOT / "results/market_distance_to_default.csv").set_index("company").r["crwv"])
    trend = pd.read_csv(ROOT / "results/market_crwv_dd_trend.csv")
    F_ = lambda k, due=None: (lambda u: u + .5 * max(D[k][0] - u, 0))(U[k][0] if due is None else due)
    def one(day, k, r, due=None):
        s = px[px.index <= day]; ret = np.log(s).diff().dropna().tail(252); sg = ret.std() * np.sqrt(252)
        n = mk.shares(mk.cf.load_facts(str(ROOT / "data/crwv_companyfacts.json")), pd.Timestamp(k))[0]
        return merton(s.iloc[-1] * n, sg, F_(k, due), r)
    print("1-2. Month-ends")
    for t in trend.date:
        day = pd.Timestamp(t); a, b = old(day), new(day)
        if a not in D or b not in D:
            print(f"   {t}: published {float(trend.set_index('date').dd[t]):.3f}; balance sheets old {a}, new {b} (debt not tagged)"); continue
        x, y = one(day, a, rate), one(day, b, rate)
        print(f"   {t}: old rule {a} {x:.3f}; new rule {b} {y:.3f}; published {float(trend.set_index('date').dd[t]):.3f}{'   <- differ' if a != b else ''}")
    print("   Days since September when the two rules used different balance sheets, and the reading under each")
    prev = None
    for day in px.index[px.index >= "2026-09-01"]:
        a, b = old(day), new(day)
        x, y = one(day, a, rate), one(day, b, rate)
        if a != b or (prev is not None and (prev < 1) != (y < 1)):
            print(f"   {day.date()}: old {x:.3f}, new {y:.3f}")
        prev = y
    last = px.index[-1]; print(f"   latest, {last.date()}: {one(last, new(last), rate):.3f}")
    print("3. Oracle, latest price")
    g = facts("orcl"); n1, n2 = inst(g, "LongTermNotesAndLoans"), inst(g, "NotesPayableCurrent"); pub = pd.read_csv(ROOT / "results/market_distance_to_default.csv").set_index("company").loc["orcl"]
    for k in ("2026-08-31", "2026-11-30"):
        if k in n1 and k in n2:
            debt, due = n1[k][0] + n2[k][0], n2[k][0]; F = due + .5 * (debt - due)
            print(f"   balance sheet {k}, filed {n1[k][1]}: debt {debt / 1e9:.1f}, due within a year {due / 1e9:.1f}; distance {merton(pub.equity, pub.sigma_E, F, pub.r):.2f}")
    print(f"   published: balance sheet {pub.balance_sheet}, debt {pub.total_debt / 1e9:.1f}, distance {pub.merton_dd:.2f}")
    print("4. The due figure (Astra AS013). The 'next twelve months' tag holds CALENDAR 2027; the rest of 2026 is on its own line in the 10-Q's table")
    # rest of 2026, 2027 (debt note), share of 2027 inside twelve months if spread evenly, and debt shown as current on the balance sheet (recourse + non-recourse)
    left = {"2026-06-30": (4.413e9, 6.184e9, .5, 6.235e9 + 1.278e9), "2026-09-30": (2.433e9, 10.974e9, .75, 9.183e9 + 1.389e9)}
    for t in ("2026-08-31", "2026-09-30", "2026-10-31", "2026-11-30", str(last.date())):
        day = pd.Timestamp(t); k = new(day); a_, b_, w, cur = left[k]; due = a_ + w * b_
        assert abs(U[k][0] - b_) < 1e6
        print(f"   {t}: with the tag ({b_ / 1e9:.2f}) {one(day, k, rate):.3f}; balance sheet's current debt ({cur / 1e9:.2f}) {one(day, k, rate, cur):.3f}; twelve months, spread evenly ({due / 1e9:.2f}) {one(day, k, rate, due):.3f}; least ({a_ / 1e9:.2f}) {one(day, k, rate, a_):.3f}; most ({(a_ + b_) / 1e9:.2f}) {one(day, k, rate, a_ + b_):.3f}")


if __name__ == "__main__":
    main()
