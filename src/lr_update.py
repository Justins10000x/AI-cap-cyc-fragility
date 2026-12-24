"""
lr_update.py -- the mechanical update of the three futures from the watch list (research's R009;
audit acceptance test audit/r009_lr_update_acceptance.md; block map in forecasts/block_map.csv).

Likelihood tables. One CSV per chat, sealed before the readings: columns block, variant, state, F1, F2,
F3. For each block and variant (low / central / high), each future's column sums to 1 over the
block's states. A block that starts in stress also has the state "stress_more". The tables are
conditional on the starting states recorded at stamping (forecasts/block_start_*.csv).

The update, at each update date t:
    posterior(F) is proportional to prior(F) x the product over blocks of L(state of the block at t | F).
  - It is recomputed from the registered prior every time, never chained, so a state that persists
    counts once.
  - A block with no reading contributes 1 : 1 : 1.
  - Each block's likelihoods are capped so no ratio between two futures exceeds 4 : 1.
  - A block whose largest central ratio is under 1.5 : 1 is reported "uninformative".
  - The update is also run on only the three most informative blocks. Informativeness is the mutual
    information between state and future in the central table, under a flat prior, chosen before
    any reading.
  - Runs: low, central, high, and for each future the corner that picks, block by block, the variant
    most favourable to it.
  - Seen before sealing (DECISIONS 2026-12-18): a block whose state changed between the start and
    a chat's sealing, so that chat saw the change, counts 1 : 1 : 1 in that chat's headline
    posterior. The posterior with the block is reported second, labelled.
  - Half weight (agreed 25 December 2026, before any reading; audit A059, research X065): the central run is shown again with every
    block's evidence at half weight (each capped likelihood to the power 0.5). The update treats the blocks as independent, but one bad
    month moves several at once, so the headline sounds too sure: in rehearsal it says about 90% and is right about 75% of the time.
    The registered headline doesn't change; the two are always shown together.
Posteriors are records, not forecasts (HYPOTHESES.md); only C, K, K2 and E are scored.

    python src/lr_update.py check <tables.csv>                  # validate a table file before sealing
    python src/lr_update.py run <tables.csv> [<more tables>]   # posteriors at the current block states
"""
from __future__ import annotations
import csv
import math
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blocks as bk   # noqa: E402

FUTURES = ("F1", "F2", "F3")
PRIORS = {"research": (0.625, 0.125, 0.25), "audit": (0.62, 0.08, 0.30), "flat": (1 / 3, 1 / 3, 1 / 3)}
VARIANTS = ("low", "central", "high")
CAP = 4.0
UNINFORMATIVE = 1.5
TOP_K = 3
HALF = 0.5                    # weight on every block's evidence in the second line (A059, X065)
CREDIT_BLOCKS = {"B10", "B11", "B12", "B13", "B14", "B15", "B16"}     # Y-type: stress favours F3
FIRST_UPDATE = "2027-02-07T23:59Z"
# blocks each chat saw change state between the start (13 Dec 13:23Z) and its sealing
SEEN_BEFORE_SEALING = {"research": set(), "audit": {"B5"}}   # audit: Oracle's RPO fall (14 Dec), sealed 17 Dec
TOL = 1e-6


def read_tables(path: str) -> dict:
    """{(block, variant): {state: (p1, p2, p3)}}"""
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out.setdefault((r["block"], r["variant"]), {})[r["state"]] = tuple(float(r[k]) for k in FUTURES)
    return out


def check_tables(tables: dict, bmap: list, start: dict | None = None) -> list:
    errs = []
    for b in bmap:
        states = list(b["state_list"]) + (["stress_more"] if start and start.get(b["block"], ("",))[0] == "stress" else [])
        for v in VARIANTS:
            t = tables.get((b["block"], v))
            if t is None:
                errs.append(f"{b['block']} {v}: missing"); continue
            if set(t) != set(states):
                errs.append(f"{b['block']} {v}: states {sorted(t)} should be {sorted(states)}")
                continue
            for i, F in enumerate(FUTURES):
                s = sum(p[i] for p in t.values())
                if abs(s - 1) > TOL:
                    errs.append(f"{b['block']} {v}: P(state | {F}) sums to {s:.4f}, not 1")
            for s, p in t.items():
                if any(x <= 0 for x in p):
                    errs.append(f"{b['block']} {v} {s}: probabilities must be positive")
                if s == "easing" and p[0] < max(p[1], p[2]) - TOL:
                    errs.append(f"{b['block']} {v} easing: must favour F1 (WATCHLIST v1.6 direction)")
                if s in ("stress", "stress_more") and b["block"] != "B9" and p[0] > min(p[1], p[2]) + TOL:
                    errs.append(f"{b['block']} {v} {s}: stress must not favour F1")
                if s in ("stress", "stress_more") and b["block"] in CREDIT_BLOCKS and p[2] < p[1] - TOL:
                    errs.append(f"{b['block']} {v} {s}: credit stress must favour F3 over F2 (WATCHLIST v1.7)")
    known = {b["block"] for b in bmap}
    errs += [f"{k[0]}: not a block in the map" for k in tables if k[0] not in known]
    return errs


def capped(l: tuple) -> tuple:
    m = max(l)
    return tuple(max(x, m / CAP) for x in l)


def likelihood(tables: dict, block: str, variant: str, state: str) -> tuple:
    if state == "no_reading":
        return (1.0, 1.0, 1.0)
    return capped(tables[(block, variant)][state])


