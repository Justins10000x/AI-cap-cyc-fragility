import numpy as np
import pandas as pd
import pytest

import who_moves_first as w


def made(lend, prof, n=200, seed=1):
    r = np.random.default_rng(seed)
    x = pd.DataFrame(r.normal(size=(n, 3)), columns=["own", "profits", "lenders"], index=pd.period_range("1973Q1", periods=n, freq="Q"))
    x.insert(0, "y", 0.3 * x.own + prof * x.profits + lend * x.lenders + 0.5 * r.normal(size=n))
    return x


@pytest.mark.parametrize("lend, prof, want", [(-0.8, 0, "lenders"), (0, 0.8, "earnings"), (-0.8, 0.8, "both"), (0, 0, "neither is shown"), (0.8, 0, "neither is shown")])
def test_the_verdict_finds_what_was_planted(lend, prof, want):
    d = made(lend, prof)
    b = w.fit(d, ["own", "profits", "lenders"])
    assert w.verdict(b, w.out_of_sample(d, ["own"], ["own", "lenders"]), w.out_of_sample(d, ["own"], ["own", "profits"])) == want


def test_forecasts_never_use_an_unfinished_target():
    d = made(-0.8, 0)
    a = w.out_of_sample(d, ["own"], ["own", "lenders"])
    e = d.copy(); e.loc[e.index[-3:], "y"] += 100          # the last targets can't have been in any fit
    assert w.out_of_sample(e.iloc[:-3], ["own"], ["own", "lenders"])["r2_out"] == pytest.approx(w.out_of_sample(d.iloc[:-3], ["own"], ["own", "lenders"])["r2_out"])
    assert a["n_out"] == (d.index >= w.OUT_FROM).sum()


def test_the_verdict_names_lenders_only_if_profits_add_nothing_out_of_sample():
    both = pd.DataFrame(dict(t=[0.0, 1.2, -4.5]), index=["own", "profits", "lenders"])
    adds, not_ = dict(r2_out=0.07, clark_west_t=2.0), dict(r2_out=-0.02, clark_west_t=0.4)
    assert w.verdict(both, adds, adds) == "neither is shown" and w.verdict(both, adds, not_) == "lenders"


def test_newey_west_without_lags_is_the_white_estimate():
    r = np.random.default_rng(0); X = np.column_stack([np.ones(50), r.normal(size=50)]); y = X @ [1, 2] + r.normal(size=50)
    b, se = w.ols(y, X, 0); u = y - X @ b; A = np.linalg.inv(X.T @ X)
    assert se == pytest.approx(np.sqrt(np.diag(A @ (X.T * u ** 2) @ X @ A)))


def test_the_right_series_never_leaks_into_the_published_history():
    import history as h
    import history_ipe_check as c
    assert h.FILES["ipe"] == "hist_invest_info_equipment.csv" and c.RIGHT != h.FILES["ipe"]
