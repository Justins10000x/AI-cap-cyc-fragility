"""
market.py -- fragility read from market prices (daily, no filing lag).

1. Breadth: equal-weight S&P 500 (RSP) / cap-weight S&P 500 (SPY). A falling ratio means a few
   giants carry the index; before the 2000 peak equal-weight lagged badly.
2. Absorption ratio (Kritzman, Li, Page & Rigobon 2011): share of the total variance of a basket's
   daily returns explained by its first k principal components (k ~ N/5), over a rolling window.
   High = tightly coupled = shocks spread fast. Its standardised 15-day vs 1-year shift is the
   published warning measure.
3. Distance to default (Merton 1974, as in KMV): equity is a call option on the firm's assets;
   solve for asset value and volatility from equity value and volatility, then
   DD = [ln(V/F) + (r - sigma_V^2/2) T] / (sigma_V sqrt T), with default point
   F = debt due within a year + half of the rest (KMV convention), T = 1.
   Also the "naive" DD of Bharath & Shumway (2008), which needs no solving.

Limits: the absorption ratio needs the basket's prices (fetch_data.py AI_BASKET); CoreWeave's
share count is its latest quarterly weighted average; Merton's model is a stylised benchmark --
its probabilities are not calibrated default rates, so the DISTANCE and its trend are the
informative part.
"""
from __future__ import annotations
import os
import numpy as np, pandas as pd
from scipy.stats import norm
from scipy.optimize import fsolve
import circular_funding as cf

DATA = os.environ.get("DATA_DIR", "data")
AI_BASKET = ["NVDA", "AMD", "AVGO", "TSM", "MU", "ASML", "AMAT", "MSFT", "GOOGL", "AMZN", "META", "ORCL"]


def prices(ticker: str) -> pd.Series:
    p = os.path.join(DATA, f"{ticker.lower()}_us_d.csv")
    d = pd.read_csv(p, parse_dates=["Date"]).set_index("Date")
    return d.Close.rename(ticker)


# ---------------------------------------------------------------- 1. breadth
def breadth(rsp: pd.Series, spy: pd.Series) -> pd.DataFrame:
    x = pd.concat([rsp, spy], axis=1, keys=["rsp", "spy"], sort=True).dropna()
    x["ratio"] = x.rsp / x.spy
    x["ratio_vs_peak"] = x.ratio / x.ratio.cummax() - 1
    x["ratio_6m"] = x.ratio.pct_change(126, fill_method=None)
    return x


# ---------------------------------------------------------------- 2. absorption ratio
def absorption_ratio(returns: pd.DataFrame, k: int, window: int = 500, halflife: int = 250) -> pd.Series:
    """Fraction of variance explained by the top-k eigenvectors of the exponentially weighted
    covariance of daily returns over a rolling window (KLPR 2011 settings by default)."""
    r = returns.dropna()
    w = 0.5 ** (np.arange(window)[::-1] / halflife)
    w = w / w.sum()
    out = {}
    for i in range(window, len(r) + 1):
        x = r.iloc[i - window:i].values
        xc = x - (w[:, None] * x).sum(0)
        cov = (w[:, None] * xc).T @ xc
        ev = np.linalg.eigvalsh(cov)[::-1]
        out[r.index[i - 1]] = ev[:k].sum() / ev.sum()
    return pd.Series(out, name="absorption_ratio")


def ar_shift(ar: pd.Series) -> pd.Series:
    """Standardised shift: (15-day mean - 1-year mean) / 1-year std (KLPR)."""
    return ((ar.rolling(15).mean() - ar.rolling(252).mean()) / ar.rolling(252).std()).rename("ar_shift")


