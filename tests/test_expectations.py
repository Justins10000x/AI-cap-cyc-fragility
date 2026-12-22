"""src/expectations.py (R025): the model, the tags, the point-in-time history, and the match with the prototype."""
import pandas as pd
import pytest

import circular_funding as cf
import expectations as ex

T = pd.Timestamp("2026-12-16")


@pytest.fixture(scope="module")
def now():
    return {co: ex.observe(co, *ex.load(co, created_utc="2026-12-17T16:00"), T) for co in ex.COS}


def test_the_model_inverts_and_has_a_ceiling():
    assert ex.implied_g(ex.pv(0.12, 10.0), 10.0) == pytest.approx(0.12, abs=1e-6)
    assert ex.implied_g(1.01 * ex.pv(ex.RONIC, 10.0), 10.0) == float("inf")
    assert ex.years_15(ex.pv(0.15, 10.0, years=7), 10.0) == pytest.approx(7.0)
    assert ex.years_15(1.0, 10.0) == 0.0
    assert ex.implied_g(100.0, -1.0) != ex.implied_g(100.0, -1.0)                  # no profit, no answer
    # no growth, no reinvestment, r = 9%: ten years of an annuity plus the terminal
    flat = sum(10 / 1.09 ** t for t in range(1, 11)) + 10 * 1.03 * (1 - 0.03 / 0.09) / 0.06 / 1.09 ** 10
    assert ex.pv(0.0, 10.0) == pytest.approx(flat)


def test_central_growth_matches_the_audits_prototype_within_a_point(now):
    proto = dict(msft=0.15, googl=0.16, amzn=float("inf"), meta=0.18, orcl=0.13, nvda=0.07)       # audit/a025_output.txt, 16 Dec 2026
    for co, g in proto.items():
        got = ex.implied_g(now[co]["ev_bn"], now[co]["oi_ttm_bn"] * (1 - ex.TAX))
        assert got == g if g == float("inf") else got == pytest.approx(g, abs=0.01), co


# acceptance item 2: debt and cash at each company's latest balance date (USD bn)
PINNED = dict(msft=("2026-09-30", 35.5, 64.5), googl=("2026-09-30", 126.1, 265.1), amzn=("2026-09-30", 181.3, 114.2),
              meta=("2026-09-30", 83.7, 82.4), orcl=("2026-11-30", 134.9, 34.7), nvda=("2026-10-25", 32.4, 53.5),
              crwv=("2026-09-30", 47.5, 4.2))


@pytest.mark.parametrize("co", ex.COS)
def test_debt_and_cash_tags(now, co):
    end, debt, cash = PINNED[co]
    r = now[co]
    assert r["balance_date"] == end and r["debt_bn"] == pytest.approx(debt, abs=0.06) and r["cash_bn"] == pytest.approx(cash, abs=0.06)


def test_nothing_filed_later_is_used():
    f, raw = ex.load("nvda", created_utc="2026-12-17T16:00")
    a = ex.observe("nvda", f, raw, pd.Timestamp("2026-11-30"))        # the 10-Q for October came on 9 Dec
    assert a["oi_to"] < "2026-10-25" and a["balance_date"] < "2026-10-25"


def test_share_counts_have_no_jumps_across_splits():
    for co in ("googl", "amzn", "nvda"):
        f = ex.needed(cf.load_facts(f"{ex.DATA}/{co}_companyfacts.json"))
        n = pd.Series([ex.shares(ex.as_of(f, q.end_time), co)[0] for q in pd.period_range("2016Q3", "2026Q3", freq="Q")])
        assert n.pct_change().abs().max() < 0.08, co


def test_undoing_dividends_recovers_the_raw_price():
    days = pd.date_range("2020-01-01", "2020-12-31", freq="D")
    raw = pd.Series(100.0, index=days)
    q = [pd.Timestamp("2020-03-31"), pd.Timestamp("2020-06-30"), pd.Timestamp("2020-09-30")]
    adj = raw.copy()
    for d in q:
        adj[adj.index <= d] *= 1 - 2.0 / 100.0
    back = ex.undo_dividends(adj, pd.Series(2.0 * 50, index=q), lambda _: 50.0)
    assert back.to_numpy() == pytest.approx(raw.to_numpy())


def test_rebuilt_market_values_agree_with_the_10k_floats():
    """Microsoft and Alphabet: insiders hold a small, stable share, so float / rebuilt value must be steady."""
    for co, lo, hi in (("msft", 0.93, 1.02), ("googl", 0.84, 0.91)):
        f, raw = ex.load(co)
        s = ex.check_float(co, raw, f).float_share
        assert len(s) >= 9 and s.between(lo, hi).all(), co


def test_a_part_takes_the_newest_tag_then_the_first_listed():
    row = lambda end, v: {"units": {"USD": [dict(end=end, val=v, filed="2026-01-01", form="10-Q")]}}
    f = {"A": row("2025-09-30", 5.0), "B": row("2025-12-31", 7.0), "C": row("2025-12-31", 9.0)}
    end = pd.Timestamp("2025-12-31")
    assert ex.amount(f, [["A", "B", "C"]], end, 100) == (7.0, ["B"])
    assert ex.amount(f, [["A"]], end) == (0.0, []) and ex.amount(f, [["A"]], end, 100) == (5.0, ["A"])


def test_the_history_comparison_under_other_discount_rates(tmp_path):
    """Audit A021: at a lower rate for the past, today's reading stops looking low."""
    mk = lambda d, ev: dict(company="the five", date=d, ev_bn=ev, oi_ttm_bn=10.0)
    h = pd.DataFrame([mk("2020-12-31", 180.0), mk("2021-12-31", 200.0)])
    now = pd.DataFrame([dict(mk("2026-12-16", 170.0), years_15=ex.years_15(170.0, 8.2))])
    (tmp_path / "dgs10.csv").write_text("observation_date,DGS10\n2020-12-30,1.00\n2020-12-31,.\n2021-12-31,1.50\n2026-12-15,4.00\n")
    rates = ex.moving_rate(str(tmp_path))
    assert rates.iloc[0] == pytest.approx(0.06) and len(rates) == 3
    s = ex.rate_sensitivity(h, now, rates).set_index("history_rate")
    assert s["median"].iloc[:5].is_monotonic_decreasing and s.today["10-year + 5%"] == pytest.approx(s.today["9.0%"])
    assert s["median"]["10-year + 5%"] < s["median"]["7.0%"] and ex.moving_rate(str(tmp_path / "none")) is None
