"""src/revenue_adequacy.py (R006) on synthetic inputs. The ratio on real data stays locked until item 5."""
import math

import numpy as np
import pandas as pd
import pytest

import revenue_adequacy as ra


def _caps():
    q = pd.period_range("2022Q4", "2026Q3", freq="Q")
    a = pd.DataFrame({"K": 100e9, "dK": np.linspace(0, 60e9, len(q)), "cip": 0.0, "serv_share": 0.5}, index=q)
    b = pd.DataFrame({"K": 50e9, "dK": np.linspace(0, 30e9, len(q)), "cip": 5e9, "serv_share": 1.0}, index=q)
    return {"msft": a, "orcl": b}


def test_charge_by_class_and_node_rate():
    caps, q = _caps(), pd.Period("2026Q3", "Q")
    d = {"msft": 0.2, "orcl": 0.2}
    # msft: 60 in service, half servers at r + 0.2, half buildings at r + 0.05; orcl: 25 servers + 5 CIP at r only
    expect_a10 = 30 * 0.30 + 30 * 0.15 + 25 * 0.30 + 5 * 0.10
    assert ra.charge(caps, q, "a10", d, 0) == pytest.approx(expect_a10)
    expect_blow = 30 * 0.30 + 30 * 0.15 + 25 * (0.07 + 0.2) + 5 * 0.07          # Oracle's own funding cost
    assert ra.charge(caps, q, "b_low", d, 0) == pytest.approx(expect_blow)
    assert math.isnan(ra.charge(caps, pd.Period("2023Q2", "Q"), "a10", d, 4))   # no capital four quarters before


def test_ratio_grid_and_headline():
    caps = _caps()
    rev = pd.Series({pd.Period("2026Q3", "Q"): 10.0})
    g = ra.compute(caps, rev, 0.2, {"msft": 5.0, "orcl": 5.0}, allow=True)
    assert len(g) == 4 * 2 * 2 * 2
    row = g[(g.r == "a10") & (g.margin == 0.5) & (g.d == "rental") & (g.lag == 0)].iloc[0]
    assert row.A == pytest.approx(40 * 0.5 / (30 * 0.30 + 30 * 0.15 + 25 * 0.30 + 5 * 0.10))
    h = ra.headline(g)
    assert h.loc["2026Q3", "n_variants"] == 32 and h.loc["2026Q3", "low"] <= h.loc["2026Q3", "median"] <= h.loc["2026Q3", "high"]


def test_real_ratio_is_locked_until_both_chats_rows_have_a_proof(monkeypatch, tmp_path):
    assert ra.REGISTERED is None
    d = tmp_path / "forecasts" / "stamps"
    d.mkdir(parents=True)
    row = lambda a: "".join(f"row {'0' * 64} {a}/register.csv {q} {a}\n" for q in ra.A1_QIDS)
    (d / "1.txt").write_text(row("research"))
    (d / "1.txt.ots").write_text("proof")
    assert not ra.registered(str(tmp_path))
    (d / "2.txt").write_text(row("research") + row("audit"))
    assert not ra.registered(str(tmp_path))                    # a digest without its proof opens nothing
    monkeypatch.setattr(ra, "registered", lambda root=None: False)
    with pytest.raises(RuntimeError, match="item 5"):
        ra.compute(_caps(), pd.Series({pd.Period("2026Q3", "Q"): 1.0}), 0.1, {"msft": 6.0, "orcl": 6.0})
    monkeypatch.undo()
    (d / "2.txt.ots").write_text("proof")
    assert ra.registered(str(tmp_path))


def test_the_information_line_scales_only_the_accounting_half():
    caps, rev, life = _caps(), pd.Series({pd.Period("2026Q3", "Q"): 10.0}), {"msft": 5.0, "orcl": 5.0}
    k = {co: pd.Series(1.5, index=c.index) for co, c in caps.items()}
    a, b = (ra.compute(caps, rev, 0.2, life, allow=True, accounting_scale=s) for s in (None, k))
    rental = a.d == "rental"
    assert (a.A[rental] == b.A[rental]).all() and (b.A[~rental] < a.A[~rental]).all()
    x = b[(b.r == "a10") & (b.margin == 0.5) & (b.d == "accounting") & (b.lag == 0)].iloc[0]
    assert x.charge_bn == pytest.approx(30 * (0.10 + 1.5 * 0.2) + 30 * (0.10 + 1.5 * 0.05) + 25 * (0.10 + 1.5 * 0.2) + 5 * 0.10)


