import pandas as pd
import pytest

import census
import current_debt as cd

PAGE = '''<xbrli:context id="a"><xbrli:period><xbrli:instant>2026-12-31</xbrli:instant></xbrli:period></xbrli:context>
<xbrli:context id="b"><xbrli:entity><xbrldi:explicitMember dimension="x:Axis">x:M</xbrldi:explicitMember></xbrli:entity><xbrli:period><xbrli:instant>2026-12-31</xbrli:instant></xbrli:period></xbrli:context>
<ix:nonFraction name="crwv:RecourseDebtCurrent" contextRef="a" scale="6">9,000</ix:nonFraction>
<ix:nonFraction name="crwv:NonRecourseDebtCurrent" contextRef="a" scale="6"><span>1,000</span></ix:nonFraction>
<ix:nonFraction name="crwv:RecourseDebtCurrent" contextRef="b" scale="6">77</ix:nonFraction>'''


def facts(**tags):
    return {t: {"units": {"USD": [dict(end=e, filed="2027-01-01", form="10-Q", val=v) for e, v in r.items()]}} for t, r in tags.items()}


def test_both_lines_are_read_from_the_filing_and_breakdowns_ignored(tmp_path):
    (tmp_path / "filings").mkdir()
    (tmp_path / "filings" / "crwv_10-Q_x.htm").write_text(PAGE)
    s = cd.crwv(facts(LongTermDebtCurrent={"2026-03-31": 7e9}), str(tmp_path), str(tmp_path))
    assert s["2026-12-31"] == 10e9 and s["2026-03-31"] == 7e9
    (tmp_path / "crwv_current_debt.csv").write_text("balance_date,recourse_usd_mn,non_recourse_usd_mn\n2026-12-31,9000,5\n")
    with pytest.raises(ValueError, match="current debt at 2026-12-31"):
        cd.crwv(facts(LongTermDebtCurrent={"2026-03-31": 7e9}), str(tmp_path), str(tmp_path))


def test_the_next_twelve_months_tag_is_not_taken_at_its_word_in_a_quarterly_report():
    d = pd.Timestamp("2026-06-30")
    v, t = census.principal_due("meta", facts(**{cd.NEXT: {"2026-06-30": 2.75e9}, cd.REST: {"2026-06-30": 0.5e9}}), d)
    assert v == 3.25e9 and t.startswith("at most")
    y = pd.Timestamp("2025-12-31")
    v, t = census.principal_due("meta", facts(**{cd.NEXT: {"2025-12-31": 2e9}}), y)
    assert v == 2e9 and t == cd.NEXT                                       # at a year-end the tag is right
