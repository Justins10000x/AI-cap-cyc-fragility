import pandas as pd
import pytest

import tsmc_january as tj

G = pd.read_csv("reported/tsmc_january_guides.csv")


def test_rates_on_a_small_table():
    g = pd.DataFrame(dict(year=[2021, 2022], capex_low=[10, 20], capex_high=[12, 24], prior_capex=[10, 9.0], q1_low=[9, 11], q1_high=[11, 11],
                          q4_actual=[10, 10], growth_guide=[8, 5], prior_growth=[10, -5]))
    r = tj.rates(g).set_index("qid")
    assert tuple(r.loc["TSMC-Q4-Q1GUIDE-UP", ["k", "n"]]) == (2, 2) and tuple(r.loc["TSMC-Q4-Q1GUIDE-GE5", ["k", "n"]]) == (1, 2)
    assert tuple(r.loc["TSMC-Q4-GROWTH27-GE35", ["k", "n"]]) == (1, 1)          # a year after a fall is left out
    assert tuple(r.loc["TSMC-Q4-CAPEX26-LT60", ["k", "n"]]) == (1, 1)           # 9 spent against a plan from 10
    assert r.loc["TSMC-Q4-CAPEX27-GE80", "k"] == 1


def test_guides_agree_with_the_quarterly_file():
    q = pd.read_csv("reported/tsmc_guidance.csv").set_index("quarter")
    for r in G[G.year >= 2024].itertuples():
        assert (r.q1_low, r.q1_high) == tuple(q.loc[f"{r.year}Q1", ["guide_low_usd_bn", "guide_high_usd_bn"]])
        if f"{r.year - 1}Q4" in q.index:
            assert r.q4_actual == pytest.approx(q.actual_usd_bn[f"{r.year - 1}Q4"], abs=0.01)


def test_registered_baselines_are_the_computed_ones():
    reg = pd.read_csv("forecasts/register.csv").set_index("qid").baseline_probability
    for r in tj.rates(G).itertuples():
        assert float(reg[r.qid]) == pytest.approx(r.base_rate, abs=5e-4)
