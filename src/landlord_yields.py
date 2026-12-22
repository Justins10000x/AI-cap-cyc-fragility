"""
landlord_yields.py -- what new campus notes cost: yield at issue on junk-rated notes with first claim on one leased site
(reported/landlord_yields.csv), the readings behind light Y10 (WATCHLIST v1.11).

Yield is simple: twice-yearly coupons, all principal at the end. Many notes repay early, which makes the true yield on a
discounted note a little higher. The baseline was named before the table was opened (experiments/log.csv X049).

    python3 src/landlord_yields.py     -> results/landlord_yields.csv
"""
from __future__ import annotations
import pandas as pd

FILE = "reported/landlord_yields.csv"
STRESS, EASING, WINDOW = 13.0, 8.0, 190


def ytm(price: float, coupon: float, years: float) -> float:
    """Percent a year, compounded twice a year."""
    n, lo, hi = int(round(2 * years)), 0.0, 100.0
    for _ in range(100):
        m = (lo + hi) / 2
        d = 1 + m / 200
        lo, hi = (m, hi) if sum(coupon / 2 / d ** k for k in range(1, n + 1)) + 100 / d ** n > price else (lo, m)
    return (lo + hi) / 2


def load(path: str = FILE) -> pd.DataFrame:
    t = pd.read_csv(path, parse_dates=["date"])
    t["yield_pct"] = [ytm(p, c, y) for p, c, y in zip(t.price, t.coupon_pct, t.years)]
    return t.sort_values("date", kind="stable").reset_index(drop=True)


def qualifying(t: pd.DataFrame) -> pd.DataFrame:
    return t[(t.campus_note == "yes") & (t.investment_grade == "no") & (t.size_usd_bn >= 0.5) & t.years.between(4.5, 7.5)]


def baseline(q: pd.DataFrame, up: float, down: float, today: pd.Timestamp, window: int = WINDOW) -> dict:
    """Share of deals followed within the window by one at least `up` points dearer, or `down` points cheaper."""
    out = {}
    for name, hit in (("stress", lambda a, b: b >= a + up), ("easing", lambda a, b: b <= a - down)):
        res = []
        for r in q.itertuples():
            nxt = q[(q.date > r.date) & (q.date <= r.date + pd.Timedelta(days=window))]
            h = any(hit(r.yield_pct, y) for y in nxt.yield_pct)
            if h or r.date + pd.Timedelta(days=window) <= today:
                res.append(h)
        out[name] = (sum(res), len(res))
    return out


def main() -> None:
    t = load()
    q = qualifying(t)
    t.assign(date=t.date.dt.date, counts=t.index.isin(q.index))[["date", "issuer", "tenant", "size_usd_bn", "coupon_pct", "price", "yield_pct", "counts"]].to_csv(
        "results/landlord_yields.csv", index=False, float_format="%.3f")
    print(t[["date", "issuer", "tenant", "size_usd_bn", "yield_pct"]].round(2).to_string(index=False))
    last = q.iloc[-1]
    b = baseline(q, round(STRESS - 10.9, 9), round(10.9 - EASING, 9), pd.Timestamp("2026-12-23"))
    print(f"last: {last.issuer} {last.yield_pct:.1f}%. Baseline from 10.9%: stress {b['stress']}, easing {b['easing']}")


if __name__ == "__main__":
    main()