def test_gross_over_net_matches_the_filed_notes():
    facts, _, _, ppe, caps = ra.load_all()
    q = pd.PeriodIndex(["2025Q3", "2026Q3"], freq="Q")
    g = {co: ra.gross_over_net(co, facts[co], ppe, q) for co in ra.NODES}
    assert g["googl"].tolist() == pytest.approx([247881 / (223787 - 69856), 341100 / (372827 - 145270)], rel=1e-6)
    assert g["orcl"].iloc[1] == pytest.approx(1 / 0.774, rel=0.2) and all((s > 1).all() for s in g.values())


def test_rental_d_is_the_median_across_qualifying_series():
    h = pd.DataFrame([("a", "2024-01", 4.0), ("a", "2024-12", 4.0), ("a", "2026-07", 2.0),
                      ("b", "2024-06", 2.0), ("b", "2026-07", 2.0),
                      ("c", "2024-06", 1.0), ("c", "2026-07", 4.0),
                      ("short", "2026-07", 3.0), ("stale", "2024-05", 3.0), ("stale", "2025-01", 1.0)],
                     columns=["series", "date", "usd_per_gpu_hr"])
    d, per = ra.rental_d(h)
    yrs = (pd.Timestamp("2026-07-01") - pd.Timestamp("2024-07-01")).days / 365.25
    assert set(per) == {"a", "b", "c"}                      # no 2024 reading, or nothing recent: left out
    assert per["a"] == pytest.approx(math.log(2) / yrs) and per["b"] == pytest.approx(0.0)
    assert d == pytest.approx(0.0)                          # the median, not the mean


def _map_and_rows():
    m = pd.DataFrame([("a", "yes", "yes", "filed_demo"), ("b", "yes", "yes", "reported")],
                     columns=["item", "counts", "series_in_ai_revenue_csv", "grade"])
    r = pd.DataFrame([("a", "2026Q3", 2.0, "actual"), ("b", "2026Q3", 3.0, "actual")], columns=["item", "period", "value_usd_bn", "kind"])
    return m, r


def test_revenue_fails_closed_as001():
    m, r = _map_and_rows()
    assert ra.revenue(r, m).tolist() == [5.0]
    assert ra.revenue(r.iloc[:1], m).empty                               # b has no rows anywhere: no total of 2
    with pytest.raises(ValueError, match="two values"):
        ra.revenue(pd.concat([r, r.iloc[:1].assign(value_usd_bn=9.0)]), m)
    with pytest.raises(ValueError):
        ra.revenue(r, m.assign(counts="no"))


def test_headline_needs_all_32_variants_as001():
    g = ra.compute(_caps(), pd.Series({pd.Period("2026Q3", "Q"): 10.0}), 0.2, {"msft": 5.0, "orcl": 5.0}, allow=True)
    assert ra.headline(g).complete.all()
    for bad in (g.iloc[1:], pd.concat([g.iloc[1:], g.iloc[1:2]]), g.assign(A=g.A.where(g.lag == 0)), g.assign(A=np.inf)):
        h = ra.headline(bad)
        assert not h.complete.any() and h["median"].isna().all()