def posterior(prior: tuple, likelihoods: list, weight: float = 1.0) -> tuple:
    w = list(prior)
    for l in likelihoods:
        w = [a * b ** weight for a, b in zip(w, l)]
    s = sum(w)
    return tuple(x / s for x in w)


def max_ratio(l: tuple) -> float:
    return max(l) / min(l)


def information(table: dict) -> float:
    """Mutual information (nats) between a block's state and the future, flat prior over futures."""
    mi = 0.0
    for p in table.values():
        ps = sum(p) / 3
        mi += sum(x / 3 * math.log(x / ps) for x in p if x > 0)
    return mi


def top_blocks(tables: dict, k: int = TOP_K) -> list:
    blocks = sorted({b for b, v in tables if v == "central"})
    return sorted(blocks, key=lambda b: -information(tables[(b, "central")]))[:k]


def run(tables: dict, states: dict, prior: tuple, seen: set = frozenset(), policy: set = frozenset()) -> dict:
    """Posteriors for one table set at one set of block states {block: state}. Blocks in `seen`
    count 1 : 1 : 1 in every run except "central, with seen blocks". Blocks in `policy` (a change whose
    logged cause is policy, R024) add "central, policy-neutral": the central run with them at 1 : 1 : 1."""
    full = dict(states)
    states = {b: ("no_reading" if b in seen else s) for b, s in states.items()}
    out = {}
    for v in VARIANTS:
        out[v] = posterior(prior, [likelihood(tables, b, v, s) for b, s in states.items()])
    for i, F in enumerate(FUTURES):
        ls = []
        for b, s in states.items():
            cands = [likelihood(tables, b, v, s) for v in VARIANTS]
            ls.append(max(cands, key=lambda l: l[i] / sum(l)))
        out[f"corner {F}"] = posterior(prior, ls)
    top = top_blocks(tables)
    out["central, top 3 blocks"] = posterior(prior, [likelihood(tables, b, "central", states[b]) for b in top if b in states])
    out["central, half weight"] = posterior(prior, [likelihood(tables, b, "central", s) for b, s in states.items()], HALF)
    out["central, with seen blocks"] = posterior(prior, [likelihood(tables, b, "central", s) for b, s in full.items()])
    out["seen"] = sorted(seen)
    out["policy"] = sorted(policy)
    if policy:
        out["central, policy-neutral"] = posterior(prior, [likelihood(tables, b, "central", "no_reading" if b in policy else s)
                                                           for b, s in states.items()])
    out["top_blocks"] = top
    gap = max(abs(a - b) for a, b in zip(out["central"], out["central, top 3 blocks"]))
    out["lead_with_top3"] = gap > 0.15
    return out


def block_report(tables: dict, states: dict) -> pd.DataFrame:
    rows = []
    for b, s in states.items():
        lc = likelihood(tables, b, "central", s)
        ll, lh = likelihood(tables, b, "low", s), likelihood(tables, b, "high", s)
        rows.append(dict(block=b, state=s, central=":".join(f"{x / min(lc):.2f}" for x in lc),
                         low=":".join(f"{x / min(ll):.2f}" for x in ll), high=":".join(f"{x / min(lh):.2f}" for x in lh),
                         uninformative=max_ratio(lc) < UNINFORMATIVE))
    return pd.DataFrame(rows)


def log_score(tables: dict, state_path: list, future: str, variant: str = "central") -> float:
    """Log score of a table set for the realised future: sum over update dates of
    log P(observed states | future), each update's states [{block: state}, ...] (must-pass item 4)."""
    i = FUTURES.index(future)
    return sum(math.log(tables[(b, variant)][s][i]) for states in state_path for b, s in states.items()
               if s != "no_reading")


if __name__ == "__main__":
    cmd, paths = sys.argv[1], sys.argv[2:]
    bmap, start = bk.read_map(), bk.latest_start()
    if cmd == "check":
        errs = check_tables(read_tables(paths[0]), bmap, start)
        print("\n".join(errs) if errs else f"{paths[0]}: valid for {len(bmap)} blocks")
        sys.exit(1 if errs else 0)
    states = {r.block: r.state for r in bk.block_states(bk.ROOT, start, bk.latest_start_lights(), bk.latest_start_day()).itertuples()}
    import trips
    pol = trips.policy_blocks(bmap, bk.latest_start_day() or "0000")
    for p in paths:
        t = read_tables(p)
        author = "audit" if "audit" in os.path.basename(p) else "research"
        print(f"\n== {p}\n{block_report(t, states).to_string(index=False)}")
        for name, prior in PRIORS.items():
            r = run(t, states, prior, SEEN_BEFORE_SEALING[author], pol)
            print(f"prior {name}: " + "; ".join(f"{k} " + "/".join(f"{x:.2f}" for x in r[k])
                                                for k in (*VARIANTS, "central, half weight", "corner F1", "corner F2", "corner F3", "central, top 3 blocks",
                                                          "central, with seen blocks")))
            if r["policy"]:
                print(f"  central, policy-neutral ({', '.join(r['policy'])} at 1:1:1; R024, causes in reported/trips.csv): "
                      + "/".join(f"{x:.2f}" for x in r["central, policy-neutral"]))
        print(f"top 3 blocks: {r['top_blocks']}" + ("  ** differs from the full update by > 15 points **" if r["lead_with_top3"] else ""))
