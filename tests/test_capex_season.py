import pandas as pd
import pytest

import capex_season as c

COLS = ["company", "period", "low_usd_bn", "high_usd_bn", "basis", "given_on", "change_vs_prior", "source", "grade"]


def g(*rows):
    return pd.DataFrame([r + ("test", "x") for r in rows], columns=COLS)


BASE = [("Amazon", "CY2026", 220, 220, "cash capex", "2026-10-29", "held"), ("Alphabet", "CY2026", 195, 205, "capex", "2026-10-28", "held")]


def test_nothing_is_said_before_a_figure():
    assert c.verdict(c.read(g(*BASE)))["reading"] == "no 2027 figure yet"


def test_total_growth_and_reading():
    t = c.read(g(*BASE, ("Amazon", "CY2027", 260, 280, "cash capex", "2027-02-04", "new"), ("Alphabet", "CY2027", 270, 290, "capex", "2027-02-02", "new")))
    v = c.verdict(t)
    assert v["growth"] == pytest.approx(550 / 420 - 1) and v["reading"] == "about as expected" and v["t1a"] == "no"


def test_the_actual_replaces_guidance_as_the_base():
    t = c.read(g(*BASE, ("Amazon", "CY2026", 230, 230, "cash capex", "2027-02-04", "actual"), ("Amazon", "CY2027", 220, 220, "cash capex", "2027-02-04", "new")))
    assert t.base_2026.iloc[0] == 230 and c.verdict(t)["t1a"] == "Amazon" and c.verdict(t)["reading"] == "spending turns down"


def test_a_change_of_basis_is_not_counted_and_words_are_refused():
    t = c.read(g(*BASE, ("Amazon", "CY2027", 300, 300, "including leases", "2027-02-04", "new")))
    assert c.verdict(t)["companies"] == 0
    with pytest.raises(ValueError, match="Words"):
        c.read(g(*BASE, ("Amazon", "CY2027", None, None, "cash capex", "2027-02-04", "higher")))


def test_bands_cover_every_growth_once():
    tops = [b[0] for b in c.BANDS]
    assert tops == sorted(tops) and [c.band(x)[0] for x in (-.01, 0, .15, .30, .45)] == [b[1] for b in c.BANDS]


def test_the_current_file_reads():
    c.read(pd.read_csv("reported/capex_guidance.csv"))
