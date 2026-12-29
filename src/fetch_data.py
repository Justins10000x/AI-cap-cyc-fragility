"""
fetch_data.py -- download everything the project needs into ./data, in one go.

Run from the repo root, on your own machine:
    python src/fetch_data.py --sec-contact "Your Name you@example.com"

Writes (overwriting older copies; afterwards a frozen dated copy is saved by src/snapshot.py):
    data/<ticker>_us_d.csv                  daily prices (TICKERS below), Stooq-style columns
                                            (Date,Open,High,Low,Close,Volume), split-
                                            and dividend-adjusted, so src/ code reads
                                            them unchanged
    data/nvda_revenue*.json                 Nvidia revenue, SEC XBRL API (two tags)
    data/{nvda,crwv}_companyfacts.json      all XBRL facts filed by Nvidia / CoreWeave
    data/{msft,googl,amzn,meta,orcl}_companyfacts.json   the same for the hyperscalers
    data/filings/*.htm                      latest 10-Q and 10-K text, Nvidia and CoreWeave
    data/fedfunds.csv, data/hy_spread.csv   Fed funds rate and high-yield credit
                                            spread, from FRED
    data/hist_*.csv                         long FRED histories for testing the lights on past booms
    data/bdc_<ticker>_companyfacts.json     the largest listed business development companies (private
                                            credit): net asset value per share and assets, for the
                                            price-to-NAV light (audit crux Y5); prices are in TICKERS
    data/filings/<co>_submissions.json      every filing's form, date and 8-K items (resolves the
                                            register's filing-date and 8-K questions mechanically)
    data/french/*.zip                       Ken French library: 49 industry portfolios (monthly,
                                            daily) and the market factors, for base rates (R004)
    data/hist_ebp.csv                       the excess bond premium (Gilchrist-Zakrajsek; Federal Reserve),
                                            the credit analogue for History v2 (R008)
    data/alfred_*.json                      first-release (real-time) values of the history series, from
                                            the FRED API; needs a free key in the FRED_API_KEY environment
                                            variable on the Mac (never pasted anywhere else)
    data/options/<date>/<ticker>_options.csv   that day's option chains (every expiry, calls and
                                            puts) for NVDA, ORCL, CRWV, SMH: market-implied tail
                                            probabilities (audit R002). Free histories don't
                                            exist, so each run keeps its own dated copy

The SEC asks every automated client to identify itself with a name and email
(https://www.sec.gov/os/accessing-edgar-data). Pass yours with --sec-contact;
without it the SEC download is skipped and everything else still runs.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request

TICKERS = ["NVDA", "SMH", "SPY", "CRWV", "RSP",
           # the AI basket for the absorption ratio (src/market.py) and Oracle's distance to default
           "AMD", "AVGO", "TSM", "MU", "ASML", "AMAT", "MSFT", "GOOGL", "AMZN", "META", "ORCL",
           # listed private-credit vehicles (BDCs): price-to-NAV, audit crux Y5. Candidates for "the
           # three largest by assets"; the three are named from their filings when the light is registered
           "ARCC", "OBDC", "BXSL", "FSK", "GBDC", "MAIN"]
BDC_TICKERS = ["ARCC", "OBDC", "BXSL", "FSK", "GBDC", "MAIN"]
# fallback if SEC's ticker map can't be read; each CIK is checked against the filer's name
BDC_CIKS = {"ARCC": ("0001287750", "ares capital"), "OBDC": ("0001655888", "blue owl capital"),
            "BXSL": ("0001736035", "blackstone secured lending"), "FSK": ("0001422183", "fs kkr"),
            "GBDC": ("0001476765", "golub capital"), "MAIN": ("0001396440", "main street capital")}
FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FRENCH_FILES = {"ff49_monthly.zip": "49_Industry_Portfolios_CSV.zip",
                "ff49_daily.zip": "49_Industry_Portfolios_daily_CSV.zip",
                "ff_factors_monthly.zip": "F-F_Research_Data_Factors_CSV.zip"}
_SEC = "https://data.sec.gov/api/xbrl/companyconcept/CIK0001045810/us-gaap/"
# NVDA reported revenue under the ASC 606 tag for FY2019-FY2021 annual totals,
# so both tags are needed for a continuous, correctly dated series.
SEC_FILES = {"nvda_revenue.json": _SEC + "Revenues.json",
             "nvda_revenue_asc606.json":
                 _SEC + "RevenueFromContractWithCustomerExcludingAssessedTax.json",
             # every XBRL fact each company has filed: the raw material for the
             # circular-funding ratio (investments, cloud commitments, debt, capex)
             "nvda_companyfacts.json":
                 "https://data.sec.gov/api/xbrl/companyfacts/CIK0001045810.json",
             "crwv_companyfacts.json":
                 "https://data.sec.gov/api/xbrl/companyfacts/CIK0001769628.json"}
# the hyperscalers: Nvidia's biggest buyers (capex vs cash flow, debt, leases)
HYPERSCALERS = {"msft": "0000789019", "googl": "0001652044", "amzn": "0001018724",
                "meta": "0001326801", "orcl": "0001341439"}
SEC_FILES.update({f"{k}_companyfacts.json":
                  f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
                  for k, cik in HYPERSCALERS.items()})
# SpaceX (audit A063): a large builder, but not one of the five that event C names, so it stays out of HYPERSCALERS
SEC_FILES["spcx_companyfacts.json"] = "https://data.sec.gov/api/xbrl/companyfacts/CIK0001181412.json"
FRED = {"fedfunds.csv": "FEDFUNDS", "hy_spread.csv": "BAMLH0A0HYM2",
        # long histories for testing the warning lights on past booms (1990s onward).
        # IDs written 2 Dec 2026 without a live check; a wrong ID fails alone and is reported.
        "hist_ip_semiconductors.csv": "IPG3344S",          # industrial production: semiconductors & components
        "hist_orders_computers_electronics.csv": "A34SNO",  # new orders: computers & electronic products
        "hist_orders_core_capex.csv": "NEWORDER",           # new orders: nondefense capital goods ex aircraft
        "hist_invest_info_equipment.csv": "Y033RC1Q027SBEA",  # MISNAMED: this is investment in ALL equipment (found 23 Dec 2026)
        "hist_invest_ipe.csv": "Y034RC1Q027SBEA",           # private investment: information processing equipment
        "hist_sloos_ci_large.csv": "DRTSCILM",              # banks tightening business-loan standards, net %, large firms, from 1990
        "dgs10.csv": "DGS10",                               # 10-year Treasury yield, daily (R025's discount rate line, X040)
        "hist_baa_spread.csv": "BAA10Y",                    # Moody's Baa yield minus 10-year Treasury
        "hist_corporate_profits.csv": "CP",                 # corporate profits after tax
        "hist_nasdaq.csv": "NASDAQCOM",                     # Nasdaq Composite, daily from 1971
        # daily exchange rates for R020 (funding events converted at the announcement-date rate)
        "fx_usd_per_eur.csv": "DEXUSEU", "fx_usd_per_gbp.csv": "DEXUSUK", "fx_jpy_per_usd.csv": "DEXJPUS"}

# Words that must appear in the series' own title (audit A035: a wrong code gave all equipment instead of information processing for three
# weeks). "!" means must not appear. Checked through the API, so only with a key; a mismatch keeps the old file.
FRED_TITLE = {"Y034RC1Q027SBEA": "information processing", "Y033RC1Q027SBEA": "!information processing", "NEWORDER": "nondefense capital goods",
              "A34SNO": "computer", "IPG3344S": "semiconductor", "DRTSCILM": "tightening", "CP": "corporate profits", "NASDAQCOM": "nasdaq",
              "BAMLH0A0HYM2": "high yield", "BAA10Y": "baa", "DGS10": "10-year", "FEDFUNDS": "federal funds"}


def title_problem(sid: str, title: str) -> str | None:
    want = FRED_TITLE.get(sid)
    if not want:
        return None
    found = want.lstrip("!") in title.lower()
    return None if found != want.startswith("!") else f"its title is '{title}', which doesn't fit '{want}'. Old file kept"


def to_stooq_format(hist):
    """yfinance history -> Stooq-style frame: naive dates, the five columns we use."""
    import pandas as pd
    df = hist[["Open", "High", "Low", "Close", "Volume"]].copy()
    idx = pd.DatetimeIndex(df.index)
    if idx.tz is not None:
        idx = idx.tz_localize(None)
    df.index = idx.normalize()
    df.index.name = "Date"
    df = df[~df.index.duplicated(keep="last")].dropna(subset=["Close"]).sort_index()
    return df


def fetch_prices(outdir: str) -> bool:
    try:
        import yfinance as yf
    except ImportError:
        print("  yfinance is not installed:  pip install yfinance pandas")
        return False
    ok = True
    for t in TICKERS:
        try:
            hist = yf.Ticker(t).history(period="max", auto_adjust=True)
            if hist is None or hist.empty:
                raise RuntimeError("no rows returned")
            df = to_stooq_format(hist)
            path = os.path.join(outdir, f"{t.lower()}_us_d.csv")
            df.to_csv(path, date_format="%Y-%m-%d")
            print(f"  {t:5} {len(df):>6} rows  {df.index[0].date()} -> "
                  f"{df.index[-1].date()}  -> {path}")
        except Exception as e:                       # keep going on one bad ticker
            ok = False
            print(f"  {t:5} FAILED: {e}")
    return ok


OPTION_TICKERS = ["NVDA", "ORCL", "CRWV", "SMH"]
CALENDAR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "forecasts", "calendar.csv")


def option_tickers(calendar: str = CALENDAR) -> list:
    """The core chains plus every ticker that forecasts/calendar.csv names in a market_implied(...)
    baseline (R018), so the snapshot before each event has the chain it needs."""
    out = list(OPTION_TICKERS)
    if os.path.exists(calendar):
        import csv
        for r in csv.DictReader(open(calendar, newline="", encoding="utf-8")):
            for b in (r.get("baselines") or "").split(";"):
                m = re.match(r"^market_implied\(([A-Z.]+),", b.strip())
                if m and m.group(1) not in out:
                    out.append(m.group(1))
    return out


def fetch_options(outdir: str, yf=None, now=None) -> bool:
    """Save today's option chains under data/options/<UTC date>/. A same-day re-run replaces the main
    file (unless that would put a stale chain over a live one); every live chain is also kept under its
    fetch time, <ticker>_options_<HHMMSS>Z.csv."""
    from datetime import datetime, timezone
    import pandas as pd
    if yf is None:
        try:
            import yfinance as yf
        except ImportError:
            print("  yfinance is not installed:  pip install yfinance pandas")
            return False
    now = now or datetime.now(timezone.utc)
    d = os.path.join(outdir, "options", now.strftime("%Y-%m-%d"))
    os.makedirs(d, exist_ok=True)
    ok = True
    for t in option_tickers():
        try:
            tk = yf.Ticker(t)
            frames = []
            for exp in tk.options:
                chain = tk.option_chain(exp)
                frames += [chain.calls.assign(expiration=exp, type="call"),
                           chain.puts.assign(expiration=exp, type="put")]
            if not frames:
                raise RuntimeError("no expiries listed")
            out = pd.concat(frames, ignore_index=True).assign(
                underlying=t, fetched_utc=now.strftime("%Y-%m-%dT%H:%M:%SZ"))
            path = os.path.join(d, f"{t.lower()}_options.csv")
            live = float((out.bid > 0).mean()) if "bid" in out else 0.0
            if os.path.exists(path) and live < 0.3:
                # never replace a same-day snapshot taken in market hours with a stale one (R018 needs it)
                old = pd.read_csv(path)
                if "bid" in old and float((old.bid > 0).mean()) >= 0.3:
                    print(f"  {t:5} kept this morning's live snapshot ({old.fetched_utc.iloc[0]}); the new one has few live quotes")
                    continue
            out.to_csv(path, index=False)
            if live >= 0.3:
                # keep every live snapshot too (R018 amendment 1': the one used is fixed by rule, not by fit)
                out.to_csv(path.replace(".csv", now.strftime("_%H%M%SZ.csv")), index=False)
            print(f"  {t:5} {len(out):>6} contracts, {len(frames) // 2} expiries, {live:.0%} with a live bid -> {path}")
            if live < 0.3:
                print("        warning: few live quotes; US markets are probably closed (open 3:30-10:00 NZ summer "
                      "time). The snapshot is kept but market_implied.py won't use it.")
        except Exception as e:                       # keep going on one bad ticker
            ok = False
            print(f"  {t:5} FAILED: {e}")
    return ok


EBP_URL = "https://www.federalreserve.gov/econres/notes/feds-notes/ebp_csv.csv"
ALFRED = {"alfred_neworder.json": "NEWORDER", "alfred_a34sno.json": "A34SNO", "alfred_cp.json": "CP",
          "alfred_ipg3344s.json": "IPG3344S", "alfred_y033_all_equipment.json": "Y033RC1Q027SBEA",
          "alfred_y034_information_processing.json": "Y034RC1Q027SBEA"}
# Until 23 Dec 2026 these two were saved as alfred_ipe.json (which held ALL equipment) and alfred_info_equipment.json (information
# processing). Don't read those old files.


# Prediction markets that price our questions (audit A041). No key needed. Read before each deadline, so forecasts can be scored against them.
POLYMARKET = ("meta-2027-capex-guidance-above", "amazon-2027-capex-guidance-above", "alphabet-2027-capex-guidance-above",
              "oracle-downgraded-to-junk-by-moodys-or-sp-by", "coreweave-announces-bankruptcy-by",
              "which-ai-companies-default-before-2028")


def fetch_markets(outdir: str, now=None) -> bool:
    """data/markets/<UTC day>.csv: one row per line of each market. A second run on a day adds rows; nothing is overwritten."""
    import csv
    from datetime import datetime, timezone
    now = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%MZ")
    rows, ok = [], True
    for slug in POLYMARKET:
        try:
            ev = json.loads(_get(f"https://gamma-api.polymarket.com/events?slug={slug}", {"User-Agent": "ai-cap-cyc-fragility/1.0"}))
            if not ev:
                raise RuntimeError("no such market any more")
            for m in ev[0]["markets"]:
                yes = dict(zip(json.loads(m["outcomes"]), json.loads(m["outcomePrices"]))).get("Yes")
                rows.append([now, "Polymarket", slug, m["question"], yes, m.get("bestBid"), m.get("bestAsk"), round(float(m.get("volume") or 0))])
        except Exception as e:                       # keep going on one bad market
            ok = False
            print(f"  {slug} FAILED: {e}")
    if rows:
        os.makedirs(os.path.join(outdir, "markets"), exist_ok=True)
        path = os.path.join(outdir, "markets", now[:10] + ".csv")
        new = not os.path.exists(path)
        with open(path, "a", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            if new:
                w.writerow(["read_utc", "venue", "event", "question", "yes", "bid", "ask", "volume_usd"])
            w.writerows(rows)
        for r in rows:
            print(f"  {float(r[4]):5.0%}  {r[3]}  (${r[7]:,} traded)")
        print(f"  -> {path}")
    return ok


# History v2 (R008): orders and profits as they stood on every day, for what a light would have shown at the time
VINTAGES = ("NEWORDER", "CP")


def fetch_vintages(outdir: str, key: str | None = None) -> bool:
    key = key or os.environ.get("FRED_API_KEY")
    if not key:
        print("  skipped: set FRED_API_KEY first")
        return False
    ok = True
    for sid in VINTAGES:
        rows, off = [], 0
        try:
            while True:
                d = json.loads(_get(f"https://api.stlouisfed.org/fred/series/observations?series_id={sid}&api_key={key}&file_type=json"
                                    f"&realtime_start=1776-07-04&realtime_end=9999-12-31&output_type=1&limit=100000&offset={off}", {"User-Agent": "ai-cap-cyc-fragility/1.0"}))
                rows += d["observations"]
                off += 100000
                if off >= d.get("count", len(rows)):
                    break
            path = os.path.join(outdir, f"alfred_vintages_{sid.lower()}.json")
            with open(path, "w") as f:
                json.dump(dict(series=sid, observations=[{k: o[k] for k in ("realtime_start", "realtime_end", "date", "value")} for o in rows]), f)
            print(f"  {sid:13} {len(rows):>6} values over all vintages -> {path}")
        except Exception as e:                       # never print the key
            ok = False
            print(f"  {sid:13} vintages FAILED: {str(e).replace(key, '***')}")
    return ok


def fetch_ebp(outdir: str) -> bool:
    try:
        raw = _get(EBP_URL, {"User-Agent": "ai-cap-cyc-fragility/1.0"})
        if b"ebp" not in raw[:200].lower():
            raise RuntimeError("unexpected file (no 'ebp' column)")
        path = os.path.join(outdir, "hist_ebp.csv")
        with open(path, "wb") as f:
            f.write(raw)
        print(f"  excess bond premium -> {path}")
        return True
    except Exception as e:
        print(f"  excess bond premium FAILED: {e}")
        return False


def fetch_alfred(outdir: str, key: str | None = None) -> bool:
    """First-release values (FRED API output_type=4, 'initial release only') of the history series."""
    key = key or os.environ.get("FRED_API_KEY")
    if not key:
        print("  skipped: set FRED_API_KEY (a free key from fred.stlouisfed.org) in your shell first")
        return False
    ok = True
    for fname, sid in ALFRED.items():
        url = (f"https://api.stlouisfed.org/fred/series/observations?series_id={sid}&api_key={key}&file_type=json"
               f"&realtime_start=1776-07-04&realtime_end=9999-12-31&output_type=4")
        try:
            raw = _get(url, {"User-Agent": "ai-cap-cyc-fragility/1.0"})
            n = len(json.loads(raw).get("observations", []))
            path = os.path.join(outdir, fname)
            with open(path, "wb") as f:
                f.write(raw)
            print(f"  {sid:16} {n:>5} first releases -> {path}")
        except Exception as e:                       # never print the key
            ok = False
            print(f"  {sid:16} FAILED: {str(e).replace(key, '***')}")
    return ok


def _get(url: str, headers: dict, tries: int = 3) -> bytes:
    """GET with a short pause before each SEC request (the SEC asks for under 10 a second) and
    retries with backoff on rate limits and server errors."""
    import time
    import urllib.error
    for k in range(tries):
        if "sec.gov" in url:
            time.sleep(0.15)
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 429, 500, 502, 503) and k < tries - 1:
                time.sleep(2 ** (k + 1))
                continue
            raise RuntimeError(f"HTTP {e.code} for {url}") from None


def fetch_sec(outdir: str, contact: str | None) -> bool:
    if not contact:
        print("  skipped: pass --sec-contact \"Your Name you@example.com\"")
        return False
    ok = True
    for fname, url in SEC_FILES.items():
        try:
            raw = _get(url, {"User-Agent": contact, "Accept-Encoding": "identity"})
            d = json.loads(raw)
            n = (len(d["units"].get("USD", [])) if "units" in d else
                 sum(len(ns) for ns in d.get("facts", {}).values()))
            path = os.path.join(outdir, fname)
            with open(path, "wb") as f:
                f.write(raw)
            label = "facts" if "units" in d else "tags"
            print(f"  {fname:26} {n:>5} {label} -> {path}")
        except Exception as e:
            ok = False
            print(f"  {fname:26} FAILED: {e}")
    return ok


# Full filing text (the written notes say who the stakes and guarantees are in,
# and how concentrated customers are -- none of which is in the company-facts data).
FILING_CIKS = {"nvda": "0001045810", "crwv": "0001769628", "orcl": "0001341439",
               # the rest of the five: lease and purchase-obligation notes for the census (R005 v2)
               "msft": "0000789019", "googl": "0001652044", "amzn": "0001018724", "meta": "0001326801",
               "spcx": "0001181412"}


def ciks_for(ticker_map: dict, tickers) -> dict:
    """SEC's company_tickers.json -> {ticker: 10-digit CIK}. A ticker not listed is left out."""
    by = {v["ticker"].upper(): str(v["cik_str"]).zfill(10) for v in ticker_map.values()}
    return {t: by[t.upper()] for t in tickers if t.upper() in by}


