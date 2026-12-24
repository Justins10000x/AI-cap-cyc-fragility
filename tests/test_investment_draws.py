import pytest

import investment_draws as v


def test_the_year_ago_quarters_line_up():
    level = [100, 100, 100, 100, 120]                    # the last four are the year-ago figures for the next four quarters
    fall, slow, mid = v.draws(level, [0.0], n=10)
    assert (fall, slow) == (0.0, 1.0) and mid == pytest.approx(0.0)   # flat at 120: no fall, but 0% by the fourth quarter
    assert v.draws(level, [-0.1], n=10)[0] == 1.0
