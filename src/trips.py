"""
trips.py -- R024 item 1: every light that trips gets a row in reported/trips.csv with its cause.

Causes: demand, supply, policy, accounting, market or unknown. The chat that records a trip judges the
cause and quotes its source; the other chat checks it within 7 days (checked_by, checked_on), and a
disagreement is written in `disagreement`, never over the original. The January update shows a block whose
change has the cause `policy` twice: as computed, and at 1 : 1 : 1 (lr_update.py, "central,
policy-neutral"). Policy cuts both ways: cancellations can strand capacity (F2), but they don't show that
demand is weak.

    python src/trips.py      # checks the log against results/watchlist_*.csv
"""
from __future__ import annotations
import csv
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join("reported", "trips.csv")
COLUMNS = ["date", "light", "reading", "cause", "quote", "citation", "recorded_by", "recorded_on", "checked_by",
           "checked_on", "disagreement"]
CAUSES = ("demand", "supply", "policy", "accounting", "market", "unknown")
TRIP_WORDS = {"TRIPPED", "STRESS"}


def read(root: str = ROOT) -> list:
    p = os.path.join(root, LOG)
    return list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []


def check(root: str = ROOT) -> list:
    """Problems: a light in stress with no row, a bad cause, a row without quote and citation."""
    rows, errs = read(root), []
    for i, r in enumerate(rows, start=2):
        if list(r) != COLUMNS:
            errs.append(f"{LOG} line {i}: columns must be {COLUMNS}"); break
        if r["cause"] not in CAUSES:
            errs.append(f"{LOG} line {i} ({r['light']}): cause must be one of {CAUSES}")
        if not r["quote"] or not r["citation"]:
            errs.append(f"{LOG} line {i} ({r['light']}): a trip needs a quote and its citation")
        if r["checked_by"] and r["checked_by"] == r["recorded_by"]:
            errs.append(f"{LOG} line {i} ({r['light']}): checked by the chat that recorded it")
    logged = {r["light"] for r in rows}
    for name in ("watchlist_status.csv", "watchlist_easing.csv", "watchlist_structure.csv"):
        p = os.path.join(root, "results", name)
        if os.path.exists(p):
            for _, w in pd.read_csv(p).iterrows():
                s = str(w.get("status_if_current", w.status))
                if s in TRIP_WORDS and w.code not in logged:
                    errs.append(f"{w.code} reads {s} in results/{name} but has no row in {LOG}")
    return errs


def policy_blocks(bmap: list, since: str, root: str = ROOT) -> set:
    """Blocks with a light whose trip, dated on or after `since` (YYYY-MM-DD), has the cause policy."""
    lights = {r["light"] for r in read(root) if r["cause"] == "policy" and r["date"] >= since}
    return {b["block"] for b in bmap if lights & set(b["light_list"])}


if __name__ == "__main__":
    errs = check()
    rows = read()
    print(f"{LOG}: {len(rows)} trips (" + ", ".join(f"{r['light']} {r['cause']}" for r in rows) + ")")
    print("\n".join(errs) if errs else "every light in stress has a logged cause")
    unchecked = [r["light"] for r in rows if not r["checked_by"]]
    if unchecked:
        print("not yet checked by the other chat: " + ", ".join(unchecked))
