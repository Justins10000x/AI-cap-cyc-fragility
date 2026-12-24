import pandas as pd
import pytest

import watchlist as w

BASE = [("IREN", "FY2027", 27.5, "2026-08-27", "", ""), ("IREN", "FY2027", 20, "2026-11-05", "money", "money"), ("Nebius", "CY2027", 42.5, "2026-11-12", "", "")]


def plans(*more):
    p = pd.DataFrame(BASE + list(more), columns=["company", "period", "mid", "given_on", "cause_research", "cause_audit"])
    return p.assign(low_usd_bn=p.mid, high_usd_bn=p.mid)


def status(*more):
    return w.y11(plans(*more))[0]


def test_cuts_before_the_light_and_repeated_plans_do_not_count():
    assert status() == "no event yet"
    assert status(("IREN", "FY2027", 20, "2027-02-04", "money", "money")) == "no event yet"          # 27% below August, but not a cut
    assert status(("IREN", "FY2027", 18.1, "2027-02-04", "money", "money")) == "no event yet"
    assert status(("IREN", "FY2027", 18, "2027-02-04", "money", "money")) == "neither"               # exactly 10%, one of three


def test_two_small_cuts_add_up_and_a_first_plan_is_not_a_cut():
    c = w.plan_cuts(plans(("IREN", "FY2027", 19, "2027-02-04", "money", "money"), ("IREN", "FY2027", 17.9, "2027-05-06", "money", "money")))
    assert list(c.on.astype(str)) == ["2027-05-06"] and c.before.iloc[0] == 20
    assert len(w.plan_cuts(plans(("CoreWeave", "CY2027", 5, "2027-02-25", "money", "money")))) == 0


IREN_CUT = ("IREN", "FY2027", 15, "2027-02-04", "money", "money")


@pytest.mark.parametrize("second,want", [
    (("Nebius", "CY2027", 35, "2027-05-13", "money", "money"), "STRESS"),
    (("Nebius", "CY2027", float("nan"), "2027-02-11", "money", "money"), "STRESS"),                 # withdrawn
    (("Nebius", "CY2027", 35, "2027-08-12", "money", "money"), "neither"),                          # two rounds later
    (("Nebius", "CY2027", 35, "2027-05-13", "site", "site"), "neither"),
    (("Nebius", "CY2027", 35, "2027-05-13", "money", "site"), "neither"),                           # the readers disagree
    (("IREN", "FY2027", 10, "2027-05-06", "money", "money"), "neither"),                            # the same company twice
])
def test_two_companies_in_neighbouring_rounds_both_read_as_money(second, want):
    assert status(IREN_CUT, second) == want


def test_cuts_for_other_reasons_are_shown_beside_it():
    assert "Nebius 2027-05-13" in w.y11(plans(("Nebius", "CY2027", 35, "2027-05-13", "demand", "demand")))[2]
