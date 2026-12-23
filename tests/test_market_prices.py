import pytest

import forecasts as fc
import market_prices as mp


def row(q, yes, event="meta-2027-capex-guidance-above", t="2026-12-24T01:00Z"):
    return dict(read_utc=t, event=event, question=q, yes=str(yes), bid="0.1", ask="0.2", volume_usd="100")


def test_a_threshold_between_two_lines_is_read_between_them():
    lines = {190.0: 0.865, 205.0: 0.725, 220.0: 0.525}
    assert mp.between(lines, 205) == 0.725 and 0.725 < mp.between(lines, 200) < 0.865
    assert mp.between(lines, 180) == pytest.approx(0.925, abs=0.005) and mp.between(lines, 230) < 0.525


def test_only_the_days_last_reading_is_used_and_the_right_date_line():
    old = [row("Will Meta guide 2027 capex above $190B?", 0.1, t="2026-12-24T00:00Z"), row("Will Meta guide 2027 capex above $205B?", 0.05, t="2026-12-24T00:00Z")]
    new = [row("Will Meta guide 2027 capex above $190B?", 0.8), row("Will Meta guide 2027 capex above $205B?", 0.7)]
    cw = [row(f"Will CoreWeave announce bankruptcy by December 31, {y}?", p, "coreweave-announces-bankruptcy-by") for y, p in ((2027, .13), (2028, .285))]
    r = {q: p for _, q, p, _ in mp.readings(old + new + cw)}
    assert 0.7 < r["META-Q4-CAPEX27-GE200"] < 0.8 and r["CRWV-BANKRUPT-2027"] == 0.13 and "AMZN-Q4-CAPEX27-GE300" not in r


def test_each_forecast_meets_the_price_of_its_own_day():
    vals = {"Q": dict(market_implied=0.5, market_series=[("2026-12-23T09:00Z", 0.1), ("2027-01-10T09:00Z", 0.3)]), "R": dict(market_implied=0.5)}
    at = lambda q, t: fc.baseline_for(vals, dict(qid=q, stated_at_utc=t), "market_implied")
    assert at("Q", "2026-12-23T08:00Z") == 0.1               # stated before any price: the first
    assert at("Q", "2027-01-09T00:00Z") == 0.1 and at("Q", "2027-01-20T00:00Z") == 0.3
    assert at("R", "2027-01-20T00:00Z") == 0.5 and at("none", "2027-01-20T00:00Z") is None
