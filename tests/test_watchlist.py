"""Tests for src/watchlist.py trigger logic (synthetic data)."""
import pandas as pd
import watchlist as wl


def G(rows):
    return pd.DataFrame(rows, columns=["company", "period", "low_usd_bn", "high_usd_bn", "given_on"]).astype(
        {"low_usd_bn": str, "high_usd_bn": str})


def R(rows):
    return pd.DataFrame(rows, columns=["indicator", "date", "value"]).astype({"value": str})


BASE = [("crwv_cds_5y_bp", "2026-11-05", 1268), ("nvda_dso_days", "2026-10-25", 64),
        ("openai_round_valuation_usd_bn", "2026-03-31", 852), ("dram_next_quarter_price_change_low_pct", "2026-11", 5),
        ("tsmc_revenue_yoy_pct", "2026-10", 59.7), ("gpu_h100_usd_hr", "2026-11", 3.5), ("gpu_b200_usd_hr", "2026-11", 8.4)]


def status(e, code):
    return e.set_index("code").loc[code, "status"]


def test_guidance_cut_thresholds():
    g = G([("A", "CY2026", 200, 200, "2026-07-30"), ("A", "CY2026", 178, 178, "2026-10-29"),
           ("B", "CY2026", 100, 100, "2026-07-30"), ("B", "CY2026", 97, 97, "2026-10-28")])
    e = wl.evaluate(R(BASE), g)
    assert status(e, "T1b") == "TRIPPED"            # A cut 11%
    assert status(e, "T1c") == "TRIPPED"            # A and B both cut in Q4 2026


def test_small_single_cut_is_clear():
    g = G([("A", "CY2026", 175, 175, "2026-07-29"), ("A", "CY2026", 170, 170, "2026-10-28")])
    e = wl.evaluate(R(BASE), g)
    assert status(e, "T1b") == "clear" and status(e, "T1c") == "clear"


def test_next_year_below_this_year():
    g = G([("A", "CY2026", 200, 200, "2026-10-29"), ("A", "CY2027", 180, 190, "2027-01-29")])
    assert wl.next_year_below_this_year(g) == ["A: CY2027 185 < CY2026 200"]


def test_gpu_and_memory_composite():
    rows = BASE[:4] + [("tsmc_revenue_yoy_pct", "2026-10", 59.7)]
    for m, h in zip(["2026-08", "2026-09", "2026-10", "2026-11"], [4.0, 3.8, 3.5, 3.3]):
        rows += [("gpu_h100_usd_hr", m, h), ("gpu_b200_usd_hr", m, 8.0)]
    rows[3] = ("dram_next_quarter_price_change_low_pct", "2027-02", -3)
    e = wl.evaluate(R(rows), G([]))
    assert status(e, "T3") == "TRIPPED" and status(e, "T4") == "TRIPPED" and status(e, "C1") == "TRIPPED"


def test_backlog_two_declines_and_credit():
    rows = BASE + [("rpo_msft_usd_bn", d, v) for d, v in [("2026-03-31", 690), ("2026-06-30", 684), ("2026-09-30", 683)]]
    rows[0] = ("crwv_cds_5y_bp", "2026-12-01", 1600)
    e = wl.evaluate(R(rows), G([]))
    assert status(e, "T5") == "TRIPPED" and status(e, "T6") == "TRIPPED"


def test_numpy_booleans_still_trip():
    import numpy as np
    rows = BASE + [("crwv_interest_share", "2026-09-30", 0.31)]
    e = wl.evaluate(R(rows), G([]))
    assert status(e, "T9") == "TRIPPED"
    assert isinstance(np.float64(0.31) > 0.30, np.bool_)      # the case that broke "is True"


# ---- v1.1: E1 earnings squeeze
def E(vals):
    """vals: {company: [(quarter, op_income, depreciation), ...]} -> earnings panel."""
    rows = [dict(quarter=pd.Period(q, freq="Q"), company=c, op_income=o, depreciation=d)
            for c, xs in vals.items() for q, o, d in xs]
    return pd.DataFrame(rows)


FIVE = ("msft", "googl", "amzn", "meta", "orcl")


def test_e1a_trips_only_on_combined_fall_with_rising_depreciation():
    base = {c: [("2025Q4", 30, 5), ("2026Q4", 31, 7)] for c in FIVE}
    base["meta"] = [("2025Q4", 25, 5), ("2026Q4", 10, 7)]          # meta squeezed, combined still down
    e = wl.evaluate(R(BASE), G([]), E(base))
    assert status(e, "E1a") == "TRIPPED"                             # 145 -> 134, depreciation 25 -> 35
    assert status(e, "E1b") == "clear"                               # only one company squeezed


