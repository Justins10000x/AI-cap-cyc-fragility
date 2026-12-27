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
    p = pd.DataFrame(np.nan, index=[1, 2, 3, 4, 5], columns=list(b.YEARS))
    p.loc[1, [2010, 2012, 2013, 2014]] = [1, 2, 2, 1.6]       # cut of 20% in the second year
    p.loc[2, [2010, 2012, 2013, 2014]] = [1, 2, 2, 1.61]      # not quite
    p.loc[3, [2010, 2012, 2013]] = [1, 2, 2]                  # vanished
    p.loc[4, [2010, 2012, 2013]] = [1, 2, 1]                  # cut, then vanished
    p.loc[5, [2010, 2012, 2013, 2014]] = [0.4, 0.9, 0.1, 0.1] # too small
    share, _, n, gone = b.rate(b.boom_years(p)); assert (share, n, gone) == (pytest.approx(2 / 3), 3, 1)


def test_groups_offset_each_other():
    r = pd.DataFrame([dict(cik=i, year=2012, level=1.0, next=0.7 if i < 5 else 1.3, after=1.0, worst=-0.3) for i in range(10)])
    assert (b.groups(r, n=500) <= -0.2).mean() < 0.35


TITLES = ["Gross Private Domestic Investment: Fixed Investment: Nonresidential", "Gross Private Domestic Investment: Fixed Investment: Nonresidential: Equipment",
          "Private fixed investment: Nonresidential: Equipment: Industrial equipment", "Private fixed investment: Nonresidential: Structures: Manufacturing"]


def test_types_are_chosen_by_title_at_the_lowest_level():
    assert all(map(b.is_type, TITLES[1:])) and not b.is_type("Real private fixed investment: Nonresidential: Equipment") and not b.is_type("Private Residential Fixed Investment")
    assert b.lowest_level(TITLES) == TITLES[2:]


def test_the_download_saves_whole_years_and_hides_the_key(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path); seen = []
    def get(url, headers, tries=3):
        seen.append(url)
        if "sec.gov" in url:
            return json.dumps({"data": [{"cik": 1, "val": 2e9}]}).encode()
        return json.dumps({"count": 4, "seriess": [dict(id=f"S{i}", title=t, frequency_short="Q", units="Billions of Dollars", seasonal_adjustment_short="SAAR") for i, t in enumerate(TITLES)]}).encode()
    monkeypatch.setattr(fd, "_get", get); monkeypatch.setattr(fd, "fred_csv", lambda sid, key: b"observation_date,X\n2020-01-01,1\n")
    assert fd.fetch_booms("data", "A B a@b.c", "SECRET")
    assert sum("frames" in u for u in seen) == 34 and sorted(os.listdir("data/booms/types")) == ["S2.csv", "S3.csv"]
    assert b.company_years("data/booms").loc[1, 2020] == 2.0 and "SECRET" not in capsys.readouterr().out
    monkeypatch.setattr(fd, "_get", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no: SECRET")))
    assert not fd.fetch_booms("data", "A B a@b.c", "SECRET") and "SECRET" not in capsys.readouterr().out
