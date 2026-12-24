"""
blocks.py -- the watch list's lights grouped into the 17 blocks of the January update (R009), and
each block's state read mechanically from the watch list's own outputs.

The map is forecasts/block_map.csv (DECISIONS 2026-12-14). Rules:
  - Every registered light sits in exactly one block. X5 is information only and sits in none. T6 is
    split by leg: T6a (CoreWeave 5-year CDS above 1,500bp) goes to neocloud credit, T6b (US high-yield
    spread above 5.0%) to broad credit. The registered rule is unchanged.
  - Within a block, stress takes precedence over easing.
  - A block none of whose lights has a reading is "no_reading" and contributes 1 : 1 : 1.
  - Starting states. When the likelihood tables are stamped, every block's state is recorded
    (`python src/blocks.py start`). The tables are conditional on it, so a state that existed before
    stamping is not counted as fresh evidence, for easing and stress alike. A block that starts in
    stress has one more state, "stress_more": more of its lights in stress than at the start.
  - Only readings after the start count (R009 rule 8). Each light's latest reading (the watch list's
    "latest" text) is recorded with the starting states. A block none of whose lights has a different
    latest reading at the update is "no_reading" and contributes 1 : 1 : 1.
  - Rule 8 on dates (DECISIONS 2026-12-19, B14). For the lights read from market prices (MARKET_DATED),
    the date in the reading is the day the price was public, so a reading dated before the start's UTC
    day was knowable before sealing and counts as no_reading, whatever its text. For lights read from
    filings and releases the date is the period described, which is public later, so the date test does
    not apply to them (T5's 30 Nov quarter was published after the start); the text test above does.

    python src/blocks.py          # current block states -> results/block_states.csv
    python src/blocks.py start    # record the starting states -> forecasts/block_start_<UTC time>.csv
"""
from __future__ import annotations
import csv
import glob
import os
import re
import sys
from datetime import datetime, timezone

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import watchlist as w   # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join("forecasts", "block_map.csv")
STRESS_WORDS = {"TRIPPED", "STRESS", "stress"}
EASING_WORDS = {"easing"}
NO_READING = {"waiting for data", "n/a", "", "stale", "not disclosed"}   # R028: stale counts as no_reading
# lights whose reading is a market price (or a ratio of prices) on the date it shows
# T8 joins them: a funding round is dated by the day it became public, so OpenAI's November round, entered
# late (22 Dec), was knowable before sealing and is not new evidence (DECISIONS 2026-12-22)
MARKET_DATED = {"M1", "M2", "T6a", "T6b", "Y3", "Y5", "T8"}
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
# lights registered after the likelihood tables were sealed: in no block until the update after 7 February 2027
NOT_YET_IN_A_BLOCK = {"Y9", "Y10", "Y11"}


def predates(latest: str, start_day: str) -> bool:
    """True if the reading's text carries a date and its latest date is before start_day (YYYY-MM-DD)."""
    d = DATE.findall(str(latest))
    return bool(d) and max(d) < start_day


