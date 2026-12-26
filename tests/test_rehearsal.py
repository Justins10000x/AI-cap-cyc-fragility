import numpy as np
import pandas as pd
import pytest

import lr_update as lu
import rehearsal as r


def table():
    one = {"stress": (0.2, 0.4, 0.6), "neither": (0.8, 0.6, 0.4)}
    return {(b, "central"): one for b in ("B1", "B2", "B10", "B11", "B12", "B8")}


def test_worlds_keep_each_blocks_own_chances_and_leave_b8_out():
    F, L = r.worlds(table(), (0.5, 0.25, 0.25), 0.2, 0.5, 40_000, np.random.default_rng(1))
    assert "B8" not in L
    stress = np.log(np.array(lu.capped((0.2, 0.4, 0.6))))
    for i, want in enumerate((0.2, 0.4, 0.6)):
        assert np.isclose(L["B10"][F == i], stress).all(axis=1).mean() == pytest.approx(want, abs=0.015)


def test_linked_blocks_make_the_full_weight_too_sure():
    prior = (0.4, 0.3, 0.3); full = {}
    for credit in (0.0, 0.8):
        F, L = r.worlds(table(), prior, 0.0, credit, 40_000, np.random.default_rng(2))
        full[credit] = {w: r.score(F, w * sum(L.values()), prior)["penalty"] for w in (1.0, 0.5)}
    assert full[0.0][1.0] < full[0.0][0.5] and full[0.8][1.0] > full[0.0][1.0]


def test_the_link_is_an_average_over_pairs_in_normal_scores():
    x = np.arange(200.0)
    assert r.measured_link(pd.DataFrame({"a": x, "b": x ** 3, "c": -x})) == pytest.approx((1 - 1 - 1) / 3, abs=1e-6)


def test_the_range_on_the_link_holds_the_link_and_is_wide_when_there_are_few_periods():
    g = np.random.default_rng(3); common = np.repeat(g.standard_normal(10), 40)
    x = pd.DataFrame({k: common + np.repeat(g.standard_normal(10), 40) + 0.01 * g.standard_normal(400) for k in "abc"})
    low, high = r.link_range(x, draws=300)
    assert low < r.measured_link(x) < high and high - low > 0.2
