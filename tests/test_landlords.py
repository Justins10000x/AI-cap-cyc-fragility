import pandas as pd
import pytest

import landlord_debt as ld
import landlord_link as lk


def test_the_cusip_decides_before_the_name():
    who = ld.matcher(ld.issues())
    assert who("anything at all", "74941YAA0") == "RD Michigan"
    assert who("APLD ComputeCo 3 LLC", "03790NAA5") == "APLD ComputeCo 3" and who("APLD ComputeCo LLC", "") == "APLD ComputeCo"
    assert who("APLD ComputeCo 2 LLC", "") == "APLD ComputeCo 2"


def test_names_that_are_not_landlords_do_not_match():
    who = ld.matcher(ld.issues())
    for n in ("Iren SpA", "National - Data Center Fund", "Hyperion Refinance Sarl", "Oracle Corp", "CoreWeave Inc", "Vantage Drilling", "City of Abilene"):
        assert who(n, "000000000") is None, n


def test_a_cut_is_a_mark_down_without_loss_on_the_tenants_own_debt():
    t = pd.DataFrame([dict(issuer="a", tenant="Oracle", issue_usd_bn=100.0), dict(issuer="b", tenant="Oracle", issue_usd_bn=None),
                      dict(issuer="c", tenant="CoreWeave", issue_usd_bn=10.0)])
    x = lk.losses(t, {"a": 5000}).set_index(["tenant", "event", "case"])
    cut = x.loc[("Oracle", "cut to junk", "central")]
    assert cut.landlord_loss == pytest.approx(15) and cut.own_debt_loss == 0 and cut.kind == "mark-down" and cut.landlords_seen_in_funds == 5
    d = x.loc[("CoreWeave", "default", "central")]
    assert d.landlord_loss == pytest.approx(4) and d.total == pytest.approx(4 + 47.505 * 0.6)


def test_money_not_yet_lent_cannot_be_lost():
    t = pd.DataFrame([dict(issuer="a", tenant="Oracle", issue_usd_bn=100.0, drawn_share=0.2), dict(issuer="b", tenant="Oracle", issue_usd_bn=10.0, drawn_share=None)])
    x = lk.losses(t).set_index(["tenant", "event", "case"]).loc[("Oracle", "default", "central")]
    assert x.landlord_loss == pytest.approx(44) and x.landlord_loss_drawn == pytest.approx(12)


def test_worse_cases_cost_more():
    x = lk.losses(ld.issues())
    for _, g in x.groupby(["tenant", "event"]):
        assert g.total.is_monotonic_increasing
