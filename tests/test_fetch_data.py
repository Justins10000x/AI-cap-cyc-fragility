

def test_fred_through_the_api_gives_the_same_file_as_the_web_page(monkeypatch, tmp_path, capsys):
    import json
    import pandas as pd
    import fetch_data as fd
    seen = []
    def get(url, headers, tries=3):
        seen.append(url)
        return json.dumps(dict(observations=[dict(date="2026-01-01", value="1.5"), dict(date="2026-02-01", value=".")])).encode()
    monkeypatch.setattr(fd, "_get", get)
    monkeypatch.setattr(fd, "FRED", {"a.csv": "AAA"})
    assert fd.fetch_fred(str(tmp_path), key="SECRET") and "api.stlouisfed.org" in seen[0]
    s = pd.read_csv(tmp_path / "a.csv", index_col=0)
    assert list(s.columns) == ["AAA"] and s.index.name == "observation_date" and s.AAA.iloc[0] == 1.5 and s.AAA.isna().iloc[1]


def test_fred_gives_up_after_three_misses_and_hides_the_key(monkeypatch, tmp_path, capsys):
    import fetch_data as fd
    calls = []
    def get(url, headers, tries=3):
        calls.append(url)
        raise RuntimeError(f"HTTP 400 for {url}")
    monkeypatch.setattr(fd, "_get", get)
    monkeypatch.setattr(fd, "FRED", {f"{i}.csv": f"S{i}" for i in range(6)})
    assert not fd.fetch_fred(str(tmp_path), key="SECRET")
    assert len(calls) == 3 and "SECRET" not in capsys.readouterr().out


def test_a_series_whose_title_does_not_fit_is_not_saved(monkeypatch, tmp_path, capsys):
    import json
    import fetch_data as fd
    def get(url, headers, tries=3):
        if "observations" in url:
            return json.dumps(dict(observations=[dict(date="2026-01-01", value="1")])).encode()
        return json.dumps(dict(seriess=[dict(title="Fixed Investment: Nonresidential: Equipment")])).encode()
    monkeypatch.setattr(fd, "_get", get)
    monkeypatch.setattr(fd, "FRED", {"ipe.csv": "Y034RC1Q027SBEA", "all.csv": "Y033RC1Q027SBEA"})
    assert not fd.fetch_fred(str(tmp_path), key="SECRET")
    assert not (tmp_path / "ipe.csv").exists() and (tmp_path / "all.csv").exists() and "WRONG SERIES" in capsys.readouterr().out


def test_all_vintages_are_paged_and_keep_their_dates(monkeypatch, tmp_path, capsys):
    import json
    import fetch_data as fd
    seen = []
    def get(url, headers, tries=3):
        seen.append(url)
        o = dict(realtime_start="2001-01-05", realtime_end="9999-12-31", date="2000-11-01", value="7", extra="x")
        return json.dumps(dict(count=150000, observations=[o])).encode()
    monkeypatch.setattr(fd, "_get", get)
    assert fd.fetch_vintages(str(tmp_path), key="SECRET")
    d = json.load(open(tmp_path / "alfred_vintages_neworder.json"))
    assert len(d["observations"]) == 2 and set(d["observations"][0]) == {"realtime_start", "realtime_end", "date", "value"}
    assert "offset=100000" in seen[1] and "SECRET" not in capsys.readouterr().out + json.dumps(d)