# ---------------------------------------------------------------- 3. distance to default
def merton(E: float, sigma_E: float, F: float, r: float, T: float = 1.0) -> dict:
    """Solve E = V N(d1) - F e^{-rT} N(d2) and sigma_E E = N(d1) sigma_V V for V, sigma_V."""
    def eqs(z):
        V, sV = np.exp(z[0]), np.exp(z[1])
        d1 = (np.log(V / F) + (r + sV ** 2 / 2) * T) / (sV * np.sqrt(T))
        d2 = d1 - sV * np.sqrt(T)
        return [(V * norm.cdf(d1) - F * np.exp(-r * T) * norm.cdf(d2)) / E - 1,
                norm.cdf(d1) * sV * V / (sigma_E * E) - 1]
    x0 = [np.log(E + F), np.log(sigma_E * E / (E + F))]
    z, info, ok, msg = fsolve(eqs, x0, full_output=True)
    V, sV = np.exp(z)
    dd = (np.log(V / F) + (r - sV ** 2 / 2) * T) / (sV * np.sqrt(T))
    return dict(V=V, sigma_V=sV, dd=dd, pd=norm.cdf(-dd), converged=ok == 1)


def naive_dd(E: float, sigma_E: float, F: float, mu: float, T: float = 1.0) -> dict:
    """Bharath & Shumway (2008): sigma_D = 0.05 + 0.25 sigma_E; asset vol a value-weighted mix."""
    sD = 0.05 + 0.25 * sigma_E
    sV = E / (E + F) * sigma_E + F / (E + F) * sD
    dd = (np.log((E + F) / F) + (mu - sV ** 2 / 2) * T) / (sV * np.sqrt(T))
    return dict(sigma_V=sV, dd=dd, pd=norm.cdf(-dd))


def default_point(due_12m: float, total_debt: float) -> float:
    return due_12m + 0.5 * max(total_debt - due_12m, 0.0)


def shares(facts: dict, cutoff=None) -> tuple[float, str]:
    """Latest share count (period-end figure, else latest quarterly weighted average) with end <= cutoff."""
    for tag in ("CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"):
        if tag in facts and "shares" in facts[tag]["units"]:
            df = pd.DataFrame(facts[tag]["units"]["shares"])
            df["end"] = pd.to_datetime(df.end)
            if "start" in df:
                st = pd.to_datetime(df.start)
                df = df[~((df.end.dt.year - st.dt.year) > 50)]          # sentinel open-ended periods
                df = df[(df.end - st[df.index]).dt.days.fillna(0) < 100]
            if cutoff is not None:
                df = df[df.end <= pd.Timestamp(cutoff)]
            if len(df):
                df = df.sort_values(["end", "filed"])
                return float(df.val.iloc[-1]), f"{tag} {df.end.iloc[-1].date()}"
    raise KeyError("no share count")


