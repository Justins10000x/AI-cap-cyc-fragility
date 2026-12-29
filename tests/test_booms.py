import json
import os

import numpy as np
import pandas as pd
import pytest

import booms as b
import fetch_data as fd


def series(v, start="2010Q1"):
    return pd.Series(np.array(v, float), index=pd.period_range(start, periods=len(v), freq="Q"))


def test_event_c_needs_a_quarter_a_fifth_below_the_year_before():
    same = [100.0] * 4
    assert b.happens(np.array([same + [100, 100, 80, 100], same + [100, 100, 80.1, 100]])).tolist() == [True, False]


def test_paths_average_out_to_the_totals_they_are_aimed_at():
    g = np.tile([0.0, 0.1, 0.0, 0.1], 10); swings = np.repeat([0.05, -0.05, 0.02, -0.02, 0, 0.03, -0.03, 0.0, 0.2, 0.2], 4)[: len(g)]
    t = series(np.exp(np.cumsum((g + swings)[:39])), "2017Q1")
    assert t.index[-1] == pd.Period("2026Q3")
    now = t.iloc[-1]; L = b.paths(t, (5 * now, 5.5 * now), n=5_000)
    assert L[:, 4:8].sum(axis=1).mean() == pytest.approx(5 * now) and L[:, 8:].sum(axis=1).mean() == pytest.approx(5.5 * now)
    assert b.paths(t, (5 * now, 5.5 * now), n=5_000, width=0.0).std(axis=0).max() == pytest.approx(0, abs=1e-6)


def test_a_run_of_boom_quarters_is_one_episode_and_an_unfinished_one_has_no_answer():
    boom = [10] * 8 + [20] * 8                                # doubles, then what?
    assert [x for _, x in b.episodes(series(boom + [15] * 8), 1.5)] == [True]
    assert [x for _, x in b.episodes(series(boom + [20] * 8), 1.5)] == [False]
    assert [x for _, x in b.episodes(series(boom), 1.5)] == [None]


def test_companies_booms_cuts_and_those_that_vanish():
    p = pd.DataFrame(np.nan, index=[1, 2, 3, 4, 5, 6], columns=list(b.YEARS))
    p.loc[1, [2010, 2012, 2013, 2014]] = [1, 2, 2, 1.6]       # cut of 20% in the second year
    p.loc[2, [2010, 2012, 2013, 2014]] = [1, 2, 2, 1.61]      # not quite
    p.loc[3, [2010, 2012, 2013]] = [1, 2, 2]                  # vanished
    p.loc[4, [2010, 2012, 2013]] = [1, 2, 1]                  # cut, then vanished
    p.loc[5, [2010, 2012, 2013, 2014]] = [0.4, 0.9, 0.1, 0.1] # too small
    p.loc[6, [2010, 2012, 2013]] = [1, 2, 0]                  # stopped spending: a cut, not a disappearance (audit A064)
    share, _, n, gone = b.rate(b.boom_years(p), .2); assert (share, n, gone) == (pytest.approx(3 / 4), 4, 1)
    assert b.rate(b.boom_years(p), .1)[0] == 1.0


def test_a_certain_cut_counts_even_if_the_other_year_is_unclear():
    r = pd.DataFrame([dict(cik=1, one=-0.5, two=-0.12, switch1=False, switch2=True), dict(cik=2, one=0.1, two=-0.12, switch1=False, switch2=True)])
    j = b.judged(r, .1); assert j[0] == 1.0 and np.isnan(j[1])


def test_kaplan_meier_takes_unfinished_booms_fairly():
    assert b.kaplan_meier([(8, None)] * 7 + [(7, 4)]) == pytest.approx(1 / 8) and b.kaplan_meier([(8, None)] * 3) == 0
    assert b.kaplan_meier([(8, 2), (3, None), (8, 5), (8, None)]) == pytest.approx(1 - 3 / 4 * 1 / 2)       # the one last seen in quarter 3 isn't at risk in quarter 5


def test_a_parent_and_its_subsidiary_count_once():
    p = pd.DataFrame(np.nan, index=[1, 2, 3, 4], columns=list(b.YEARS))
    p.loc[1, [2010, 2011, 2012]] = [1.0, 2.0, 3.0]; p.loc[2, [2011, 2012]] = [2.0, 3.0]            # 2 files 1's accounts
    p.loc[3, [2010, 2011]] = [1.0, 5.0]; p.loc[4, [2010, 2011]] = [0.01, 0.02]                    # 3 matches once, by chance
    assert b.doubles(p) == [2]
    for i, v in ((5, [1.1, 1.2, 1.3, 1.4, 1.5, 1.6]), (6, [1.1, 1.2, 2.3, 2.4, 2.5, 2.6])):          # strangers that share two figures in six years
        p.loc[i, range(2015, 2021)] = v
    assert b.doubles(p) == [2]


def test_the_range_for_groups_redraws_companies():
    r = pd.DataFrame([dict(cik=i, year=2012, level=1.0, next=0.5 if i < 10 else 1.2, after=1.2) for i in range(20)])
    lo, hi = b.groups_range(r, .1, draws=40); assert 0 <= lo < (b.groups(r, n=4000) <= -.1).mean() < hi <= 1


def frames(folder, first, second):
    for t, rows in zip(b.TAGS, (first, second)):
        for y in b.YEARS:
            with open(folder / f"{t}_CY{y}.json", "w") as f:
                json.dump({"data": [dict(cik=c, val=v[y] * 1e9) for c, v in rows.items() if y in v]}, f)


