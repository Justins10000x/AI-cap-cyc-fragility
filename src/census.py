"""
census.py -- the financing-structure census, v1 (audit proposal R005; audit/r005_acceptance.md).

How the loop's borrowers are financed, node by node and quarter by quarter:
  Minsky class   hedge        trailing-4-quarter operating cash flow covers interest + principal due
                 speculative  it covers interest only
                 Ponzi        it doesn't cover interest
                 (variant: current operating-lease liabilities added to principal due)
  headline       the share of the nodes' total debt held by speculative and Ponzi units
  SRISK          k*D - (1-k)*E*(1 - LRMES), k = 8%, D = book debt + lease liabilities,
                 LRMES = 1 - 0.6^beta, beta vs SPY over 252 trading days (Brownlees & Engle 2017)
The node list is fixed in reported/census_nodes.csv before anything is computed. v1 computes the
nodes admitted under rule (a); rule-(b) candidates are added only once their principal-business line
is quoted from a filing, and nodes are never removed for distress. Hidden leverage from filing text
(acceptance items 5 and 6) is v2.

Tag rules, fixed before computing (the first tag with a value is used; the one used is recorded):
  interest      interest expense (InterestExpenseNonoperating, InterestExpense, InterestExpenseDebt)
                plus InterestCostsCapitalized where tagged, for every node; cash paid (InterestPaidNet,
                InterestPaid) is reported beside it. (Changed 12 Dec 2026, audit finding A013: v1
                used cash paid where tagged, which excludes capitalised interest and mixed concepts
                across nodes.)
                Where no expense tag covers the four quarters, cash paid is used, labelled.
  variant       operating cash flow excluding increases in deferred revenue
                (IncreaseDecreaseInContractWithCustomerLiability), so customer prepayments don't
                carry a node's class (A013)
  principal due LongTermDebtCurrent, DebtCurrent, NotesPayableCurrent; CoreWeave's two balance-sheet
                lines since June 2026 (current_debt.py); then the "next twelve months" maturity tag. In a
                quarterly report that tag holds the next calendar year (Astra AS013, 24 Dec 2026), so
                the rest of this year is added and the figure is labelled "at most";
                plus FinanceLeaseLiabilityCurrent ("n/t" if not tagged)
  debt          LongTermDebt; else LongTermDebtNoncurrent + LongTermDebtCurrent; else
                LongTermNotesAndLoans + NotesPayableCurrent/DebtCurrent; else
                DebtInstrumentCarryingAmount; plus FinanceLeaseLiability

    python src/census.py
"""
from __future__ import annotations
import os

import numpy as np
import pandas as pd

import circular_funding as cf
import current_debt

DATA = os.environ.get("DATA_DIR", "data")
REPORTED = os.environ.get("REPORTED_DIR", "reported")
K_PRUDENTIAL, MARKET_FALL = 0.08, 0.40
INTEREST_CASH = ("InterestPaidNet", "InterestPaid")
INTEREST_EXPENSE = ("InterestExpenseNonoperating", "InterestExpense", "InterestExpenseDebt")
PRINCIPAL = ("LongTermDebtCurrent", "DebtCurrent", "NotesPayableCurrent")


def nodes(path: str = None) -> pd.DataFrame:
    n = pd.read_csv(path or os.path.join(REPORTED, "census_nodes.csv"))
    return n[n.status == "admitted"]


def _at(facts: dict, tags, date) -> tuple:
    """(value, tag) of the first tag with an instant value at exactly this date; (nan, 'n/t') if none."""
    for t in tags:
        s = cf.instant(facts, t)
        if date in s.index and s[date] == s[date]:
            return float(s[date]), t
    return np.nan, "n/t"


def principal_due(co: str, facts: dict, date) -> tuple:
    """(debt due within a year at this balance date, where it comes from)"""
    v, t = _at(facts, PRINCIPAL, date)
    if v != v and co == "crwv":
        s = current_debt.crwv(facts, DATA, REPORTED)
        if date in s.index:
            return float(s[date]), "RecourseDebtCurrent + NonRecourseDebtCurrent (filing)"
    if v != v:
        v, t = _at(facts, (current_debt.NEXT,), date)
        rest = cf.instant(facts, current_debt.REST)
        if v == v and date in rest.index:                    # a quarterly report: NEXT is the next calendar year, REST what is left of this one
            v, t = v + float(rest[date]), "at most: rest of this year + all of next (maturity tags)"
    return v, t