def read_map(root: str = ROOT) -> list:
    with open(os.path.join(root, MAP), newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["light_list"] = r["lights"].split(";")
        r["state_list"] = r["states"].split(";")
    return rows


def light_states(root: str = ROOT, with_latest: bool = False) -> dict:
    """code -> 'stress' | 'easing' | 'neither' | 'no_reading', from results/watchlist_*.csv, with
    T6 split into its two legs from the reported readings. With with_latest, code -> (state, latest)."""
    out, latest = {}, {}
    for name in ("watchlist_status.csv", "watchlist_easing.csv", "watchlist_structure.csv"):
        p = os.path.join(root, "results", name)
        if not os.path.exists(p):
            continue
        for _, r in pd.read_csv(p).iterrows():
            s = str(r.status) if r.status == r.status else ""
            out[r.code] = ("stress" if s in STRESS_WORDS else "easing" if s in EASING_WORDS
                           else "no_reading" if s in NO_READING else "neither")
            latest[r.code] = str(r.latest)
    rd = os.path.join(root, "reported", "watchlist_readings.csv")
    if os.path.exists(rd):
        r = w.refresh_filed(w.load_csv(rd))
        cds, hy = w.series(r, "crwv_cds_5y_bp"), w.series(r, "us_high_yield_spread_pct")
        out["T6a"] = ("stress" if cds.iloc[-1] > w.CDS_CEILING else "neither") if len(cds) else "no_reading"
        out["T6b"] = ("stress" if hy.iloc[-1] > w.HY_CEILING else "neither") if len(hy) else "no_reading"
        try:                                     # R028: a leg whose input is stale counts as no_reading
            import staleness
            _, legs, _ = staleness.run(root)
            for leg in ("T6a", "T6b"):
                if legs.get(leg, ("", "ok"))[1] != "ok":
                    out[leg] = "no_reading"
        except Exception:
            pass
        latest["T6a"] = f"{cds.iloc[-1]} ({cds.index[-1]})" if len(cds) else ""
        latest["T6b"] = f"{hy.iloc[-1]} ({hy.index[-1]})" if len(hy) else ""
    return {k: (v, latest.get(k, "")) for k, v in out.items()} if with_latest else out


# Blocks that give no reading by ruling, whatever their lights say. B8 (H1 to H4): none passes q 0.10 once the null test is corrected
# (audit A038, research X058; agreed 23 Dec 2026, before the 7 February update).
RULED_OUT = {"B8"}


def block_state(block: dict, lights: dict) -> tuple:
    """(state, number of lights in stress) for one block."""
    codes = block["light_list"]
    st = {c: lights.get(c, "no_reading") for c in codes}
    n_stress = sum(v == "stress" for v in st.values())
    if block["block"] in RULED_OUT:
        return "no_reading", n_stress
    if all(v == "no_reading" for v in st.values()):
        return "no_reading", 0
    b = block["block"]
    if b == "B8":
        return ("on_2plus" if n_stress >= 2 else f"on_{n_stress}"), n_stress
    if n_stress:
        return "stress", n_stress
    if b == "B3":
        easing = st.get("X2") == "easing" and st.get("T4") != "stress"
    elif b == "B5":
        easing = st.get("X3") == "easing" and st.get("X4") in ("easing", "no_reading")
    else:
        easing = any(v == "easing" for v in st.values())
    return ("easing" if easing and "easing" in block["state_list"] else "neither"), 0


def block_states(root: str = ROOT, start: dict | None = None, start_latest: dict | None = None,
                 start_day: str | None = None) -> pd.DataFrame:
    """Every block's state. With starting states given, a block that started in stress and now has
    more lights in stress reads "stress_more". With the start's latest readings given, a block none of
    whose lights has a new reading reads "no_reading". With the start's UTC day given, a market-dated
    light whose reading is dated before it reads no_reading and is not a new reading."""
    both = light_states(root, with_latest=True)
    lights = {k: v[0] for k, v in both.items()}
    stale = stale_lights(root)
    predated = {c for c in MARKET_DATED if c in both and predates(both[c][1], start_day)} if start_day else set()
    for c in predated:
        lights[c] = "no_reading"
    rows = []
    for b in read_map(root):
        s, n = block_state(b, lights)
        if start_latest is not None and all(c in predated or both.get(c, ("", ""))[1] == start_latest.get(c, "")
                                            for c in b["light_list"]):
            s, n = "no_reading", 0
        elif start and b["block"] in start:
            s0, n0 = start[b["block"]]
            if s0 == "stress" and s == "stress" and n > n0:
                s = "stress_more"
        rows.append(dict(block=b["block"], name=b["name"], state=s, n_stress=n,
                         lights="; ".join(f"{c} {lights.get(c, 'no_reading')}" for c in b["light_list"]),
                         stale_lights="; ".join(c for c in b["light_list"] if stale.get(c))))
    return pd.DataFrame(rows)


def stale_lights(root: str = ROOT) -> dict:
    """code -> True for lights the watch list marks stale or not disclosed (R028), with T6's legs."""
    out = {}
    for name in ("watchlist_status.csv", "watchlist_easing.csv", "watchlist_structure.csv"):
        p = os.path.join(root, "results", name)
        if os.path.exists(p):
            for _, r in pd.read_csv(p).iterrows():
                out[r.code] = str(r.status) in ("stale", "not disclosed")
    try:
        import staleness
        _, legs, _ = staleness.run(root)
        for leg in ("T6a", "T6b"):
            out[leg] = legs.get(leg, ("", "ok"))[1] != "ok"
    except Exception:
        pass
    return out


def latest_start(root: str = ROOT) -> dict | None:
    files = sorted(f for f in glob.glob(os.path.join(root, "forecasts", "block_start_*.csv")) if "_lights" not in f)
    if not files:
        return None
    d = pd.read_csv(files[-1])
    return {r.block: (r.state, int(r.n_stress)) for r in d.itertuples()}


def latest_start_day(root: str = ROOT) -> str | None:
    """The UTC day (YYYY-MM-DD) of the latest recorded start, from its file name."""
    files = sorted(f for f in glob.glob(os.path.join(root, "forecasts", "block_start_*.csv")) if "_lights" not in f)
    if not files:
        return None
    t = os.path.basename(files[-1])[len("block_start_"):][:8]
    return f"{t[:4]}-{t[4:6]}-{t[6:8]}"


def latest_start_lights(root: str = ROOT) -> dict | None:
    files = sorted(glob.glob(os.path.join(root, "forecasts", "block_start_*_lights.csv")))
    if not files:
        return None
    d = pd.read_csv(files[-1], keep_default_na=False)
    return dict(zip(d.code, d.latest.astype(str)))


def write_start_lights(path: str, root: str = ROOT) -> None:
    both = light_states(root, with_latest=True)
    pd.DataFrame([dict(code=k, state=v[0], latest=v[1]) for k, v in sorted(both.items())]).to_csv(path, index=False)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "show"
    B = block_states(ROOT, latest_start(ROOT), latest_start_lights(ROOT), latest_start_day(ROOT))
    pd.set_option("display.width", 220); pd.set_option("display.max_colwidth", 120)
    print(B.to_string(index=False))
    if cmd == "start":
        t = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        p = os.path.join(ROOT, "forecasts", f"block_start_{t}.csv")
        block_states(ROOT).to_csv(p, index=False)
        write_start_lights(p.replace(".csv", "_lights.csv"))
        print(f"wrote {p} and its _lights file: commit them with the stamped table hashes")
    else:
        B.to_csv(os.path.join(ROOT, "results", "block_states.csv"), index=False)
        print("wrote results/block_states.csv")
