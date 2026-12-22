import pandas as pd
import pytest

import landlord_yields as ly


def test_yield_at_par_is_the_coupon_and_a_discount_adds_to_it():
    assert ly.ytm(100, 9.0, 5) == pytest.approx(9.0, abs=1e-6)
    assert ly.ytm(97.5, 10.25, 5) == pytest.approx(10.91, abs=0.01)      # Raylan, December 2026
    n, y = 10, ly.ytm(95.607, 8.5, 5) / 200
    assert sum(4.25 / (1 + y) ** k for k in range(1, n + 1)) + 100 / (1 + y) ** n == pytest.approx(95.607, abs=1e-6)


def test_only_junk_campus_notes_of_size_and_tenor_count():
    row = dict(campus_note="yes", investment_grade="no", size_usd_bn=0.5, years=5)
    t = pd.DataFrame([row, {**row, "campus_note": "no"}, {**row, "investment_grade": "yes"}, {**row, "size_usd_bn": 0.49}, {**row, "years": 19}])
    assert list(ly.qualifying(t).index) == [0]


def test_the_baseline_counts_unfinished_windows_only_when_hit():
    q = pd.DataFrame(dict(date=pd.to_datetime(["2026-01-01", "2026-03-01", "2026-11-01"]), yield_pct=[7.0, 9.5, 6.0]))
    b = ly.baseline(q, 2.0, 3.0, pd.Timestamp("2026-12-23"))
    assert b == {"stress": (1, 2), "easing": (0, 2)}