def test_a_company_that_changes_tags_keeps_its_later_years(tmp_path):
    old = {2010: 1, 2011: 1.5, 2012: 2.0}
    frames(tmp_path, {1: old, 2: {y: 1.1 * v for y, v in old.items()}, 3: {2010: 1.0}}, {1: {2012: 2.05, 2013: 1.7, 2014: 1.7}, 2: {2013: 1.0, 2014: 1.0}, 3: {2010: 1.02, 2012: 3.0}})
    p = b.company_years(str(tmp_path)); assert p.loc[1, [2012, 2013, 2014]].tolist() == [2.0, 1.7, 1.7] and p.loc[3, 2010] == 1.0
    assert p.attrs["switched"].loc[1, 2013] and not p.attrs["switched"].loc[1, 2014] and not p.attrs["switched"].loc[1, 2012]
    r = b.boom_years(p); r = r[r.year == 2012].set_index("cik")
    j = b.judged(r, .1); assert np.isnan(j[1]) and j[2] == 1.0          # down 15% across the switch is too near the 10% line to say; down 50% isn't


def test_groups_offset_each_other():
    r = pd.DataFrame([dict(cik=i, year=2012, level=1.0, next=0.7 if i < 5 else 1.3, after=1.0) for i in range(10)])
    assert (b.groups(r, n=500) <= -0.2).mean() < 0.35


TITLES = ["Gross Private Domestic Investment: Fixed Investment: Nonresidential", "Gross Private Domestic Investment: Fixed Investment: Nonresidential: Equipment",
          "Private fixed investment: Nonresidential: Equipment: Industrial equipment", "Private fixed investment: Nonresidential: Structures: Manufacturing"]


def test_types_are_chosen_by_title_at_the_lowest_level():
    assert all(map(b.is_type, TITLES[1:])) and not b.is_type("Real private fixed investment: Nonresidential: Equipment") and not b.is_type("Private Residential Fixed Investment")
    assert b.lowest_level(TITLES) == TITLES[2:]
    more = ["Gross Private Domestic Investment: Fixed Investment: Nonresidential: Equipment: Information Processing Equipment",
            "Private fixed investment: Nonresidential: Information processing equipment and software: Computers and peripheral equipment",
            "Private fixed investment: Nonresidential: Equipment and software (DISCONTINUED)", "Private fixed investment in new structures: Nonresidential structures"]
    assert b.lowest_level(TITLES + more) == TITLES[2:] + more[1:2]


def test_the_count_starts_after_nine_boom_quarters():
    q = [10.0] * 8 + [20] * 4 + [30] * 4 + [45] * 4 + [60] * 4
    assert [x for _, x in b.stages(series(q + [40] * 8), 1.5)] == [True] and [x for _, x in b.episodes(series(q + [40] * 8), 1.5)] == [False]
    assert [x for _, x in b.stages(series(q + [60] * 8), 1.5)] == [False]
    assert [x for _, x in b.stages(series(q + [60, 40]), 1.5)] == [True]          # the cut has come, though the window isn't over
    assert b.wait(series(q + [60] * 8 + [40]), pd.Period("2014Q4")) == 13 and np.isnan(b.wait(series(q), pd.Period("2014Q4")))
    t, x = b.stages(series(q), 1.5)[0]; assert x is None and str(t) == "2014Q4"      # the boom starts in 2012 Q4


def test_the_download_saves_whole_years_and_hides_the_key(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path); seen = []
    def get(url, headers, tries=3):
        seen.append(url)
        if "sec.gov" in url:
            return json.dumps({"data": [{"cik": 1, "val": 2e9}]}).encode()
        return json.dumps({"count": 4, "seriess": [dict(id=f"S{i}", title=t, frequency_short="Q", units="Billions of Dollars", seasonal_adjustment_short="SAAR") for i, t in enumerate(TITLES)]}).encode()
    monkeypatch.setattr(fd, "_get", get); monkeypatch.setattr(fd, "fred_csv", lambda sid, key: b"observation_date,X\n2020-01-01,1\n")
    assert fd.fetch_booms("data", "A B a@b.c", "SECRET")
    assert sum("frames" in u for u in seen) == 34 and sorted(os.listdir("data/booms/types")) == [f"S{i}.csv" for i, t in enumerate(TITLES) if b.is_type(t)]
    assert b.company_years("data/booms").loc[1, 2020] == 2.0 and "SECRET" not in capsys.readouterr().out
    monkeypatch.setattr(fd, "_get", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no: SECRET")))
    assert not fd.fetch_booms("data", "A B a@b.c", "SECRET") and "SECRET" not in capsys.readouterr().out


def test_the_company_files_come_without_a_fred_key(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path); monkeypatch.delenv("FRED_API_KEY", raising=False)
    monkeypatch.setattr(fd, "_get", lambda url, headers, tries=3: json.dumps({"data": [{"cik": 1, "val": 2e9}]}).encode() if "sec.gov" in url else 1 / 0)
    assert fd.fetch_booms("data", "A B a@b.c") and sum("CY" in f for f in os.listdir("data/booms")) == 34


def test_the_sec_contact_must_hold_an_email_address():
    asked = iter(["…", "Jane Doe jane@example.com"])
    assert fd.sec_contact("Jane Doe jane@example.com") == "Jane Doe jane@example.com"
    assert fd.sec_contact("…", ask=lambda _: next(asked), tty=True) == "Jane Doe jane@example.com"
    assert fd.sec_contact("…", tty=False) is None and fd.sec_contact(None, tty=False) is None
