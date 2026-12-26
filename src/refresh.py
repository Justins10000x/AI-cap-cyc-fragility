"""
refresh.py -- one command after each data download: re-run the analyses on the current data and
show what changed.

    python src/refresh.py          # the analyses that read the downloaded data (a few minutes)
    python src/refresh.py --all    # plus the slow ones: history, returns/contagion/DD multiverse, the v3 tests

Each script runs in its own process, in dependency order. A failure is reported and the rest continue
(filing_notes.py fails loudly when a filing's wording changes, and market_implied.py refuses a stale
option chain, both by design). At the end it prints the failures, the watch list's counts, the forecast
and stamp checks, and which committed results tables changed (git diff --stat results/), so no change
is missed. Each changed table is classed as "noise" (every number within RTOL relative or ATOL absolute of the committed one:
re-downloaded adjusted prices and float rounding move the last digits) or "material", with the columns
that moved. Nothing is committed: review the changes, then commit them with the data snapshot, so the
committed tables always match the committed snapshot.

The history multiverse is not re-run here: it resumes from its cache (results/multiverse/), so new data
would be mixed with old specifications. Re-run it deliberately after moving that cache aside.
"""
from __future__ import annotations
import os
import subprocess
import sys
import io
import time

import numpy as np
import pandas as pd

RTOL = ATOL = 1e-4   # yfinance re-downloads move adjusted prices by ~1e-6; derived columns by up to ~3e-5
# Tables built on dividend-adjusted prices: each dividend re-adjusts past prices by more than the
# tolerance, so a change there may be a re-adjustment, not new information (audit session 10). Labelled.
PRICE_TABLES = ("results/market_", "results/contagion_", "results/multiverse_dd")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FAST = [
    "src/snapshot.py current",
    "src/circular_funding.py",
    "src/filing_notes.py",
    "src/policy_watch.py",
    "src/depreciation.py",
    "src/returns.py",
    "src/revenue_adequacy.py auto",        # R006: checks; freezes A1's ready quarters once its rows are stamped
    "src/expectations.py",                  # R025: what growth prices need, with history
    "src/dupont.py",
    "src/accelerator.py",
    "src/seller_quality.py",
    "src/labs.py",
    "src/rate_stress.py",
    "src/runway.py",
    "src/closed_window.py",                 # X051
    "src/window_forward.py",                # X052
    "src/cushion.py",                       # audit A033
    "src/customer_advances.py",             # audit A061
    "src/who_moves_first.py",               # X055
    "src/history_ipe_check.py",             # X054
    "src/market.py",
    "src/contagion.py",
    "src/census.py",
    "src/hidden_leverage.py",               # R005 v2
    "src/contagion2.py",                    # R021, about 30 seconds
    "src/funders.py",
    "src/base_rates.py",
    "src/market_implied.py",
    "src/event_baselines.py",
    "src/staleness.py",                     # R028: input ages; stale inputs printed below
    "src/watchlist.py",
    "src/trips.py",                         # R024: every light in stress has a logged cause
    "src/blocks.py",
    "src/market_prices.py",                 # A041: recorded prediction-market prices, for our own questions
    "src/forecasts.py score",
    "src/stamp.py verify",
    "src/capex_season.py",
    "src/landlord_yields.py",               # Y10
    "src/dashboard.py",                     # R022: last, so the page reads the tables written above
]
SLOW = [
    "src/history.py",
    "src/history_spell_test.py",            # X058
    "src/history_v2.py",                    # R008, about 2 minutes
    "src/multiverse.py returns contagion dd summary",
    "src/oos_realtime.py",
    "src/nvda_valuation.py",
    "src/run_v3.py",
    "src/window_sensitivity_v3.py",
]


def run(cmd: str) -> tuple:
    t0 = time.time()
    p = subprocess.run([sys.executable] + cmd.split(), capture_output=True, text=True, cwd=ROOT)
    return p.returncode, time.time() - t0, p.stdout, p.stderr


def counts(path: str) -> str:
    try:
        s = pd.read_csv(path).status.value_counts()
    except Exception as e:
        return f"unreadable ({e})"
    return ", ".join(f"{n} {k}" for k, n in s.items())