def balance_date(facts: dict, day) -> pd.Timestamp:
    """The newest balance sheet that had been FILED by `day` (each period's first filing date). Until 23 Dec 2026 this was guessed as "45 days old
    or more", which left Oracle on its August balance sheet after November's was filed on 15 December (found by Astra, AS011)."""
    first = {}
    for tag in ("StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "Liabilities", "Assets"):
        for units in facts.get(tag, {}).get("units", {}).values():
            for o in units:
                if o.get("form", "").startswith(("10-", "20-F", "S-1", "424")):
                    e = o["end"]
                    first[e] = min(first.get(e, "9999"), o["filed"])
    ends = [e for e, f in first.items() if f <= pd.Timestamp(day).strftime("%Y-%m-%d")]
    if not ends:
        raise ValueError(f"no balance sheet filed by {pd.Timestamp(day).date()}")
    return pd.Timestamp(max(ends))


DEBT = {"crwv": ("DebtInstrumentCarryingAmount", None),                              # due within a year: current_debt.crwv
        "orcl": ("LongTermNotesAndLoans", ("NotesPayableCurrent", "DebtCurrent"))}     # quarterly filings use the first, yearly ones the second


def at_date(facts: dict, tags, date) -> float:
    """The figure at exactly this balance date, from the first tag that has one. An older figure is never used in its place: Oracle's debt due was
    May's $7.2B in September's and December's sums."""
    tags = (tags,) if isinstance(tags, str) else tags
    for t in tags:
        s = cf.instant(facts, t)
        if date in s.index and s[date] == s[date]:
            return float(s[date])
    raise ValueError(f"none of {tags} at {pd.Timestamp(date).date()}")


def debt_and_leases(co: str, facts: dict, cutoff) -> tuple:
    """(debt, due within a year, operating and finance leases, their part due within a year) at one balance date"""
    debt_tag, due_tag = DEBT[co]
    debt = at_date(facts, debt_tag, cutoff)
    if co == "crwv":
        import current_debt
        s = current_debt.crwv(facts, DATA)
        if cutoff not in s.index:
            raise ValueError(f"no current debt for CoreWeave at {pd.Timestamp(cutoff).date()}: download its newest filing")
        due = float(s[cutoff])
    else:
        due = at_date(facts, due_tag, cutoff)
    if co == "orcl":
        debt = debt + due           # Oracle's notes tag is the non-current part
    def lease(tag):
        try:
            return at_date(facts, tag, cutoff)
        except ValueError:
            return 0.0
    return debt, due, lease("OperatingLeaseLiability") + lease("FinanceLeaseLiability"), lease("OperatingLeaseLiabilityCurrent") + lease("FinanceLeaseLiabilityCurrent")


def borrower_dd(co: str, ticker: str, r: float, asof=None) -> dict:
    f = cf.load_facts(os.path.join(DATA, f"{co}_companyfacts.json"))
    px = prices(ticker)
    if asof is not None:
        px = px[px.index <= pd.Timestamp(asof)]
    ret = np.log(px).diff().dropna().tail(252)
    sigma_E = ret.std() * np.sqrt(252)
    mu = float(px.iloc[-1] / px.iloc[-253] - 1) if len(px) > 253 else float(np.exp(ret.sum()) - 1)
    cutoff = balance_date(f, px.index[-1])          # point in time: the newest balance sheet filed by then
    n, n_src = shares(f, cutoff)
    E = px.iloc[-1] * n
    debt, due, leases, lease_due = debt_and_leases(co, f, cutoff)
    F = default_point(due, debt)
    m, nv = merton(E, sigma_E, F, r), naive_dd(E, sigma_E, F, mu)
    # variant: leases counted as debt (operating + finance lease liabilities, current parts due in 12m)
    F_l = default_point(due + lease_due, debt + leases)
    m_l = merton(E, sigma_E, F_l, r)
    return dict(company=co, price_date=str(px.index[-1].date()), price=px.iloc[-1], shares=n, shares_source=n_src,
                balance_sheet=str(cutoff.date()), equity=E, sigma_E=sigma_E, total_debt=debt, due_12m=due, default_point=F, r=r, mu=mu,
                merton_dd=m["dd"], merton_pd=m["pd"], merton_converged=m["converged"], asset_vol=m["sigma_V"],
                naive_dd=nv["dd"], naive_pd=nv["pd"], leases=leases, default_point_with_leases=F_l,
                merton_dd_with_leases=m_l["dd"])


def cds_implied_hazard(spread_bp: float, recovery: float = 0.4) -> float:
    """Annual default intensity implied by a CDS spread (credit-triangle approximation)."""
    return spread_bp / 1e4 / (1 - recovery)


if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)
    pd.set_option("display.width", 200)
    b = breadth(prices("RSP"), prices("SPY"))
    b.to_csv("results/market_breadth.csv")
    last = b.iloc[-1]
    print(f"breadth, equal-weight / cap-weight S&P 500 ({b.index[-1].date()}): {last.ratio_vs_peak:+.1%} vs its peak "
          f"({b.ratio.idxmax().date()}); 6-month change {last.ratio_6m:+.1%}")
    yr = b.ratio.resample("YE").last().pct_change(fill_method=None).dropna()
    print("  yearly change in the ratio, last 8 years:", ", ".join(f"{d.year} {v:+.0%}" for d, v in yr.tail(8).items()))
    dz = b[(b.index >= "1999-01-01") & (b.index <= "2002-12-31")]
    if len(dz):
        print(f"  1999-2002 for reference: ratio {dz.ratio.iloc[0]:.3f} -> min {dz.ratio.min():.3f} "
              f"({dz.ratio.idxmin().date()}) -> {dz.ratio.iloc[-1]:.3f}")

    ff = pd.read_csv(os.path.join(DATA, "fedfunds.csv")).dropna()
    r = float(pd.to_numeric(ff.iloc[:, 1], errors="coerce").dropna().iloc[-1]) / 100
    rows = []
    for co, tk in (("crwv", "CRWV"), ("orcl", "ORCL")):
        if os.path.exists(os.path.join(DATA, f"{tk.lower()}_us_d.csv")):
            rows.append(borrower_dd(co, tk, r))
        else:
            print(f"  {tk}: no price file yet (run fetch_data.py)")
    if rows:
        D = pd.DataFrame(rows).set_index("company")
        D.to_csv("results/market_distance_to_default.csv")
        for co, x in D.iterrows():
            print(f"\n{co.upper()} distance to default ({x.price_date}, r={x.r:.2%}): equity ${x.equity/1e9:.1f}B, "
                  f"equity vol {x.sigma_E:.0%}, debt ${x.total_debt/1e9:.1f}B (due in 12m ${x.due_12m/1e9:.1f}B), "
                  f"default point ${x.default_point/1e9:.1f}B")
            print(f"  Merton DD {x.merton_dd:.2f} (1-year PD {x.merton_pd:.1%}, asset vol {x.asset_vol:.0%}, "
                  f"converged={x.merton_converged}); naive DD {x.naive_dd:.2f} (PD {x.naive_pd:.1%})")
            print(f"  with leases as debt (${x.leases/1e9:.1f}B; default point ${x.default_point_with_leases/1e9:.1f}B): "
                  f"Merton DD {x.merton_dd_with_leases:.2f}")
            print(f"  shares: {x.shares/1e6:,.0f}M ({x.shares_source})")
        # rolling Merton DD for CoreWeave, month-ends, to see the trend
        px = prices("CRWV")
        trend = []
        for d in pd.date_range(px.index[0] + pd.Timedelta(days=200), px.index[-1], freq="ME"):
            try:
                x = borrower_dd("crwv", "CRWV", r, asof=d)
                trend.append(dict(date=d.date(), dd=x["merton_dd"], naive=x["naive_dd"], vol=x["sigma_E"], equity=x["equity"]))
            except Exception:
                pass
        if trend:
            T = pd.DataFrame(trend).set_index("date")
            T.to_csv("results/market_crwv_dd_trend.csv")
            print("\nCoreWeave, month-ends (debt and shares as filed by then):")
            print(T.assign(equity=T.equity / 1e9).round(2).tail(8).to_string())
    print(f"\nCDS cross-check: CoreWeave 5y CDS 1,268bp (5 Nov 2026) -> ~{cds_implied_hazard(1268):.0%} a year "
          f"implied default intensity at 40% recovery")

    have = [t for t in AI_BASKET if os.path.exists(os.path.join(DATA, f"{t.lower()}_us_d.csv"))]
    if len(have) >= 8:
        R = np.log(pd.concat([prices(t) for t in have], axis=1, sort=True)).diff().dropna()
        R = R[R.index >= "2015-01-01"]
        ar = absorption_ratio(R, k=max(1, round(len(have) / 5)))
        sh = ar_shift(ar)
        pd.concat([ar, sh], axis=1).to_csv("results/market_absorption.csv")
        print(f"\nabsorption ratio, {len(have)} AI names, k={max(1, round(len(have) / 5))}: latest {ar.iloc[-1]:.2f} "
              f"(range since {ar.index[0].year}: {ar.min():.2f}-{ar.max():.2f}, percentile {(ar < ar.iloc[-1]).mean():.0%}); "
              f"standardised shift {sh.iloc[-1]:+.2f}")
    else:
        print(f"\nabsorption ratio: only {len(have)} of {len(AI_BASKET)} basket prices present; run fetch_data.py")