def fetch_bdc(outdir: str, contact: str | None) -> bool:
    """Company facts for the BDC candidates, found by ticker in SEC's own ticker map."""
    if not contact:
        print("  skipped: needs --sec-contact")
        return False
    hdr = {"User-Agent": contact, "Accept-Encoding": "identity"}
    try:
        ciks = ciks_for(json.loads(_get("https://www.sec.gov/files/company_tickers.json", hdr)), BDC_TICKERS)
    except Exception as e:
        print(f"  ticker map unavailable ({e}); using the checked fallback CIKs")
        ciks = {}
    ok = True
    for t in BDC_TICKERS:
        try:
            cik = ciks.get(t) or BDC_CIKS[t][0]
            raw = _get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json", hdr)
            name = json.loads(raw).get("entityName", "?")
            if BDC_CIKS[t][1] not in name.lower():
                raise RuntimeError(f"CIK {cik} belongs to {name!r}, not {t}; not saved")
            path = os.path.join(outdir, f"bdc_{t.lower()}_companyfacts.json")
            with open(path, "wb") as f:
                f.write(raw)
            print(f"  {t:5} {name[:40]:40} -> {path}")
        except Exception as e:
            ok = False
            print(f"  {t:5} FAILED: {e}")
    return ok


# candidates for the financing census under rule (b) (reported/census_nodes.csv): downloaded so their
# principal-business line can be quoted from the filing before any of their numbers is computed
CENSUS_TICKERS = ["APLD", "EQIX", "DLR", "CORZ", "IREN", "CIFR", "WULF", "NBIS"]
# fallback if www.sec.gov's ticker map can't be read (it is refused on some networks while data.sec.gov
# works); each CIK is checked against the filer's name before anything is saved
CENSUS_CIKS = {"APLD": ("0001144879", "applied digital"), "EQIX": ("0001101239", "equinix"),
               "DLR": ("0001297996", "digital realty"), "CORZ": ("0001839341", "core scientific"),
               "IREN": ("0001878848", "iren"), "CIFR": ("0001819989", "cipher"),
               "WULF": ("0001083301", "terawulf"), "NBIS": ("0001513845", "nebius")}


