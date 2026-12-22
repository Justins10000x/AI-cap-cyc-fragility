"""
hidden_leverage.py -- R005 v2, items 5 and 6: a second debt total for each node, including what the
balance sheet leaves out, and distance to default and SRISK on it.

Totals ($B):
  D1  debt and finance leases, as the census counts them (census.debt_total)
  D2  D1 + operating lease liabilities + the present value of leases signed but not started
  D3  D2 + guarantees at their maximum
Purchase commitments are listed but never added: they are spending promised, not borrowing.
(Departure from item 6's wording, which would add them.)

Present value: level yearly payments over the middle of the filing's term range, starting at the middle of
its start range, discounted at the rate in reported/hidden_obligations.csv. The terms are the audit's (A024);
a low and a high case move the term by 3 years, the start by 1 and the rate by -1 / +1.5 points.
Check on the rate: Oracle's own started leases, payments of $60.7B carried at $42.5B, imply about 6.0-6.6%.

    python src/hidden_leverage.py    -> results/hidden_leverage.csv
"""
from __future__ import annotations
import os
import numpy as np
import pandas as pd

import census
import circular_funding as cf
import market as mk

DATA = os.environ.get("DATA_DIR", "data")
FILE = os.path.join("reported", "hidden_obligations.csv")
TICKERS = {"msft": "MSFT", "googl": "GOOGL", "amzn": "AMZN", "meta": "META", "orcl": "ORCL", "crwv": "CRWV", "nvda": "NVDA"}


def pv_factor(years: float, delay: float, rate: float) -> float:
    """Present value of $1 of total payments, level over `years`, the first a year after `delay`."""
    return (1 - (1 + rate) ** -years) / rate / years / (1 + rate) ** delay


def lease_pv(row, case: str = "central") -> float:
    dy, dd, dr = {"central": (0, 0, 0), "low": (3, 1, 0.015), "high": (-3, -1, -0.01)}[case]
    return row.usd_bn * pv_factor(row.terms_years + dy, max(row.start_years + dd, 0), row.rate + dr)


def risk_free() -> float:
    ff = pd.read_csv(os.path.join(DATA, "fedfunds.csv"))
    return float(pd.to_numeric(ff.iloc[:, 1], errors="coerce").dropna().iloc[-1]) / 100


def balance(co: str) -> dict:
    """Latest balance-sheet date whose debt is tagged and likely filed: D1, due within a year, operating
    leases, equity value and volatility. CoreWeave and Oracle use market.borrower_dd's figures, so
    their published distances to default are reproduced."""
    f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
    px = mk.prices(TICKERS[co])
    cutoff = px.index[-1] - pd.Timedelta(days=45)
    s = census.srisk(co, TICKERS[co])
    date = pd.Timestamp(s["balance_sheet"])
    ol, _ = census._at(f, ("OperatingLeaseLiability",), date)
    ol = 0.0 if ol != ol else ol / 1e9
    ret = np.log(px).diff().dropna().tail(252)
    out = dict(node=co, date=str(date.date()), E=s["equity_bn"], sigma_E=float(ret.std() * 252 ** 0.5), beta=s["beta"],
               lrmes=s["lrmes"], op_leases=ol, D1=s["debt_incl_leases_bn"] - ol)
    if co in mk.DEBT:
        b = mk.borrower_dd(co, TICKERS[co], risk_free())
        return dict(out, due=b["due_12m"] / 1e9, F=b["default_point"] / 1e9, sigma_E=b["sigma_E"])
    due, _ = census._at(f, census.PRINCIPAL, date)
    due = 0.0 if due != due else due / 1e9
    return dict(out, due=due, F=mk.default_point(due, out["D1"]))


def totals(co: str, H: pd.DataFrame, case: str = "central") -> dict:
    b, r = balance(co), risk_free()
    h = H[H.node == co]
    leases = h[h["item"] == "leases_not_commenced"]
    g = float(h[h["item"] == "guarantee_max"].usd_bn.sum())
    pv = float(sum(lease_pv(x, case) for x in leases.itertuples()))
    d2 = b["D1"] + b["op_leases"] + pv
    # the added obligations fall due over many years, so half of them count in the default point, as KMV
    F = {"D1": b["F"], "D2": b["F"] + 0.5 * (b["op_leases"] + pv), "D3": b["F"] + 0.5 * (b["op_leases"] + pv + g)}
    row = dict(node=co, balance_sheet=b["date"], equity=b["E"], leases_undiscounted=float(leases.usd_bn.sum()), leases_pv=pv,
               guarantees_max=g, purchase_commitments=float(h[h["item"] == "purchase_commitments"].usd_bn.sum()),
               D1=b["D1"], D2=d2, D3=d2 + g)
    for k, D in (("D1", b["D1"] + b["op_leases"]), ("D2", d2), ("D3", d2 + g)):
        row[f"dd_{k}"] = mk.merton(b["E"], b["sigma_E"], F[k], r)["dd"]
        row[f"srisk_{k}"] = census.K_PRUDENTIAL * D - (1 - census.K_PRUDENTIAL) * b["E"] * (1 - b["lrmes"])
    return row


def main() -> None:
    H = pd.read_csv(FILE)
    T = pd.DataFrame([dict(totals(c, H, case), case=case) for case in ("central", "low", "high") for c in TICKERS])
    T.to_csv("results/hidden_leverage.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
    print(T[T.case == "central"].drop(columns=["case", "balance_sheet"]).round(2).to_string(index=False))
    for case in ("low", "central", "high"):
        s = T[(T.case == case) & (T.node != "nvda")]
        print(f"six nodes, {case}: D1 {s.D1.sum():,.0f}, leases not started {s.leases_undiscounted.sum():,.0f} undiscounted, "
              f"{s.leases_pv.sum():,.0f} today; D2 {s.D2.sum():,.0f}")


if __name__ == "__main__":
    main()
