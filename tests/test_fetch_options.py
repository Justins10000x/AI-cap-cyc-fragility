"""fetch_data.fetch_options with a stand-in for yfinance (no network)."""
import os
from datetime import datetime, timezone
from types import SimpleNamespace

import pandas as pd

import fetch_data


class _Ticker:
    def __init__(self, t):
        self.options = () if t == "CRWV" else ("2026-12-18", "2027-01-15")

    def option_chain(self, exp):
        row = pd.DataFrame({"strike": [100.0], "lastPrice": [1.5], "impliedVolatility": [0.6]})
        return SimpleNamespace(calls=row, puts=row)


def test_options_saved_by_date_and_failures_reported(tmp_path):
    fake = SimpleNamespace(Ticker=_Ticker)
    ok = fetch_data.fetch_options(str(tmp_path), yf=fake, now=datetime(2026, 12, 7, 2, tzinfo=timezone.utc))
    d = tmp_path / "options" / "2026-12-07"
    assert not ok                                   # CRWV listed no expiries: reported, others still saved
    nv = pd.read_csv(d / "nvda_options.csv")
    assert len(nv) == 4 and set(nv.type) == {"call", "put"} and set(nv.expiration) == {"2026-12-18", "2027-01-15"}
    assert not os.path.exists(d / "crwv_options.csv")


def test_ciks_for_reads_secs_ticker_map():
    m = {"0": {"cik_str": 1287750, "ticker": "ARCC", "title": "Ares Capital Corp"},
         "1": {"cik_str": 1655888, "ticker": "OBDC", "title": "Blue Owl Capital Corp"}}
    assert fetch_data.ciks_for(m, ["ARCC", "OBDC", "ZZZZ"]) == {"ARCC": "0001287750", "OBDC": "0001655888"}


def test_alfred_skips_without_a_key_and_never_prints_it(capsys, monkeypatch, tmp_path):
    monkeypatch.delenv("FRED_API_KEY", raising=False)
    assert fetch_data.fetch_alfred(str(tmp_path)) is False
    def boom(url, headers, tries=3):
        raise RuntimeError(f"HTTP 400 for {url}")
    monkeypatch.setattr(fetch_data, "_get", boom)
    assert fetch_data.fetch_alfred(str(tmp_path), key="SECRETKEY123") is False
    assert "SECRETKEY123" not in capsys.readouterr().out


def test_a_stale_rerun_never_replaces_a_live_snapshot(tmp_path):
    import types
    from datetime import datetime, timezone
    import pandas as pd
    import fetch_data as fd

    def fake_yf(bid):
        chain = types.SimpleNamespace(calls=pd.DataFrame({"strike": [100.0], "bid": [bid], "ask": [1.0]}),
                                      puts=pd.DataFrame({"strike": [100.0], "bid": [bid], "ask": [1.0]}))
        tk = types.SimpleNamespace(options=["2026-12-18"], option_chain=lambda e: chain)
        return types.SimpleNamespace(Ticker=lambda t: tk)
    morning = datetime(2026, 12, 17, 16, 0, tzinfo=timezone.utc)
    evening = datetime(2026, 12, 17, 22, 0, tzinfo=timezone.utc)
    fd.fetch_options(str(tmp_path), yf=fake_yf(0.9), now=morning)
    fd.fetch_options(str(tmp_path), yf=fake_yf(0.0), now=evening)             # after the close: no bids
    kept = pd.read_csv(tmp_path / "options" / "2026-12-17" / "mu_options.csv")
    assert kept.fetched_utc.iloc[0] == "2026-12-17T16:00:00Z"