def fetch_census(outdir: str, contact: str | None) -> bool:
    """Company facts, filing list and latest annual and quarterly report text for each census candidate."""
    if not contact:
        print("  skipped: needs --sec-contact")
        return False
    hdr = {"User-Agent": contact, "Accept-Encoding": "identity"}
    try:
        ciks = ciks_for(json.loads(_get("https://www.sec.gov/files/company_tickers.json", hdr)), CENSUS_TICKERS)
    except Exception as e:
        print(f"  ticker map unavailable ({e}); using the checked fallback CIKs")
        ciks = {}
    ok = True
    fdir = os.path.join(outdir, "filings")
    os.makedirs(fdir, exist_ok=True)
    for t in CENSUS_TICKERS:
        try:
            cik, co = ciks.get(t) or CENSUS_CIKS[t][0], t.lower()
            raw = _get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json", hdr)
            name = json.loads(raw).get("entityName", "?")
            if t not in ciks and CENSUS_CIKS[t][1] not in name.lower():
                raise RuntimeError(f"fallback CIK {cik} belongs to {name!r}, not {t}; not saved")
            with open(os.path.join(outdir, f"census_{co}_companyfacts.json"), "wb") as f:
                f.write(raw)
            sub_raw = _get(f"https://data.sec.gov/submissions/CIK{cik}.json", hdr)
            with open(os.path.join(fdir, f"{co}_submissions.json"), "wb") as f:
                f.write(sub_raw)
            got = []
            for form, date, acc, doc in pick_filings(json.loads(sub_raw), forms=("10-K", "10-Q", "20-F", "40-F")):
                body = _get(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}/{doc}", hdr)
                with open(os.path.join(fdir, f"{co}_{form}_{date}.htm"), "wb") as f:
                    f.write(body)
                got.append(f"{form} {date}")
            print(f"  {t:5} {name[:36]:36} facts + {', '.join(got) or 'no 10-K/10-Q/20-F text'}")
        except Exception as e:
            ok = False
            print(f"  {t:5} FAILED: {e}")
    return ok


