import numpy as np
import pytest

import outside_k as k


def test_a_price_at_the_floor_means_no_chance():
    assert k.remove(0.05, 0.05) == pytest.approx(0.0)
    assert k.remove(0.215, 0.055) == pytest.approx(1 - 0.785 / 0.945)


def test_two_ways_to_reach_2028():
    assert k.by_2028(0.10, 0.10, 0.22, "same ratio of hazards") == pytest.approx(0.22)        # no extra defaults, none added
    assert k.by_2028(0.17, 0.10, 0.22, "same gap") == pytest.approx(0.29)
    assert k.by_2028(0.17, 0.10, 0.22, "same ratio of hazards") > 0.29


def test_insurance_and_the_link():
    assert k.insurance(1200, 0.4, 1.0, 1.0) == pytest.approx(1 - np.exp(-0.2))
    assert k.either(0.2, 0.1, 0.0) == pytest.approx(0.28, abs=1e-4) and k.either(0.2, 0.1, 0.7) < 0.28
