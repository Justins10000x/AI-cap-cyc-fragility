import os

import pandas as pd
import pytest

import small_builders as sb


def quarters(**last):
    d = pd.date_range("2025-12-31", periods=4, freq="QE")
    p = pd.DataFrame(dict(ocf=[10.0] * 4, capex=[20.0, 20.0, 20.0, 50.0], fin=0.0, dividends=[1.0] * 4, cash=100.0, restricted=30.0, due=15.0), index=d)
    for k, v in last.items():
        p.loc[p.index[-1], k] = v
    return p


def test_the_central_case_by_hand():
    r = sb.fund(quarters(), **sb.CENTRAL)
    assert r["own_money"] == pytest.approx(40 + 75 + 30 - 15 - 4) and r["spending"] == 200
    assert r["covered"] == pytest.approx(126 / 200) and r["at_risk"] == pytest.approx(74)
    assert sb.fund(quarters(), **sb.CENTRAL, extra=20)["own_money"] == pytest.approx(146)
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
