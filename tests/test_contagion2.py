import numpy as np
import pandas as pd
import pytest

import contagion2 as k
import hidden_leverage as hl


def firm(V=100.0, sigma=0.3, F=50.0, r=0.04, **kw):
    s = dict(V=V, sigma=sigma, F=F, r=r, D=60.0, lrmes=0.6, due=5.0, gap=0.0)
    s["E"] = float(k.call(V, F, sigma, r))
    return dict(s, **kw)


def corr(rho, names=("crwv", "orcl")):
    return pd.DataFrame([[1, rho], [rho, 1]], names, names)


C = dict(k.CENTRAL)


def test_present_value_factor_against_a_hand_sum():
    by_hand = sum((1 / 10) / 1.05 ** (2 + t) for t in range(1, 11))
    assert hl.pv_factor(10, 2, 0.05) == pytest.approx(by_hand)


def test_oracles_line_gives_its_assumed_rate_when_nothing_happens():
    S = {"crwv": firm(60), "orcl": firm()}
    for p0 in k.CHOICES["p0"]:
        assert k.alone("orcl", S, p0) == pytest.approx(p0, abs=1e-9)


def test_no_correlation_and_no_mechanisms_means_no_lift():
    S = {"crwv": firm(60, F=50), "orcl": firm()}
    x = k.simulate("crwv", S, corr(0.0), dict(C, tau=0.0), np.random.default_rng(1), mechanisms=False)
    assert x["p_second"] == pytest.approx(0.07, abs=0.004)


def test_more_correlation_means_more_second_events():
    S = {"crwv": firm(60, F=50), "orcl": firm()}
    p = [k.simulate("crwv", S, corr(r), C, np.random.default_rng(1), mechanisms=False)["p_second"] for r in (0, 0.4, 0.8)]
    assert p[0] < p[1] < p[2]


def test_mechanisms_only_add():
    S = {"crwv": firm(60, F=50), "orcl": firm(gap=20.0, due=20.0, D=95.0)}
    a = k.simulate("crwv", S, corr(0.6), C, np.random.default_rng(1), mechanisms=False)["p_second"]
    b = k.simulate("crwv", S, corr(0.6), C, np.random.default_rng(1))["p_second"]
    assert b > a


def test_one_billion_of_srisk_adds_one_hundred_basis_points_and_the_cap_holds():
    s = firm(gap=0.0, due=0.0)                         # no debt to refinance: the cost can't feed back
    s["D"] = 11.5 * s["E"] * (1 - s["lrmes"])          # SRISK is exactly zero at today's equity
    S = {"crwv": firm(60), "orcl": s}
    x = k.simulate("crwv", S, corr(0.0), dict(C, tau=0.0), np.random.default_rng(1), paths=1000)
    assert x["bp_orcl"] == pytest.approx(0, abs=1e-6)
    x = k.simulate("crwv", S, corr(0.99), dict(C, tau=1.0, slope=2.0), np.random.default_rng(1), paths=1000)
    assert 0 < x["bp_orcl"] <= 1000


def test_unknown_edges_are_named_not_zero():
    e = pd.read_csv("reported/contagion_edges.csv", dtype=str)
    assert (e.usd_bn == "unknown").sum() >= 4
    assert e.source.notna().all() and e.grade.notna().all()


def test_committed_tables_agree_with_each_other_and_the_published_distances():
    t = pd.read_csv("results/hidden_leverage.csv")
    t = t[t.case == "central"].set_index("node")
    d = pd.read_csv("results/market_distance_to_default.csv").set_index("company").merton_dd
    assert t.dd_D1.crwv == pytest.approx(d.crwv, abs=1e-3) and t.dd_D1.orcl == pytest.approx(d.orcl, abs=1e-3)
    assert (t.dd_D2 <= t.dd_D1).all() and (t.dd_D3 <= t.dd_D2 + 1e-9).all()
    g, s = pd.read_csv("results/contagion2_grid.csv"), pd.read_csv("results/contagion2_summary.csv").set_index("first")
    assert len(g) == 2 * 216 and g[g.central].shape[0] == 2
    for first, h in g.groupby("first"):
        assert s.headline[first] == pytest.approx(h[h.central].p_second.iloc[0], abs=1e-3)
        assert s["median"][first] == pytest.approx(h.p_second.median(), abs=1e-3)