def test_classes_use_filed_figures_and_carry_the_share_between_filings(monkeypatch):
    k = pd.Series({pd.Timestamp("2022-12-31"): 100e9, pd.Timestamp("2025-12-31"): 200e9, pd.Timestamp("2026-09-30"): 300e9})
    monkeypatch.setattr(ra.returns, "capital", lambda f, co: k)
    ppe = pd.DataFrame([("Amazon", "2022-12-31", "construction_in_progress", 10e3), ("Amazon", "2022-12-31", "ppe_gross_total", 150e3),
                        ("Amazon", "2025-12-31", "construction_in_progress", 40e3), ("Amazon", "2025-12-31", "servers_network_gross", 90e3),
                        ("Amazon", "2025-12-31", "ppe_gross_total", 340e3)], columns=["company", "date", "item", "value"])
    c = ra.node_capital("amzn", {}, 0.9, ppe).loc[pd.Period("2026Q3", "Q")]
    assert c.dK == pytest.approx(200e9) and c.serv_share == pytest.approx(0.3) and c.share_basis == "filed"
    assert c.cip == pytest.approx(300e9 * 0.2 - 10e9) and c.cip_basis == "last filed share of net PP&E"
    m = ra.node_capital("msft", {}, 0.9, ppe).loc[pd.Period("2026Q3", "Q")]
    assert m.cip == 0 and m.cip_basis == "not filed: in service" and m.serv_share == 0.9 and m.share_basis == "fitted"


def test_a_tag_that_contradicts_the_note_raises():
    facts = {"ConstructionInProgressGross": {"units": {"USD": [dict(end="2025-12-31", val=50e9, filed="2026-02-01", form="10-K")]}}}
    ppe = pd.DataFrame([("Amazon", "2025-12-31", "construction_in_progress", 40e3)], columns=["company", "date", "item", "value"])
    with pytest.raises(ValueError, match="tagged"):
        ra.filed_cip(facts, ppe, "amzn")


def test_filed_property_notes_tie_to_net_ppe():
    """Alphabet's September 2026 construction in progress is the filed $145.3B, not March 2025's $55.6B (AS003)."""
    _, _, _, ppe, caps = ra.load_all()
    row = caps["googl"].loc[pd.Period("2026Q3", "Q")]
    assert row.cip == pytest.approx((145_270 - 27_657) * 1e6) and row.cip_basis == "filed"
    assert all((c.share_basis == "filed").all() for c in caps.values())
    assert caps["msft"].cip_basis.iloc[-1] == "not filed: in service"


def test_revenue_counts_only_mapped_items_and_complete_quarters():
    rmap = pd.DataFrame([("lab1", "yes", "yes", "filed_prospectus"), ("lab2", "yes", "yes", "reported_secondary"),
                         ("cloud", "no", "no", "filed_10q")], columns=["item", "counts", "series_in_ai_revenue_csv", "grade"])
    rev = pd.DataFrame([("lab1", "2026Q1", 1.0, "actual"), ("lab1", "2026Q2", 2.0, "actual"), ("lab2", "2026Q2", 3.0, "actual"),
                        ("cloud", "2026Q2", 100.0, "actual")], columns=["item", "period", "value_usd_bn", "kind"])
    all_ = ra.revenue(rev, rmap, "all")
    assert list(all_.index.astype(str)) == ["2026Q2"] and all_.iloc[0] == 5.0      # 2026Q1 lacks lab2
    filed = ra.revenue(rev, rmap, "filed")
    assert list(filed.values) == [1.0, 2.0]


def test_bain_steady_state_arithmetic():
    b = ra.bain_check(0.6, life=6.0, rs=(0.10,), margins=(0.5,))
    d = 0.6 / 6 + 0.4 / 20
    assert b["implied_capex_to_revenue"] == pytest.approx(0.25)
    assert b["required_low_bn"] == pytest.approx(500 / d * (0.10 + d) / 0.5)


def test_the_real_inputs_are_complete():
    rmap, rev = ra.read("ai_revenue_map.csv"), ra.read("ai_revenue.csv")
    assert set(rev.item) <= set(rmap.item)                  # every value is mapped
    counted = rmap[(rmap.counts == "yes") & (rmap.series_in_ai_revenue_csv == "yes")]
    assert len(counted) >= 2 and (counted.grade.astype(str) != "").all()     # every counted series is graded
    assert (rev.grade.astype(str) != "").all() and (rev.source.astype(str) != "").all()
    hist = ra.read("gpu_rent_history.csv")
    assert {"virtualized", "coloprice", "lambda_list", "gpurentalprices"} <= set(hist.series)
