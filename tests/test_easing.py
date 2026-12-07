"""v1.6 easing lights in src/watchlist.py, on synthetic readings."""
import pandas as pd

import watchlist as w


def _r(rows):
    return pd.DataFrame([dict(indicator=i, date=d, value=str(v), unit="", source="test", grade="test")
                         for i, d, v in rows])


def _status(x, code):
    return x.set_index("code").status[code]


def test_easing_and_stress_sides():
    r = _r([("cbre_vacancy_pct", "2026-06-30", 1.4), ("cbre_preleased_pct", "2026-06-30", 80.4),
            ("cloud_azure_rev_usd_bn", "2026-09-30", 33.2), ("cloud_azure_yoy_pct", "2026-09-30", 48),
            ("cloud_gcloud_rev_usd_bn", "2026-09-30", 30.7), ("cloud_gcloud_yoy_pct", "2026-09-30", 103),
            ("cloud_aws_rev_usd_bn", "2026-09-30", 46.0), ("cloud_aws_yoy_pct", "2026-09-30", 39.3),
            ("msft_rpo_ex_openai_yoy_pct", "2026-06-30", 8),
            ("gpu_h100_usd_hr", "2026-08", 4.2), ("gpu_h100_usd_hr", "2026-09", 3.9),
            ("gpu_h100_usd_hr", "2026-10", 3.6), ("gpu_h100_usd_hr", "2026-11", 3.5),   # -16.7% in 3 months
            ("btos_ai_use_pct", "2025-11-30", 17.0), ("btos_ai_use_pct", "2026-12-01", 21.5)])
    ret = pd.DataFrame({"incremental_8q_lag4": [0.40, 0.25]}, index=pd.PeriodIndex(["2026Q2", "2026Q3"], freq="Q"))
    oa = pd.DataFrame([dict(item="revenue", period="2026Q4", value_usd_bn="11.0", kind="actual")])
    x = w.easing(r, ret, oa)
    assert _status(x, "X1") == "easing"
    combined = x.set_index("code").latest["X3"]
    assert combined.startswith("+55.7%")                    # 109.9 / 70.6 - 1
    assert _status(x, "X3") == "easing"
    assert _status(x, "X4") == "STRESS"                      # 8% < 10%
    assert _status(x, "X2") == "STRESS"                      # a T3 trip is X2's stress side
    assert _status(x, "X5") == "waiting for data"
    assert _status(x, "X6") == "STRESS"                      # $11.0B < $12B
    assert _status(x, "X7") == "easing"                      # +4.5 points in a year
    assert _status(x, "X8") == "easing"                      # 25% >= 20%


def test_in_between_readings_are_neither():
    r = _r([("cbre_vacancy_pct", "2027-06-30", 4.0), ("cbre_preleased_pct", "2027-06-30", 65.0),
            ("btos_ai_use_pct", "2026-12-01", 21.5), ("btos_ai_use_pct", "2027-12-01", 23.5)])
    ret = pd.DataFrame({"incremental_8q_lag4": [0.15]}, index=pd.PeriodIndex(["2027Q2"], freq="Q"))
    x = w.easing(r, ret, None)
    assert _status(x, "X1") == "neither" and _status(x, "X7") == "neither" and _status(x, "X8") == "neither"
    assert _status(x, "X3") == "waiting for data" and _status(x, "X6") == "waiting for data"
