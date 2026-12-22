import pandas as pd
import pytest

import capex_season as c

COLS = ["company", "period", "low_usd_bn", "high_usd_bn", "basis", "given_on", "change_vs_prior", "source", "grade", "basis_code"]
EST = pd.DataFrame([("Amazon", 2027, 319.1, "2026-12-20"), ("Amazon", 2027, 256.5, "2026-08-05"), ("Alphabet", 2027, 350.0, "2026-12-20")],
                   columns=["company", "year", "value_usd_bn", "published"])


def g(*rows):
    return pd.DataFrame([r + ("test", "x", "cash" if r[4] == "cash capex" else "other") for r in rows], columns=COLS)


def amazon(plan, q4=60, actual=236, basis="cash capex", q3=None):
    return [("Amazon", "CY2026", 220, 220, "cash capex", "2026-10-29", "held"), ("Amazon", "CY2026", actual, actual, "cash capex", "2027-02-04", "actual"),
            ("Amazon", "Q4-2026", q4, q4, "cash capex", "2027-02-04", "actual"),
            ("Amazon", "Q3-2026", q3 or q4, q3 or q4, "cash capex", "2026-10-29", "actual"), ("Amazon", "CY2027", plan, plan, basis, "2027-02-04", "new")]


def run(*rows):
    return c.verdict(c.read(g(*rows), EST))


def test_nothing_is_said_before_a_figure():
    assert run(*amazon(300)[:1])["reading"] == "no 2027 figure yet"


@pytest.mark.parametrize("plan, want", [(235, "spending turns down"), (227, "spending turns down"), (237, "a flat plan"), (228, "spending turns down"), (264, "a flat plan"), (265, "keeps rising")])
def test_the_pace_decides_not_the_annual_growth(plan, want):
    assert run(*amazon(plan))["reading"] == want


def test_a_growing_year_can_still_mean_a_fall_during_it():
    v = run(*amazon(290, q4=80))          # up 23% on 2026, but under the 320 that the fourth quarter's pace gives
    assert v["growth"] > 0.2 and v["reading"] == "peaks, then falls during 2027"


def test_matching_analysts_is_as_expected_and_old_estimates_are_ignored():
    t = c.read(g(*amazon(319.1)), EST)
    assert t.analysts_2027.iloc[0] == 319.1 and t.analysts_n.iloc[0] == 1
    assert c.verdict(t)["against_analysts"] == "as expected"
    assert run(*amazon(290))["against_analysts"] == "below analysts"


def test_without_the_fourth_quarter_there_is_no_reading():
    rows = [r for r in amazon(300) if r[1] != "Q4-2026"]
    assert run(*rows)["reading"] == "not read yet"


def test_a_change_of_basis_is_not_counted_and_words_are_refused():
    assert run(*amazon(300, basis="cash capex, excluding finance leases"))["companies"] == 0
    with pytest.raises(ValueError, match="Words"):
        run(*amazon(None))


def test_one_lumpy_quarter_decides_nothing():
    low = run(*amazon(230, q4=45, q3=75.9, actual=220))                # the fourth alone would say "keeps rising"
    assert low["pace"] > 1.10 and low["reading"] == "a flat plan"
    high = run(*amazon(300, q4=80, q3=51.35, actual=212))              # the audit's case: the fourth alone would say "peaks"
    assert high["pace"] < 0.95 and high["reading"] == "a flat plan"
    assert run(*amazon(300, q4=68, q3=51.35, actual=200))["reading"] == "keeps rising"


def test_without_the_third_quarter_there_is_no_reading():
    assert run(*[r for r in amazon(300) if r[1] != "Q3-2026"])["reading"] == "not read yet"


def test_the_change_leaves_past_seasons_alone():
    h = pd.read_csv("results/hyperscalers.csv").pivot_table(index="quarter", columns="company", values="capex")
    for y, cos in ((2023, ["Meta"]), (2024, ["Amazon", "Alphabet", "Meta"]), (2025, ["Amazon", "Alphabet", "Meta"])):
        assert (h.loc[f"{y}Q4", cos] >= h.loc[f"{y}Q3", cos]).all()


def test_every_row_in_the_file_has_its_companys_code():
    g = pd.read_csv("reported/capex_guidance.csv")
    assert (g[g.company.isin(c.COMPANIES)].basis_code == g[g.company.isin(c.COMPANIES)].company.map(c.BASIS)).all()


def test_the_current_files_read():
    c.read(pd.read_csv("reported/capex_guidance.csv"), pd.read_csv("reported/capex_estimates.csv"))
