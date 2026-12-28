import csv

import pytest

import wide_credit as w


def test_at_least_one_of_several():
    p = [.01, .05, .10]
    assert w.any_of(p, 0.0) == pytest.approx(1 - .99 * .95 * .90, abs=1e-9)
    assert max(p) < w.any_of(p, 0.7) < w.any_of(p, 0.3) < w.any_of(p, 0.0)


def test_the_registered_base_rates_are_the_ones_computed_here():
    r = {x["qid"]: x for x in csv.DictReader(open("forecasts/register.csv", newline=""))}
    assert float(r["CREDIT-FIVE-2028"]["baseline_probability"]) == pytest.approx(w.group(), abs=5e-4)
    assert float(r["CREDIT-NBIS-2028"]["baseline_probability"]) == float(r["CREDIT-IREN-2028"]["baseline_probability"]) == w.TWO_YEARS["B-"]