def _q4(facts: dict, tag: str, date) -> float:
    """Trailing four quarters of a flow tag ending at date (nan unless all four quarters exist)."""
    q = cf.quarterly(facts, tag)
    if q.empty:
        return np.nan
    q = q[q.index <= date].tail(4)
    if len(q) < 4 or q.index[-1] != date or (q.index[-1] - q.index[0]).days > 300:
        return np.nan
    return float(q.sum())


def interest_cash_4q(facts: dict, date) -> tuple:
    for t in INTEREST_CASH:
        v = _q4(facts, t, date)
        if v == v:
            return v, t
    return np.nan, "n/t"


def interest_4q(facts: dict, date) -> tuple:
    for t in INTEREST_EXPENSE:
        v = _q4(facts, t, date)
        if v == v:
            cap = _q4(facts, "InterestCostsCapitalized", date)
            return (v + cap, f"{t} + InterestCostsCapitalized") if cap == cap else (v, f"{t} (capitalised n/t)")
    v, t = interest_cash_4q(facts, date)          # last resort, labelled: expense not tagged for 4 quarters
    return (v, f"{t} (cash paid; expense n/t)") if v == v else (np.nan, "n/t")


def debt_total(facts: dict, date) -> tuple:
    v, t = _at(facts, ("LongTermDebt",), date)
    if v != v:
        a, _ = _at(facts, ("LongTermDebtNoncurrent",), date)
        b, _ = _at(facts, ("LongTermDebtCurrent",), date)
        v, t = (a + b, "LongTermDebtNoncurrent + LongTermDebtCurrent") if a == a and b == b else (np.nan, "n/t")
    if v != v:
        a, _ = _at(facts, ("LongTermNotesAndLoans",), date)
        b, tb = _at(facts, ("NotesPayableCurrent", "DebtCurrent"), date)
        v, t = (a + b, f"LongTermNotesAndLoans + {tb}") if a == a and b == b else (np.nan, "n/t")
    if v != v:
        v, t = _at(facts, ("DebtInstrumentCarryingAmount",), date)
    fl, _ = _at(facts, ("FinanceLeaseLiability",), date)
    return v, t, (0.0 if fl != fl else fl), fl == fl


def classify(ocf: float, interest: float, principal: float) -> str:
    if any(x != x for x in (ocf, interest, principal)):
        return "n/t"
    if ocf >= interest + principal:
        return "hedge"
    return "speculative" if ocf >= interest else "Ponzi"


def node_quarters(co: str, n_quarters: int = 8) -> pd.DataFrame:
    f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
    ocf_q = cf.quarterly(f, "NetCashProvidedByUsedInOperatingActivities")
    rows = []
    for d in ocf_q.index[-n_quarters:]:
        ocf = _q4(f, "NetCashProvidedByUsedInOperatingActivities", d)
        it, it_tag = interest_4q(f, d)
        ic, ic_tag = interest_cash_4q(f, d)
        dr = _q4(f, "IncreaseDecreaseInContractWithCustomerLiability", d)
        pr, pr_tag = principal_due(co, f, d)
        flc, flc_tag = _at(f, ("FinanceLeaseLiabilityCurrent",), d)
        olc, _ = _at(f, ("OperatingLeaseLiabilityCurrent",), d)
        due = pr + (0.0 if flc != flc else flc)
        debt, debt_tag, fl, fl_ok = debt_total(f, d)
        rows.append(dict(node=co, quarter_end=d.date(), ocf_4q=ocf, interest_4q=it, interest_source=it_tag,
                         interest_cash_4q=ic, interest_cash_source=ic_tag,
                         ocf_ex_deferred_revenue_4q=ocf - dr if dr == dr else np.nan,
                         principal_due=pr, principal_source=pr_tag,
                         finance_lease_current="n/t" if flc != flc else flc, principal_plus_leases=due,
                         operating_lease_current="n/t" if olc != olc else olc,
                         debt=debt, debt_source=debt_tag, finance_leases="n/t" if not fl_ok else fl,
                         debt_incl_finance_leases=debt + fl if debt == debt else np.nan,
                         minsky=classify(ocf, it, due),
                         minsky_with_operating_leases=classify(ocf, it, due + (0.0 if olc != olc else olc)),
                         minsky_ex_prepayments=classify(ocf - dr if dr == dr else np.nan, it, due)))
    return pd.DataFrame(rows)


