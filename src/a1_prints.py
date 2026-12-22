"""
a1_prints.py -- A1's first values, frozen (X038; Astra's AS001).

The A1 rows (forecasts/register.csv) score "each quarter's value as first computed once all its counted
inputs are recorded". This module makes that durable. For each quarter from 2026 Q3 to 2027 Q3 it writes one
file, forecasts/a1_prints/<quarter>.json, once: the headline, all 32 variants, and everything behind them
(revenue rows and map, rental history, lives, capital by class, data snapshot, code revision, file hashes).
An existing file is never overwritten, and src/stamp.py puts every file in the next digest.

A quarter is ready when:
  - both chats' A1 rows are stamped (revenue_adequacy.registered);
  - every counted revenue series has a value for it;
  - all 32 variants are finite, so every node has capital at the quarter and four quarters before;
  - every node that files construction in progress quarterly has it entered for both dates, from the quarter
    it began doing so (QUARTERLY_CIP);
  - data/ matches a committed snapshot; and
  - 2026 Q3, the baseline, is frozen first. Its value is retrospective: its inputs were public before it
    was computed.
These files settle the A1 rows. The rows' resolution_source names results/revenue_adequacy_all.csv, which now
holds the revised history; their rule text ("as first computed") governs (DECISIONS 2026-12-22, audit A020).
A quarter missing at the 31 Dec 2027 deadline can't be computed and breaks a run. If a source later corrects
a frozen input, the file stays: the revised history shows the difference, and `report` prints it.

    python src/a1_prints.py          # readiness, frozen values and A1's state; computes nothing new
Freezing happens in `python src/revenue_adequacy.py run`, which refresh.py calls once the rows are stamped. Make
and stamp a digest straight after: "x" mode stops an overwrite, and the digest is what exposes a deletion.
"""
from __future__ import annotations
import glob
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revenue_adequacy as ra   # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join("forecasts", "a1_prints")
WINDOW = pd.period_range("2026Q3", "2027Q3", freq="Q")
BASELINE = WINDOW[0]
DEADLINE = "2027-12-31"
# first quarter from which each files construction in progress in its 10-Q (Oracle's August 2025 10-Q gives
# none; read in full 22 Dec 2026). Amazon files it yearly and Microsoft never.
QUARTERLY_CIP = {"googl": pd.Period("2024Q4", "Q"), "meta": pd.Period("2024Q4", "Q"), "crwv": pd.Period("2024Q4", "Q"),
                 "orcl": pd.Period("2026Q3", "Q")}
INPUTS = ("ai_revenue.csv", "ai_revenue_map.csv", "gpu_rent_history.csv", "useful_lives.csv", "ppe_classes.csv")


def path_of(q: pd.Period, root: str = ROOT) -> str:
    return os.path.join(root, FOLDER, f"{q}.json")