def fetch_french(outdir: str) -> bool:
    d = os.path.join(outdir, "french")
    os.makedirs(d, exist_ok=True)
    ok = True
    for fname, remote in FRENCH_FILES.items():
        try:
            raw = _get(FRENCH + remote, {"User-Agent": "ai-cap-cyc-fragility/1.0"})
            if not raw.startswith(b"PK"):
                raise RuntimeError("not a zip file")
            with open(os.path.join(d, fname), "wb") as f:
                f.write(raw)
            print(f"  {remote:40} {len(raw)/1e6:5.1f} MB -> {d}/{fname}")
        except Exception as e:
            ok = False
            print(f"  {remote:40} FAILED: {e}")
    return ok


def pick_filings(submissions: dict, forms=("10-Q", "10-K")) -> list:
    """Latest filing of each form from an SEC submissions JSON:
    [(form, filing_date, accession_number, primary_document)]."""
    r = submissions["filings"]["recent"]
    out, seen = [], set()
    for form, date, acc, doc in zip(r["form"], r["filingDate"], r["accessionNumber"],
                                    r["primaryDocument"]):
        if form in forms and form not in seen and doc:
            seen.add(form)
            out.append((form, date, acc, doc))
    return out


def fetch_filings(outdir: str, contact: str | None) -> bool:
    if not contact:
        print("  skipped: needs --sec-contact")
        return False
    ok = True
    fdir = os.path.join(outdir, "filings")
    os.makedirs(fdir, exist_ok=True)
    hdr = {"User-Agent": contact, "Accept-Encoding": "identity"}
    for co, cik in FILING_CIKS.items():
        try:
            raw_sub = _get(f"https://data.sec.gov/submissions/CIK{cik}.json", hdr)
            with open(os.path.join(fdir, f"{co}_submissions.json"), "wb") as f:
                f.write(raw_sub)
            sub = json.loads(raw_sub)
            for form, date, acc, doc in pick_filings(sub):
                url = (f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/"
                       f"{acc.replace('-', '')}/{doc}")
                raw = _get(url, hdr)
                path = os.path.join(fdir, f"{co}_{form}_{date}.htm")
                with open(path, "wb") as f:
                    f.write(raw)
                print(f"  {co.upper():5} {form:5} filed {date}  {len(raw)/1e6:5.1f} MB -> {path}")
        except Exception as e:
            ok = False
            print(f"  {co.upper():5} FAILED: {e}")
    return ok