def compare(old: pd.DataFrame, new: pd.DataFrame, rtol: float = RTOL, atol: float = ATOL) -> dict:
    """What changed between a committed table and its re-run: rows added and removed (matched on the
    first column when it is a unique key, else by position) and the columns whose values moved beyond
    the tolerances in the rows both share."""
    key = old.columns[0] if len(old.columns) else None
    keyed = (key is not None and key in new.columns and old[key].is_unique and new[key].is_unique
             and len(old) != len(new))
    if keyed:
        added = int((~new[key].isin(old[key])).sum())
        removed = int((~old[key].isin(new[key])).sum())
        o = old[old[key].isin(new[key])].set_index(key)
        n = new[new[key].isin(old[key])].set_index(key).reindex(o.index)
    else:
        m = min(len(old), len(new))
        added, removed = max(0, len(new) - m), max(0, len(old) - m)
        o, n = old.iloc[:m].reset_index(drop=True), new.iloc[:m].reset_index(drop=True)
    moved = {}
    for c in o.columns:
        if c not in n.columns:
            moved[c] = "dropped"
            continue
        a, b = o[c], n[c]
        if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
            d = ~np.isclose(a.astype(float), b.astype(float), rtol=rtol, atol=atol, equal_nan=True)
        else:
            d = (a.astype(str) != b.astype(str)).values
        if d.sum():
            moved[c] = int(d.sum())
    for c in n.columns:
        if c not in o.columns:
            moved[c] = "new"
    return {"added": added, "removed": removed, "moved": moved,
            "material": bool(added or removed or moved)}


def changed_tables(root: str = ROOT) -> list:
    names = subprocess.run(["git", "diff", "--name-only", "--", "results/"], capture_output=True, text=True,
                           cwd=root).stdout.split()
    out = []
    for f in names:
        if not f.endswith(".csv") or not os.path.exists(os.path.join(root, f)):
            out.append((f, "deleted or not a table"))
            continue
        try:
            old = pd.read_csv(io.StringIO(subprocess.run(["git", "show", f"HEAD:{f}"], capture_output=True,
                                                         text=True, cwd=root).stdout))
            c = compare(old, pd.read_csv(os.path.join(root, f)))
        except Exception as e:
            out.append((f, f"not compared ({e})"))
            continue
        if not c["material"]:
            out.append((f, "noise only"))
        else:
            cols = ", ".join(f"{k} ({v})" for k, v in list(c["moved"].items())[:6])
            label = " [adjusted prices: a dividend re-adjusts history]" if f.startswith(PRICE_TABLES) else ""
            out.append((f, f"MATERIAL: +{c['added']} rows, -{c['removed']} rows" + (f"; moved: {cols}" if cols else "") + label))
    return out


if __name__ == "__main__":
    if "--diff-only" in sys.argv:
        for f, what in changed_tables():
            print(f"  {f:44} {what}")
        sys.exit(0)
    steps = FAST + (SLOW if "--all" in sys.argv else [])
    failed, outputs = [], {}
    for cmd in steps:
        code, secs, out, err = run(cmd)
        outputs[cmd] = out
        print(f"{'ok' if code == 0 else 'FAILED':6} {secs:6.1f}s  {cmd}", flush=True)
        if code != 0:
            last = (err or out).strip().splitlines()
            failed.append((cmd, last[-1] if last else "(no message)"))
    print("\n=== failures ===" if failed else "\n=== no failures ===")
    for cmd, msg in failed:
        print(f"  {cmd}: {msg}")
    print(f"\n=== data snapshot: {outputs.get('src/snapshot.py current', '').strip()} ===")
    print("\n=== watch list ===")
    for name, f in [("v1-v1.5 lights", "watchlist_status.csv"), ("v1.6 easing", "watchlist_easing.csv"),
                    ("v1.7 credit structure", "watchlist_structure.csv")]:
        print(f"  {name:22} {counts(os.path.join(ROOT, 'results', f))}")
    print("\n=== inputs not current (R028; results/staleness.csv) ===")
    st = [l for l in outputs.get("src/staleness.py", "").splitlines() if l.startswith("  ") or l.startswith("lights not current")]
    print("\n".join(st) if st else "  (staleness.py did not run)")
    print("\n=== forecasts and stamps ===")
    for key in ("src/forecasts.py score", "src/stamp.py verify"):
        print("\n".join(outputs.get(key, "").strip().splitlines()[-6:]))
    print("\n=== results tables changed since the last commit ===")
    for f, what in changed_tables() or [("none", "")]:
        print(f"  {f:44} {what}")