def prints(root: str = ROOT) -> pd.Series:
    """Frozen headline values by quarter."""
    out = {}
    for p in sorted(glob.glob(os.path.join(root, FOLDER, "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        out[pd.Period(d["quarter"], freq="Q")] = float(d["headline"]["median"])
    s = pd.Series(out, dtype=float)
    s.index = pd.PeriodIndex(s.index, freq="Q")
    return s.sort_index()


def side_reading(root: str = ROOT) -> pd.Series:
    """The same headline with the accounting variants' rates scaled by gross over net in-service PP&E."""
    out = {pd.Period(d["quarter"], freq="Q"): d.get("median_accounting_on_gross", float("nan"))
           for d in (json.load(open(p, encoding="utf-8")) for p in glob.glob(os.path.join(root, FOLDER, "*.json")))}
    s = pd.Series(out, dtype=float)
    s.index = pd.PeriodIndex(s.index, freq="Q")
    return s.sort_index()


def flips(a: pd.Series, b: pd.Series) -> list:
    """Quarters whose change from the quarter before differs in sign between two readings."""
    da, db = (x.reindex(WINDOW).diff() for x in (a, b))
    both = da.notna() & db.notna()
    return [q for q in WINDOW if both[q] and np.sign(da[q]) != np.sign(db[q])]


def not_ready(q: pd.Period, caps: dict, rev_q: pd.Series) -> list:
    """Why quarter q can't be frozen yet, from its inputs alone (nothing is computed)."""
    why = [] if q in rev_q.index else [f"a counted revenue series has no {q} value"]
    for co, c in caps.items():
        for p in (q, q - 4):
            if p not in c.index:
                why.append(f"{ra.LABEL[co]} has no capital for {p}")
            elif co in QUARTERLY_CIP and p >= QUARTERLY_CIP[co] and c.cip_basis[p] != "filed":
                why.append(f"{ra.LABEL[co]}'s construction in progress for {p} is not entered (reported/ppe_classes.csv)")
    return why


def freeze(q: pd.Period, record: dict, root: str = ROOT) -> str:
    """Write one quarter's record. Refuses an incomplete headline, a missing baseline or an existing file."""
    if q not in WINDOW:
        raise ValueError(f"{q} is outside A1's window")
    if not np.isfinite(record["headline"]["median"]) or len(record["variants"]) != len(ra.DESIGN):
        raise ValueError(f"{q}: the headline is incomplete")
    if q != BASELINE and not os.path.exists(path_of(BASELINE, root)):
        raise ValueError(f"freeze the {BASELINE} baseline first")
    p = path_of(q, root)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    text = json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n"
    with open(p, "x", encoding="utf-8") as f:            # "x": an existing first value is never overwritten
        f.write(text)
    return p


def _sha(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _git(*args) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=ROOT).stdout.strip()


def freeze_ready(root: str = ROOT) -> list:
    """Freeze every quarter in the window that is ready and not yet frozen."""
    todo = [q for q in WINDOW if not os.path.exists(path_of(q, root))]
    facts, shares, life, ppe, caps = ra.load_all()
    rmap, rev, hist = ra.read("ai_revenue_map.csv"), ra.read("ai_revenue.csv"), ra.read("gpu_rent_history.csv")
    rev_q = ra.revenue(rev, rmap, "all")
    todo = [q for q in todo if not not_ready(q, caps, rev_q)]
    if not todo:
        return []
    import snapshot
    snap = snapshot.current()
    if not snap:
        raise RuntimeError("data/ matches no committed snapshot (python src/snapshot.py make): nothing frozen")
    d_rent, per = ra.rental_d(hist)
    scale = {co: ra.gross_over_net(co, facts[co], ppe, c.index) for co, c in caps.items()}
    done = []
    for q in todo:
        grid = ra.compute(caps, rev_q[[q]], d_rent, life)
        h = ra.headline(grid).loc[str(q)]
        if not h.complete:
            print(f"{q}: only {h.n_variants} finite variants, not frozen")
            continue
        before = [p for p in prints(root).index if p < q]
        same_d = None
        if before:                                        # how much of the change came from the rental rate alone
            old = json.load(open(path_of(before[-1], root), encoding="utf-8"))["rental_d"]["median"]
            same_d = float(ra.headline(ra.compute(caps, rev_q[[q]], old, life)).loc[str(q), "median"])
        src = [os.path.join(ra.REPORTED, n) for n in INPUTS] + \
              [os.path.join(ROOT, "src", n) for n in ("revenue_adequacy.py", "a1_prints.py", "returns.py", "circular_funding.py")]
        rec = dict(quarter=str(q), frozen_at_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   retrospective=q == BASELINE, headline=dict(median=float(h["median"]), low=float(h.low), high=float(h.high)),
                   median_at_previous_rental_d=same_d,
                   median_accounting_on_gross=float(ra.headline(ra.compute(caps, rev_q[[q]], d_rent, life, accounting_scale=scale)).loc[str(q), "median"]),
                   rental_d=dict(median=d_rent, by_series=per), rental_history=hist.to_dict("records"),
                   revenue_rows=rev[(rev.period == str(q)) & (rev.kind == "actual")].to_dict("records"), revenue_map=rmap.to_dict("records"),
                   lives=life, capital={co: {str(p): {k: (float(v) if isinstance(v, (int, float, np.floating)) else str(v))
                                                       for k, v in c.loc[p].items()} for p in (q - 4, q)} for co, c in caps.items()},
                   variants=[{k: (v.item() if hasattr(v, "item") else v) for k, v in r.items()} for r in grid.to_dict("records")],
                   data_snapshot=snap, code_revision=_git("rev-parse", "HEAD"), uncommitted_changes=bool(_git("status", "--porcelain", "--untracked-files=no", "src", "reported")),
                   sha256={os.path.relpath(os.path.abspath(p), ROOT): _sha(p) for p in src})
        done.append(freeze(q, rec, root))
    if done:
        print("NOW make and stamp a digest (python3 src/stamp.py make, then ots stamp): until then a first value could be deleted unseen")
    return done


def state(s: pd.Series) -> dict:
    """A1 on the frozen values. A missing quarter or a tie breaks a run."""
    ch = s.reindex(WINDOW).diff().iloc[1:]
    hits = lambda m, n: [str(q) for q in ch.index[m.astype(int).rolling(n).sum() == n]]
    return dict(counted_changes=int(ch.notna().sum()), easing=hits(ch > 0, 2), stress=hits(ch < 0, 3))


def report(root: str = ROOT) -> None:
    s = prints(root)
    print("\nA1's frozen first values: " + (", ".join(f"{q} {v:.3f}" for q, v in s.items()) or "none yet"))
    if len(s):
        st = state(s)
        print(f"  changes counted {st['counted_changes']} (void under 3 by {DEADLINE}); easing met at {st['easing'] or '-'}; stress met at {st['stress'] or '-'}")
        info = side_reading(root)
        print("  information only, accounting rates on gross cost (audit A020): " + ", ".join(f"{q} {v:.3f}" for q, v in info.items()))
        for q in flips(s, info):
            print(f"  {q}: the change from the quarter before has a different sign on that reading; A1 keeps the registered one")
        f = os.path.join(root, "results", "revenue_adequacy_all.csv")
        if os.path.exists(f):
            now = ra.headline(pd.read_csv(f))["median"]
            for q, v in s.items():
                if str(q) in now.index and not abs(now[str(q)] / v - 1) < 1e-6:
                    print(f"  {q}: the revised history now gives {now[str(q)]:.3f}; A1 keeps {v:.3f}")


if __name__ == "__main__":
    _, _, _, _, caps = ra.load_all()
    rev_q = ra.revenue(ra.read("ai_revenue.csv"), ra.read("ai_revenue_map.csv"), "all")
    print(f"both chats' A1 rows stamped: {ra.registered()}")
    for q in WINDOW:
        if os.path.exists(path_of(q)):
            print(f"{q}: frozen")
        else:
            why = not_ready(q, caps, rev_q)
            print(f"{q}: " + (f"not ready ({len(why)} missing; first: {why[0]})" if why else "inputs complete"))
    report()
