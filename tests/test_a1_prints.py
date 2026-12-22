"""src/a1_prints.py: A1's frozen first values, on synthetic inputs in temporary folders."""
import os

import numpy as np
import pandas as pd
import pytest

import a1_prints as ap
import revenue_adequacy as ra
import stamp

Q = [pd.Period(f"2026Q{i}", "Q") for i in (3, 4)] + [pd.Period(f"2027Q{i}", "Q") for i in (1, 2, 3)]


def _rec(q, median):
    return dict(quarter=str(q), headline=dict(median=median, low=median, high=median), variants=[{}] * 32, rental_d=dict(median=0.1))


def test_a_first_value_is_written_once_and_a_later_rent_reading_cannot_change_it(tmp_path):
    """Astra's AS001 counterexample: rent halving in July 2027 erases two rises from the recomputed history."""
    hist = pd.DataFrame([("demo", "2024-07", 4.0), ("demo", "2026-09", 4.0), ("demo", "2027-07", 2.0)], columns=["series", "date", "usd_per_gpu_hr"])
    stock = pd.DataFrame({"dK": 100e9, "cip": 0.0, "serv_share": [0.1, 0.5, 0.9]}, index=pd.PeriodIndex(Q[:3]))
    lagged = stock.set_axis(stock.index - 4)
    caps, sales = {"msft": pd.concat([lagged, stock])}, pd.Series([5.0, 6.0, 7.2], index=pd.PeriodIndex(Q[:3]))
    med = lambda h: ra.headline(ra.compute(caps, sales, ra.rental_d(h)[0], {"msft": 5.0}, allow=True))["median"]
    first, revised = med(hist.iloc[:2]), med(hist)
    for q in Q[:3]:
        ap.freeze(q, _rec(q, float(first[str(q)])), str(tmp_path))
        with pytest.raises(FileExistsError):
            ap.freeze(q, _rec(q, float(revised[str(q)])), str(tmp_path))
    assert ap.state(ap.prints(str(tmp_path)))["easing"] == ["2027Q1"]
    assert ap.state(revised.set_axis(pd.PeriodIndex(revised.index, freq="Q")))["easing"] == []


def test_freeze_refuses_incomplete_values_a_missing_baseline_and_other_quarters(tmp_path):
    root = str(tmp_path)
    with pytest.raises(ValueError, match="baseline"):
        ap.freeze(Q[1], _rec(Q[1], 1.0), root)
    with pytest.raises(ValueError, match="incomplete"):
        ap.freeze(Q[0], _rec(Q[0], float("nan")), root)
    with pytest.raises(ValueError, match="incomplete"):
        ap.freeze(Q[0], {**_rec(Q[0], 1.0), "variants": [{}] * 31}, root)
    with pytest.raises(ValueError, match="window"):
        ap.freeze(Q[0] - 1, _rec(Q[0] - 1, 1.0), root)
    assert ap.prints(root).empty


def test_runs_break_on_gaps_and_ties():
    st = lambda v: ap.state(pd.Series(v, index=pd.PeriodIndex(Q[:len(v)])).dropna())
    assert st([1, 2, None, 3, 4]) == dict(counted_changes=2, easing=[], stress=[])
    assert st([4, 3, 2, 1, 1])["stress"] == ["2027Q2"] and st([1, 2, 2, 3, 4])["easing"] == ["2027Q3"]


def test_readiness_names_what_is_missing():
    idx = pd.period_range("2025Q3", "2026Q3", freq="Q")
    c = pd.DataFrame({"cip_basis": "filed"}, index=idx)
    caps = {co: c.copy() for co in ra.NODES}
    rev = pd.Series({Q[0]: 1.0})
    assert ap.not_ready(Q[0], caps, rev) == []
    caps["googl"].loc[Q[0], "cip_basis"] = "last filed share of net PP&E"
    caps["orcl"].loc[Q[0] - 4, "cip_basis"] = "last filed share of net PP&E"       # Oracle filed none then: allowed
    why = ap.not_ready(Q[0], caps, rev)
    assert len(why) == 1 and "Alphabet" in why[0]
    assert any("revenue" in w for w in ap.not_ready(Q[1], caps, rev))


def test_nothing_is_frozen_while_the_lock_is_shut(monkeypatch, tmp_path):
    monkeypatch.setattr(ra, "registered", lambda root=None: False)
    monkeypatch.setattr("snapshot.current", lambda: "demo")
    with pytest.raises(RuntimeError, match="item 5"):
        ap.freeze_ready(str(tmp_path))
    assert ap.prints(str(tmp_path)).empty


def test_a_frozen_value_is_stamped_and_an_edit_is_caught(tmp_path):
    root = str(tmp_path)
    for reg in ("forecasts", "audit"):
        os.makedirs(tmp_path / reg, exist_ok=True)
        (tmp_path / reg / "register.csv").write_text("qid,author\n")
    p = ap.freeze(Q[0], _rec(Q[0], 0.5), root)
    stamp.make(root)
    assert stamp.verify(root)[0] == []
    s = open(p).read()
    open(p, "w").write(s.replace('"median": 0.5', '"median": 0.6'))
    assert stamp.verify(root)[0]
    os.remove(p)
    assert stamp.verify(root)[0]


def test_a_change_of_opposite_sign_on_the_side_reading_is_flagged():
    a = pd.Series([1.0, 1.1, 1.2], index=pd.PeriodIndex(Q[:3]))
    b = pd.Series([1.0, 1.1, 1.05], index=pd.PeriodIndex(Q[:3]))
    assert ap.flips(a, b) == [Q[2]] and ap.flips(a, a) == []
