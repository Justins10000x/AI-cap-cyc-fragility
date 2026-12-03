"""Data-free tests for src/contagion.py."""
import numpy as np
import pandas as pd

import contagion as ct
import market as mk


def test_msft_floor_from_growth_ex_openai():
    # backlog 368 -> 678, grew 25% excluding OpenAI: OpenAI now >= 678 - 1.25 * 368 = 218
    assert np.isclose(ct.msft_openai_backlog_floor(368, 678, 0.25), 218)


def test_anchor_phi_half_funding_for_two_years():
    # plan burns 278 over five years (55.6 a year); raising half leaves 55.6 short over two years;
    # against 110 a year of cloud payments over two years -> 25%
    assert np.isclose(ct.anchor_phi(-278, 110), 0.5 * 55.6 * 2 / 220)


def test_dd_after_loss_matches_merton_at_zero_and_falls_with_loss():
    m = mk.merton(28.5, 1.02, 29.2, 0.0388)
    base = dict(V=m["V"], sigma_V=m["sigma_V"], F=29.2, dd=m["dd"])
    assert np.isclose(ct.dd_after_loss(base, 0.0, 0.0388), m["dd"])
    assert ct.dd_after_loss(base, 5.0, 0.0388) < m["dd"]
    assert ct.dd_after_loss(base, base["V"] + 1, 0.0388) == -np.inf


def test_scenario_profit_hit_built_vs_unbuilt():
    pay = {"A": 50.0}
    d = ct.scenario(phi=0.2, pay=pay, oi4={"A": 20.0}, k_rev=4.0, ft=0.8, unbuilt=0.5)
    lost = 0.2 * 50 * 2
    assert np.isclose(d.loc["A", "lost_op_income_2y"], lost * (0.5 * 0.8 + 0.5 * ct.MARGIN_UNBUILT))
    assert np.isclose(d.loc["A", "capex_cancelled"], 4.0 * 0.5 * 0.2 * 50)
    assert np.isclose(d.attrs["nvda_revenue_lost"], ct.NVDA_RATIO * 4.0 * 0.5 * 0.2 * 50)
