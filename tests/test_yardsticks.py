import pandas as pd
import pytest

import yardsticks as y


def test_what_a_plan_leaves_for_the_next_quarter():
    p = pd.DataFrame([dict(company="A", plan=92.5, spent_so_far=59.3, quarters_left=2, cash_share=1, year_ahead=90), dict(company="B", plan=50, spent_so_far=0, quarters_left=1, cash_share=.8, year_ahead=100)])
    t = y.table({"A": 60, "B": 200}, {"A": 30, "B": 40}, p).set_index("company")
    assert t.next_quarter.A == pytest.approx(16.6) and t.next_quarter.B == pytest.approx(40)
    assert t.short_latest.A == 60 and t.short_next.A == pytest.approx(6.4) and t.short_year_ahead.B == 0


def test_spent_so_far_is_what_the_filings_say():
    import closed_window as cw
    p = pd.read_csv(y.PLANS).set_index("company")
    assert p.spent_so_far.Oracle == pytest.approx(cw.panel("orcl").capex.tail(2).sum(), abs=.01)
    for c, n, extra in (("amzn", "Amazon", 0), ("googl", "Alphabet", 0), ("meta", "Meta", 2.77)):
        assert p.spent_so_far[n] == pytest.approx(cw.panel(c).capex.tail(3).sum() + extra, abs=.02)
