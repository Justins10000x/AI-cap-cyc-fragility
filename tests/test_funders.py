"""R020 (audit/r020_acceptance.md): deduplication, announced vs executed, allocation, types, measures."""
import pandas as pd
import pytest

import funders as fd

REPORTS, TYPES = fd.load()


def ev(as_of=None):
    return fd.events(REPORTS, as_of).set_index("event")


def test_the_real_file_is_valid():
    assert fd.check(REPORTS, TYPES) == []


def test_openai_rounds_deduplicate_into_one_event_each():
    # must-pass 2: the Feb-Mar 2026 round (announced 27 Feb, closed 31 Mar) and the Nov 2026 tranches
    E = ev()
    assert (E.node == "openai").sum() == 3                      # two rounds plus the Nvidia credit support
    r1, r2 = E.loc["OAI-2026R1"], E.loc["OAI-2026R2"]
    assert (r1.headline, r1.net, r1.announced_only) == (122, 87, 35)    # Amazon's contingent $35B
    assert (r2.headline, r2.net) == (15, 15) and r2.reports == "OAI-2026R2-a;OAI-2026R2-b"


def test_the_sixty_day_rule_without_event_keys():
    base = dict(event_key="", closed_date="", currency="USD", announced_only="", pre_money_bn="", post_money_bn="",
                prior_post_money_bn="", lead="Nvidia", investors="Nvidia", allocations="", source="s",
                source_type="secondary", other_sources="", grade="g", corrects="", note="", node="x",
                instrument="equity", amount_kind="committed")
    R = pd.DataFrame([dict(base, report_id="a", public_date="2026-01-01", amount="2"),
                      dict(base, report_id="b", public_date="2026-02-25", amount="3"),      # 55 days: same
                      dict(base, report_id="c", public_date="2026-05-01", amount="4")])     # 65 days on: new
    E = fd.events(R)
    assert list(E.reports) == ["a;b", "c"]


def test_a_headline_is_not_a_contract():
    # must-pass 3: the July $250B backstop proposal against the $105B guarantee filed in August
    s = ev().loc["NVDA-SBE-2026"]
    assert (s.headline, s.executed, s.announced_only) == (250, 105, 145)
    before = ev("2026-07-31").loc["NVDA-SBE-2026"]               # only the proposal was public
    assert (before.net, before.executed, before.announced_only) == (0, 0, 250)


def test_point_in_time():
    r1 = ev("2026-02-28").loc["OAI-2026R1"]                      # announced, not yet closed
    assert (r1.headline, r1.net, r1.executed) == (110, 75, 0)
    assert "OAI-2026R2" not in ev("2026-11-05").index


def test_allocation_rule_and_variant():
    r1 = ev().loc["OAI-2026R1"].to_dict()
    a = fd.allocate(r1)
    assert a["Amazon"] == 15 and a["Microsoft"] == pytest.approx(4.5)         # 9 left: half to the 5 co-leads
    assert a["MGX"] == pytest.approx(0.9) and sum(a.values()) == pytest.approx(87)
    e = fd.allocate(r1, "equal")
    assert e["Microsoft"] == pytest.approx(1.5) and e["MGX"] == pytest.approx(1.5)
    t = fd.by_type(r1, TYPES)
    assert t["loop"] == pytest.approx(49.5) and t["backer"] == 30 and t["sovereign"] == pytest.approx(0.9)


def test_untyped_investors_are_errors():
    R = REPORTS.copy()
    R.loc[0, "investors"] += ";Mystery Fund"
    assert any("Mystery Fund" in e for e in fd.check(R, TYPES))


def test_measures():
    m = fd.measures(REPORTS, TYPES, "2026-03-31")
    assert m["a_outside_share"] == pytest.approx(80.4 / 87) and m["b_down_share"] == 0
    assert fd.measures(REPORTS, TYPES, "2026-03-31", "equal")["a_outside_share"] == pytest.approx(78 / 87)
    c = fd.measures(REPORTS, TYPES, "2026-11-30")                 # events announced Dec 2025 - May 2026
    assert c["c_not_executed"] == pytest.approx(35 / 122)
    assert fd.measures(REPORTS, TYPES, "2026-11-30", filed_only=True)["a_equity_bn"] == 0   # the Nov round is secondary-only


def test_down_rounds_are_detected():
    R = REPORTS[REPORTS.report_id == "OAI-2026R2-a"].copy()
    R["pre_money_bn"], R["prior_post_money_bn"] = "700", "852"
    assert fd.measures(R, TYPES, "2026-11-30")["b_down_share"] == 1.0


def test_no_live_measure_before_registration():
    assert fd.REGISTERED_ON is None
    with pytest.raises(RuntimeError):
        fd.live(REPORTS, TYPES, "2026-12-31")


def test_currency_is_converted_at_the_announcement_date_rate(tmp_path):
    pd.DataFrame({"observation_date": ["2025-09-08", "2025-09-09", "2025-10-01"],
                  "DEXUSEU": ["1.17", "1.20", "1.10"]}).to_csv(tmp_path / "fx_usd_per_eur.csv", index=False)
    assert fd.usd_rate("EUR", "2025-09-09", str(tmp_path)) == pytest.approx(1.20)
    assert fd.usd_rate("EUR", "2025-09-13", str(tmp_path)) == pytest.approx(1.20)     # weekend: last value
    with pytest.raises(ValueError):
        fd.usd_rate("EUR", "2025-01-01", str(tmp_path))