def test_e1a_uses_only_quarters_all_five_reported_and_e1b_counts_breadth():
    v = {c: [("2025Q3", 30, 5), ("2026Q3", 33, 7), ("2025Q4", 30, 5)] for c in FIVE}
    v["meta"] += [("2026Q4", 20, 7)]; v["orcl"] += [("2026Q4", 25, 7)]   # only two have reported Q4
    s = wl.earnings_squeeze(E(v))
    assert s["full_quarter"] == "2026Q3" and s["e1a"] is False      # Q4 incomplete: not used for E1a
    assert s["breadth_quarter"] == "2026Q4" and sorted(s["squeezed"]) == ["meta", "orcl"] and s["e1b"]
    assert s["reported"] == 2


def test_e1_waits_without_data():
    e = wl.evaluate(R(BASE), G([]))
    assert status(e, "E1a") == "waiting for data" and status(e, "E1b") == "waiting for data"


# ---- v1.2: E2 return on new capital
def RC(vals):
    """vals: list of (quarter, op_income_4q, capital) -> combined returns frame like returns.combined."""
    c = pd.DataFrame(vals, columns=["quarter", "op_income_4q", "capital"]).set_index("quarter")
    c.index = pd.PeriodIndex(c.index, freq="Q")
    c["incremental_4q"] = c.op_income_4q.diff(4) / c.capital.diff(4)
    return c


def test_e2_trips_below_floor_and_reports_next_bar():
    q = ["2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3"]
    low = RC(list(zip(q, [400, 410, 420, 430, 440], [1000, 1100, 1200, 1300, 1400])))
    m = wl.marginal_return(low)
    assert m["quarter"] == "2026Q3" and abs(m["value"] - 0.10) < 1e-12 and m["tripped"]   # 40/400 = 10%
    # next quarter: capital 1500 (grows 100 again); base 2025Q4 (410, 1100): bar = 410 + 0.12 * 400
    assert abs(m["next_bar"] - (410 + 0.12 * 400)) < 1e-9
    ok = RC(list(zip(q, [400, 410, 420, 430, 460], [1000, 1100, 1200, 1300, 1400])))
    e = wl.evaluate(R(BASE), G([]), None, ok)
    assert status(e, "E2") == "clear"                                                     # 60/400 = 15%


def test_e2_waits_without_data():
    assert status(wl.evaluate(R(BASE), G([])), "E2") == "waiting for data"


# ---- v1.3: seller-side lights (Nvidia)
def SP(inv_days, conv, prov):
    idx = pd.to_datetime(["2026-04-26", "2026-07-26"])
    return pd.DataFrame({"inventory_days": inv_days, "cash_conversion_ex_gains": conv,
                         "provisions_pct_revenue": prov}, index=idx)


def test_seller_lights_trip_and_clear():
    rows = BASE + [("nvda_supply_commitments_usd_bn", "2026-04-26", 279), ("nvda_supply_commitments_usd_bn", "2026-07-26", 250)]
    e = wl.evaluate(R(rows), G([]), seller=SP([115, 160], [0.9, 0.65], [0.01, 0.07]))
    assert all(status(e, c) == "TRIPPED" for c in ("S1", "S2", "S3", "S4"))
    rows[-1] = ("nvda_supply_commitments_usd_bn", "2026-07-26", 300)
    e = wl.evaluate(R(rows), G([]), seller=SP([115, 119], [0.9, 0.80], [0.01, 0.008]))
    assert all(status(e, c) == "clear" for c in ("S1", "S2", "S3", "S4"))


def test_seller_lights_wait_without_data():
    e = wl.evaluate(R(BASE), G([]))
    assert all(status(e, c) == "waiting for data" for c in ("S1", "S2", "S3", "S4"))


# ---- v1.4: market lights
def test_market_lights():
    e = wl.evaluate(R(BASE), G([]), mkt={"ar_shift": 1.3, "ar_date": "2026-12-01", "crwv_dd": 0.9, "crwv_dd_date": "2026-12-01"})
    assert status(e, "M1") == "TRIPPED" and status(e, "M2") == "TRIPPED"
    e = wl.evaluate(R(BASE), G([]), mkt={"ar_shift": 0.2, "ar_date": "2026-12-01", "crwv_dd": 1.1, "crwv_dd_date": "2026-12-01"})
    assert status(e, "M1") == "clear" and status(e, "M2") == "clear"
    e = wl.evaluate(R(BASE), G([]))
    assert status(e, "M1") == "waiting for data" and status(e, "M2") == "waiting for data"


# ---- v1.5: long-history analogues
def test_history_lights():
    idx = pd.date_range("2026-09-30", periods=2, freq="ME")
    H = pd.DataFrame({"orders_core": [0, 1], "credit": [0, 0], "capex_decel": [0, None], "earnings_squeeze": [1, 0]}, index=idx)
    e = wl.evaluate(R(BASE), G([]), hist=H)
    assert status(e, "H1") == "TRIPPED" and status(e, "H2") == "clear"
    assert status(e, "H3") == "clear"             # latest available reading (Sep) is off
    assert status(e, "H4") == "clear"
    e = wl.evaluate(R(BASE), G([]))
    assert all(status(e, c) == "waiting for data" for c in ("H1", "H2", "H3", "H4"))