def headline(panel: pd.DataFrame, col: str = "minsky") -> pd.DataFrame:
    """Per calendar quarter: share of node debt in speculative + Ponzi units, and node counts by class."""
    p = panel.copy()
    p["quarter"] = pd.PeriodIndex(pd.to_datetime(p.quarter_end), freq="Q")
    out = []
    for q, g in p.groupby("quarter"):
        known = g[g[col] != "n/t"]
        weak = known[known[col].isin(["speculative", "Ponzi"])].debt_incl_finance_leases.sum()
        tot = known.debt_incl_finance_leases.sum()
        out.append(dict(quarter=str(q), nodes=len(g), hedge=int((g[col] == "hedge").sum()),
                        speculative=int((g[col] == "speculative").sum()), ponzi=int((g[col] == "Ponzi").sum()),
                        not_tagged=int((g[col] == "n/t").sum()),
                        debt_bn=tot / 1e9, share_debt_speculative_or_ponzi=weak / tot if tot else np.nan,
                        weak_nodes=", ".join(known[known[col].isin(["speculative", "Ponzi"])].node)))
    return pd.DataFrame(out)


def srisk(co: str, ticker: str, asof=None, window: int = 252) -> dict:
    import market as mk
    f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
    px, spy = mk.prices(ticker), mk.prices("SPY")
    if asof is not None:
        px, spy = px[px.index <= pd.Timestamp(asof)], spy[spy.index <= pd.Timestamp(asof)]
    r = pd.concat([np.log(px).diff(), np.log(spy).diff()], axis=1, keys=["x", "m"]).dropna().tail(window)
    beta = float(np.cov(r.x, r.m)[0, 1] / np.var(r.m, ddof=1))
    cutoff = mk.balance_date(f, px.index[-1])                # the newest balance sheet filed by then
    n, _ = mk.shares(f, cutoff)
    E = float(px.iloc[-1] * n)
    ends = sorted({e for t in ("LongTermDebt", "LongTermDebtNoncurrent", "LongTermNotesAndLoans", "DebtInstrumentCarryingAmount")
                   for e in cf.instant(f, t).index if e <= cutoff})
    debt = np.nan
    for e in reversed(ends):
        v, tag, fl, _ = debt_total(f, e)
        if v == v:
            debt, date, debt_tag = v + fl, e, tag
            break
    ol, _ = _at(f, ("OperatingLeaseLiability",), date)
    D = debt + (0.0 if ol != ol else ol)
    lrmes = 1 - (1 - MARKET_FALL) ** beta
    return dict(node=co, price_date=str(px.index[-1].date()), beta=beta, equity_bn=E / 1e9, debt_incl_leases_bn=D / 1e9,
                balance_sheet=str(date.date()), lrmes=lrmes,
                srisk_bn=(K_PRUDENTIAL * D - (1 - K_PRUDENTIAL) * E * (1 - lrmes)) / 1e9)


if __name__ == "__main__":
    N = nodes()
    panel = pd.concat([node_quarters(c) for c in N.node])
    H = headline(panel)
    Hv = headline(panel, "minsky_with_operating_leases")
    Hp = headline(panel, "minsky_ex_prepayments")
    S = pd.DataFrame([srisk(r.node, r.ticker) for r in N.itertuples()])
    os.makedirs("results", exist_ok=True)
    panel.to_csv("results/census_minsky.csv", index=False)
    H.to_csv("results/census_headline.csv", index=False)
    Hv.to_csv("results/census_headline_with_operating_leases.csv", index=False)
    Hp.to_csv("results/census_headline_ex_prepayments.csv", index=False)
    S.to_csv("results/census_srisk.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    B = lambda x: "n/t" if x != x else f"{x / 1e9:,.1f}"
    print("MINSKY CLASSES, latest quarter per node ($B, trailing 4 quarters):")
    for co, g in panel.groupby("node"):
        r = g.iloc[-1]
        print(f"  {co:5} {r.quarter_end}: OCF {B(r.ocf_4q)}, interest {B(r.interest_4q)} [{r.interest_source}], "
              f"principal due {B(r.principal_plus_leases)} [{r.principal_source}"
              f"{'' if r.finance_lease_current != 'n/t' else '; finance-lease current n/t'}], debt {B(r.debt_incl_finance_leases)} "
              f"-> {r.minsky} (with operating leases: {r.minsky_with_operating_leases}; "
              f"excluding prepayments: {r.minsky_ex_prepayments}); cash interest paid {B(r.interest_cash_4q)}")
    print("\nHEADLINE: share of node debt held by speculative or Ponzi units")
    print(H.round(3).to_string(index=False))
    print("\nVariant with current operating-lease liabilities in fixed charges:")
    print(Hv[["quarter", "hedge", "speculative", "ponzi", "share_debt_speculative_or_ponzi", "weak_nodes"]].round(3).to_string(index=False))
    print("\nSRISK (capital shortfall in a 40% market fall; negative = surplus), $B:")
    print(S.round(2).to_string(index=False))
