import pandas as pd
import pytest

import customer_advances as ca


def panel():
    q = pd.to_datetime(["2026-06-30", "2026-09-30"])
    return pd.DataFrame([dict(company=c, quarter=d, billed_ahead=1000.0, not_yet_paid=u, net=1000.0 - u, can_be_cancelled=k, note=n)
                         for c, k, n in (("A", 500.0, "at most: one line"), ("B", float("nan"), None)) for d, u in zip(q, (0.0, 900.0))])


def test_what_is_not_stated_is_never_shown_as_nothing():
    t = ca.together(panel()).set_index("quarter")
    assert t.can_be_cancelled["2026Q3"] == "0.5, at most"
    assert ca.together(panel().assign(can_be_cancelled=float("nan"))).can_be_cancelled.iloc[0] == "not stated"


def test_the_balance_is_not_added_up_over_the_year():
    t = ca.together(panel()).set_index("quarter").loc["Four quarters"]
    assert (t.billed_ahead, t.not_yet_paid, t.net, t.can_be_cancelled) == ("4.0", "1.8", "2.2", "a balance, not a sum")


def test_only_quarters_every_company_has_are_shown():
    f = lambda a, u: {ca.AHEAD: None}
    hand = pd.DataFrame([dict(company="N", quarter=pd.Timestamp("2026-09-30"), item=i, usd_mn=v, note="") for i, v in (("billed_ahead", 10.0), ("not_yet_paid", 4.0), ("can_be_cancelled", 3.0))])
    flow = lambda v: {"units": {"USD": [dict(start=s, end=e, val=v * 1e6, filed="2026-11-01", form="10-Q") for s, e in (("2026-04-01", "2026-06-30"), ("2026-07-01", "2026-09-30"))]}}
    feed = {c: {ca.AHEAD: flow(5.0), u: flow(1.0)} for c, (_, u) in ca.FEED.items()}
    p = ca.lines(hand, feed)
    assert set(p.quarter) == {pd.Timestamp("2026-09-30")} and p.net.sum() == pytest.approx(4 + 4 + 6)
    assert p.set_index("company").can_be_cancelled["N"] == 3.0