def fred_csv(sid: str, key: str | None) -> bytes:
    """One series as FRED's own CSV (observation_date, <ID>; blank = missing). With a key it uses the official API: FRED's web page
    stopped answering scripts in December 2026. Without one it tries the web page."""
    ua = {"User-Agent": "ai-cap-cyc-fragility/1.0"}
    if not key:
        return _get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", ua)
    raw = _get(f"https://api.stlouisfed.org/fred/series/observations?series_id={sid}&api_key={key}&file_type=json", ua)
    obs = json.loads(raw)["observations"]
    if not obs:
        raise RuntimeError("no observations")
    return (f"observation_date,{sid}\n" + "".join(f"{o['date']},{'' if o['value'] == '.' else o['value']}\n" for o in obs)).encode()


def fetch_fred(outdir: str, key: str | None = None) -> bool:
    key = key or os.environ.get("FRED_API_KEY")
    if not key:
        print("  no FRED_API_KEY in this shell: trying FRED's web page, which has stopped answering scripts. A key is free")
    ok, misses = True, 0
    for fname, sid in FRED.items():
        if misses == 3:
            print("  FRED isn't answering: stopped after three failures in a row")
            return False
        try:
            raw = fred_csv(sid, key)
            misses = 0
            if key and sid in FRED_TITLE:
                meta = json.loads(_get(f"https://api.stlouisfed.org/fred/series?series_id={sid}&api_key={key}&file_type=json",
                                       {"User-Agent": "ai-cap-cyc-fragility/1.0"}))["seriess"][0]
                wrong = title_problem(sid, meta["title"])
                if wrong:
                    print(f"  {sid:13} WRONG SERIES: {wrong}")
                    ok = False
                    continue
            path = os.path.join(outdir, fname)
            with open(path, "wb") as f:
                f.write(raw)
            rows = raw.count(b"\n") - 1          # no backslash inside f-string: py<3.12
            print(f"  {sid:13} {rows:>6} rows -> {path}")
        except Exception as e:                       # never print the key
            ok, misses = False, misses + 1
            print(f"  {sid:13} FAILED: {str(e).replace(key, '***') if key else e}")
    return ok


