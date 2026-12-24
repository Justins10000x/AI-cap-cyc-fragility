import os

import pandas as pd
import pytest

import small_builders as sb


def quarters(**last):
    d = pd.date_range("2025-12-31", periods=4, freq="QE")
    p = pd.DataFrame(dict(ocf=[10.0] * 4, capex=[20.0, 20.0, 20.0, 50.0], fin=0.0, dividends=[1.0] * 4, cash=100.0, restricted=30.0, for_building=20.0, due=15.0), index=d)
    for k, v in last.items():
        p.loc[p.index[-1], k] = v
    return p


def test_the_central_case_by_hand():
    r = sb.fund(quarters(), **sb.CENTRAL)
    assert r["own_money"] == pytest.approx(40 + 75 + 20 - 15 - 4) and r["spending"] == 200           # only the cash meant for building
    assert r["covered"] == pytest.approx(116 / 200) and r["at_risk"] == pytest.approx(84)
    assert sb.fund(quarters(), **sb.CENTRAL, extra=20)["own_money"] == pytest.approx(136)
    assert sb.fund(quarters(), **{**sb.CENTRAL, "restricted": "all"})["own_money"] == pytest.approx(126)
    assert sb.fund(quarters(due=1000.0), **sb.CENTRAL)["covered"] == 0        # never below nothing


def test_a_missing_quarter_or_balance_stops_the_run():
    with pytest.raises(ValueError):
        sb.fund(quarters(due=float("nan")), **sb.CENTRAL)
    with pytest.raises(ValueError):
        sb.fund(quarters().iloc[1:], **sb.CENTRAL)


@pytest.mark.skipif(not os.path.exists(os.path.join(sb.DATA, "census_iren_companyfacts.json")), reason="needs data/ (fetch_data.py)")
def test_irens_chips_count_as_spending():
    p = sb.panel("iren", sb.read_by_hand())
    assert p.capex.loc["2026-09-30"] == pytest.approx(2131 + 2693, abs=1)     # two lines of its cash-flow statement
    assert p.restricted.loc["2026-09-30"] == pytest.approx(2256, abs=1)       # as its filing says


def test_nebius_is_read_by_hand_and_adds_up():
    p = sb.panel("nbis", sb.read_by_hand())
    assert p.ocf.sum() == pytest.approx(401.9 + 432.4 + 4231.1, abs=0.1) and p.capex.iloc[1:].sum() == pytest.approx(15430.7, abs=0.1)
    assert sb.fund(p, **sb.CENTRAL)["covered"] == pytest.approx(0.387, abs=0.001)


def test_a_deal_not_yet_closed_is_not_counted_as_raised():
    h = sb.read_by_hand()
    assert set(h[(h.company == "wulf") & h.item.str.startswith(("raised", "priced"))].item) == {"priced_not_closed"}
