import pandas as pd
import pytest

import building as b


def test_what_is_said_when_cash_and_building_part_ways():
    assert b.verdict(-.25, -.21) == "C, confirmed by building" and b.verdict(-.25, .05).startswith("C on cash only")
    assert b.verdict(.05, -.20) == "a cut that cash doesn't show yet" and b.verdict(.1, .1) == "neither"


def test_amazons_changes_add_up_to_its_year_end_piles():
    h = pd.read_csv(b.HAND); h = h[h.company == "Amazon"].set_index(["item", "period"]).usd_bn
    nine = 4.849                                         # nine months of 2025, the same filing
    assert h["unpaid_at_year_end", "2025Q4"] - h["unpaid_at_year_end", "2024Q4"] == pytest.approx(nine + h["rise_in_unpaid", "2025Q4"], abs=.1)


def test_a_supplier_loan_counts_as_building_and_an_unknown_part_blanks_the_sum():
    t = b.table().set_index(["quarter", "company"])
    assert t.building["2026Q3", "Amazon"] == pytest.approx(t.cash["2026Q3", "Amazon"] + .853 + t.leases["2026Q3", "Amazon"])
    assert t.building.isna()["2026Q1", "Amazon"]