def fetch_booms(outdir: str, contact: str | None, key: str | None = None) -> bool:
    """data/booms/: every US filer's yearly capital spending (SEC frames) and every type of private nonresidential investment in FRED's GDP release, for src/booms.py part 2 (X068).
    Nothing is picked by hand: the SEC files are whole years, and the FRED series are chosen by title with booms.is_type. A list with checksums goes to data_manifests/."""
    import csv
    import hashlib
    from datetime import date
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import booms
    key = key or os.environ.get("FRED_API_KEY")
    if not contact:
        print("  needs a name and email for the SEC: run it in a terminal and it will ask")
        return False
    folder, ok, saved, hide = os.path.join(outdir, "booms"), True, [], (lambda e: str(e).replace(key, "***") if key else str(e))
    os.makedirs(os.path.join(folder, "types"), exist_ok=True)

    def keep(name: str, raw: bytes) -> None:
        with open(os.path.join(folder, name), "wb") as f:
            f.write(raw)
        saved.append((name, len(raw), hashlib.sha256(raw).hexdigest()))
    for tag in booms.TAGS:
        for y in booms.YEARS:
            try:
                raw = _get(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{tag}/USD/CY{y}.json", {"User-Agent": contact, "Accept-Encoding": "identity"})
                n = len(json.loads(raw)["data"]); keep(f"{tag}_CY{y}.json", raw)
                print(f"  {tag[:34]:34} {y} {n:>6} companies")
            except Exception as e:
                ok = False
                print(f"  {tag[:34]:34} {y} FAILED: {hide(e)}")
    if not key:                                      # the SEC files don't need it (29 Dec 2026: a missing key used to stop the whole run without a file)
        print("  FRED part skipped: no FRED_API_KEY in this shell. The government series already saved stay as they are.")
    else:
        try:
            found, offset = [], 0
            while True:
                page = json.loads(_get(f"https://api.stlouisfed.org/fred/release/series?release_id=53&limit=1000&offset={offset}&api_key={key}&file_type=json", {"User-Agent": "ai-cap-cyc-fragility/1.0"}))
                found += page["seriess"]; offset += 1000
                if offset >= page["count"] or not page["seriess"]:
                    break
            fits = [x for x in found if x["frequency_short"] == "Q" and x["units"] == "Billions of Dollars" and x["seasonal_adjustment_short"] == "SAAR" and booms.is_type(x["title"])]
            lowest = set(booms.lowest_level([x["title"] for x in fits])); rows, used = [], set()
            for x in fits:                               # every one is saved, so the choice can be corrected without a new download (audit A064)
                kept = x["title"] in lowest and x["title"] not in used; used.add(x["title"])
                keep(os.path.join("types", f"{x['id']}.csv"), fred_csv(x["id"], key))
                rows.append((x["id"], x["title"], kept))
            with open(os.path.join(folder, "types.csv"), "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows([("id", "title", "kept"), *rows])
            print(f"  FRED: {len(found)} series in the GDP release, {len(fits)} are types of nonresidential investment, {sum(r[2] for r in rows)} kept (lowest level)")
            for _, t, k in rows:
                print(f"    {'kept   ' if k else 'dropped'} {t}")
            ok = ok and any(r[2] for r in rows)
        except Exception as e:                           # never print the key
            ok = False
            print(f"  FRED FAILED: {hide(e)}")
    os.makedirs("data_manifests", exist_ok=True)
    path = os.path.join("data_manifests", f"booms_{date.today():%Y%m%d}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump([dict(file=n, bytes=b, sha256=h) for n, b, h in saved], f, indent=1)
    print(f"  {len(saved)} files; list and checksums in {path}")
    return ok


def sec_contact(given: str | None, ask=input, tty: bool | None = None) -> str | None:
    """A name and email the SEC will accept. Asks for it when none is given, or when it holds no email address or a character that can't be sent (28 Dec 2026: a pasted placeholder
    made every SEC download fail)."""
    ok = lambda c: bool(c) and c.isascii() and re.search(r"[^\s@]+@[^\s@]+\.[^\s@]+", c) is not None
    if ok(given):
        return given
    if given:
        print("  That SEC contact has no email address in it, so the SEC would refuse it.")
    if sys.stdin.isatty() if tty is None else tty:
        for _ in range(3):
            c = ask("  Your name and email, for the SEC only (example: Jane Doe jane@example.com): ").strip()
            if ok(c):
                return c
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--sec-contact", default=os.environ.get("SEC_USER_AGENT"),
                    help='name and email for the SEC, e.g. "Jane Doe jane@example.com"')
    ap.add_argument("--outdir", default="data")
    ap.add_argument("--no-snapshot", action="store_true",
                    help="skip freezing a dated copy of data/ afterwards (src/snapshot.py)")
    ap.add_argument("--only", choices=["options", "macro", "markets", "booms", "sec"],
                    help="options: just the option chains, fast, for the snapshot before an event (R018); macro: just FRED and its first releases, then a snapshot; markets: just prediction-market prices; booms: every filer's yearly capital spending and every type of US investment, once, for src/booms.py; sec: just the company figures and filings, then a snapshot")
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    if a.only == "options":
        print("Option chains only (Yahoo Finance), for the market-implied baselines:")
        return 0 if fetch_options(a.outdir) else 1

    if a.only == "markets":
        print("Prediction markets:")
        return 0 if fetch_markets(a.outdir) else 1
    if a.only in (None, "booms", "sec"):
        a.sec_contact = sec_contact(a.sec_contact)
    if a.only == "booms":
        print("Spending booms (SEC frames, FRED GDP release):")
        return 0 if fetch_booms(a.outdir, a.sec_contact) else 1
    if a.only == "macro":
        print("Macro (FRED) only:")
        good = fetch_fred(a.outdir)
        first = fetch_alfred(a.outdir) & fetch_vintages(a.outdir)
        if good and not a.no_snapshot:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import snapshot
            label = snapshot.make(note="fetch_data.py --only macro" + ("" if first else " (failed: ALFRED first releases)"), data_dir=a.outdir)
            print(f"Data snapshot {label} saved")
        return 0 if good else 1

    steps = [("prices", "Prices (Yahoo Finance via yfinance):", lambda: fetch_prices(a.outdir)),
             ("SEC company facts", "Fundamentals (SEC EDGAR):", lambda: fetch_sec(a.outdir, a.sec_contact)),
             ("SEC filing text", "Filing text (SEC EDGAR, latest 10-Q and 10-K) and filing lists:",
              lambda: fetch_filings(a.outdir, a.sec_contact)),
             ("BDC facts", "Private credit: BDC company facts (SEC EDGAR):", lambda: fetch_bdc(a.outdir, a.sec_contact)),
             ("census candidates", "Financing census candidates: facts and filing text (SEC EDGAR):",
              lambda: fetch_census(a.outdir, a.sec_contact)),
             ("French portfolios", "Industry portfolios (Ken French data library):", lambda: fetch_french(a.outdir)),
             ("EBP", "History v2 inputs: excess bond premium (Federal Reserve), first releases (FRED API):",
              lambda: fetch_ebp(a.outdir)),
             ("ALFRED first releases", None, lambda: fetch_alfred(a.outdir) & fetch_vintages(a.outdir)),
             ("FRED macro", "Macro (FRED):", lambda: fetch_fred(a.outdir)),
             ("option chains", "Option chains (Yahoo Finance; R018's market-implied baselines):",
              lambda: fetch_options(a.outdir)),
             ("prediction markets", "Prediction markets (Polymarket):", lambda: fetch_markets(a.outdir))]
    if a.only == "sec":
        if not a.sec_contact:
            print("  needs a name and email for the SEC: run it in a terminal and it will ask")
            return 1
        steps = [x for x in steps if x[0] in ("SEC company facts", "SEC filing text", "BDC facts", "census candidates")]
    ok = {}
    for name, title, fn in steps:
        if title:
            print(title)
        try:
            ok[name] = bool(fn())
        except Exception as e:                       # one step's crash never stops the others
            ok[name] = False
            print(f"  {name} CRASHED: {e}")
    failed = [n for n, v in ok.items() if not v]
    print("\nDone." if not failed else f"\nFinished. These steps had failures (see above): {', '.join(failed)}")
    if not a.no_snapshot:
        # freeze what was just downloaded, so results can name and reproduce their data
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import snapshot
        note = "fetch_data.py " + ("--only sec" if a.only else "run") + (f" (failed: {', '.join(failed)})" if failed else "")
        label = snapshot.make(note=note, data_dir=a.outdir)
        print(f"Data snapshot {label} saved (data/snapshots/{label}/, manifest in data_manifests/). "
              f"Cite it in results; commit data_manifests/ with your next push.")
    return 0 if ok.get("prices", not failed) else 1


if __name__ == "__main__":
    sys.exit(main())
