"""forecasts.py -- the forecast register: checks and scoring (audit proposal R002).

Registers (one row per stated probability; rows are never edited once committed):
    forecasts/register.csv   written by the research chat (author = research)
    audit/register.csv       written by the audit chat (author = audit); a counter-forecast
                             reuses the other chat's qid
Outcomes (the chat that originated a question never enters its outcome):
    audit/outcomes.csv       entered by the audit chat, for questions the research chat originated
    forecasts/outcomes.csv   entered by the research chat, for questions the audit chat originated

A row is a nowcast if its resolving data was public when it was stated. Nowcasts are scored
separately and never pooled with forecasts. Rules: forecasts/README.md.

    python src/forecasts.py check    # validate registers and outcomes
    python src/forecasts.py score    # Brier and log loss -> results/forecast_scores.csv
    python src/forecasts.py score --out audit/scores.csv   # the audit chat writes only in audit/
"""
import csv
import math
import os
import re
import sys
from datetime import datetime

COLUMNS = ["qid", "author", "stated_at_utc", "probability", "kind", "statement", "resolution_rule",
           "rule_fixed_at_utc", "resolution_source", "resolves_by", "data_public_when_stated",
           "timing_evidence", "origin"]
OUTCOME_COLUMNS = ["qid", "outcome", "resolved_on", "resolver", "evidence"]
REGISTERS = {"research": "forecasts/register.csv", "audit": "audit/register.csv"}
OUTCOMES = {"audit": "audit/outcomes.csv", "research": "forecasts/outcomes.csv"}  # resolver -> file
QID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
TIME = "%Y-%m-%dT%H:%MZ"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# Linked questions (audit acceptance test r002, item 3). Each author's probabilities must cohere:
# JOINT (a, b, both): P(both) <= min(P(a), P(b)) and P(a) + P(b) - P(both) <= 1.
# IMPLIES (a, b): a can only happen if b does, so P(a) <= P(b).
JOINT = [("R001-C", "R001-K", "R001-CK")]
IMPLIES = [("R001-K2", "R001-K")]
GAP_HOURS = 24      # head to head: pairs stated further apart than this are reported separately


def read_csv(path: str) -> list:
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


def check_register(rows: list, author: str) -> list:
    errs, seen = [], set()
    for i, r in enumerate(rows, start=2):
        where = f"{REGISTERS.get(author, author)} line {i} ({r.get('qid')})"
        missing = [c for c in COLUMNS if c not in r]
        if missing:
            errs.append(f"{where}: missing columns {missing}"); continue
        if not QID.match(r["qid"]):
            errs.append(f"{where}: bad qid")
        if r["author"] != author:
            errs.append(f"{where}: author must be {author}")
        if (r["qid"], r["author"]) in seen:
            errs.append(f"{where}: duplicate qid for this author")
        seen.add((r["qid"], r["author"]))
        try:
            p = float(r["probability"])
            if not 0 < p < 1:
                errs.append(f"{where}: probability must be strictly between 0 and 1")
        except ValueError:
            errs.append(f"{where}: probability is not a number")
        if r["kind"] not in ("forecast", "nowcast"):
            errs.append(f"{where}: kind must be forecast or nowcast")
        if r["data_public_when_stated"] not in ("yes", "no"):
            errs.append(f"{where}: data_public_when_stated must be yes or no")
        elif (r["kind"] == "nowcast") != (r["data_public_when_stated"] == "yes"):
            errs.append(f"{where}: a row is a nowcast exactly when its data was public when stated")
        try:
            stated, fixed = (datetime.strptime(r[c], TIME) for c in ("stated_at_utc", "rule_fixed_at_utc"))
            # A rule fixed before (or with) the probability is the ideal order. A rule fixed after it
            # is allowed only with a note of what was known by then, and is flagged when scored.
            if fixed > stated and not r["timing_evidence"]:
                errs.append(f"{where}: rule fixed after the probability, so timing_evidence must say what was known")
            if DATE.match(r["resolves_by"]) and stated.date() >= datetime.strptime(r["resolves_by"], "%Y-%m-%d").date():
                errs.append(f"{where}: stated on or after its resolves_by date")
        except ValueError:
            errs.append(f"{where}: times must look like 2026-12-07T01:54Z")
    return errs


def check_coherence(registers: dict) -> list:
    errs = []
    for author, rows in registers.items():
        p = {r["qid"]: float(r["probability"]) for r in rows}
        for a, b, both in JOINT:
            if all(q in p for q in (a, b, both)):
                if p[both] > min(p[a], p[b]) + 1e-12 or p[a] + p[b] - p[both] > 1 + 1e-12:
                    errs.append(f"{author}: P({both}) = {p[both]} is incoherent with P({a}) = {p[a]}, P({b}) = {p[b]}")
        for a, b in IMPLIES:
            if a in p and b in p and p[a] > p[b] + 1e-12:
                errs.append(f"{author}: P({a}) = {p[a]} exceeds P({b}) = {p[b]}, which it implies")
    return errs


def originators(registers: dict) -> dict:
    """qid -> the author who stated it first (ties go to research)."""
    first = {}
    for author, rows in registers.items():
        for r in rows:
            key = (r["stated_at_utc"], 0 if author == "research" else 1)
            if r["qid"] not in first or key < first[r["qid"]][0]:
                first[r["qid"]] = (key, author)
    return {q: a for q, (_, a) in first.items()}


def check_outcomes(rows: list, resolver: str, origin: dict) -> list:
    errs, seen = [], set()
    for i, r in enumerate(rows, start=2):
        where = f"{OUTCOMES[resolver]} line {i} ({r.get('qid')})"
        if r["qid"] not in origin:
            errs.append(f"{where}: no such question"); continue
        if r["qid"] in seen:
            errs.append(f"{where}: resolved twice")
        seen.add(r["qid"])
        if r["outcome"] not in ("1", "0", "void"):
            errs.append(f"{where}: outcome must be 1, 0 or void")
        if r["resolver"] != resolver:
            errs.append(f"{where}: resolver must be {resolver}")
        if origin[r["qid"]] == resolver:
            errs.append(f"{where}: the chat that originated a question cannot resolve it")
    return errs


def brier(p: float, o: int) -> float:
    return (p - o) ** 2


def log_loss(p: float, o: int) -> float:
    return -math.log(p if o else 1 - p)


def murphy(ps: list, os_: list) -> dict:
    """Murphy (1973) decomposition, grouping by distinct probability:
    mean Brier = reliability - resolution + uncertainty (exact with this grouping)."""
    n, obar = len(ps), sum(os_) / len(os_)
    groups = {}
    for p, o in zip(ps, os_):
        groups.setdefault(p, []).append(o)
    rel = sum(len(g) * (p - sum(g) / len(g)) ** 2 for p, g in groups.items()) / n
    res = sum(len(g) * (sum(g) / len(g) - obar) ** 2 for g in groups.values()) / n
    return {"reliability": rel, "resolution": res, "uncertainty": obar * (1 - obar)}


def load(root: str = ".") -> tuple:
    regs = {a: read_csv(os.path.join(root, p)) for a, p in REGISTERS.items()}
    outs = {a: read_csv(os.path.join(root, p)) for a, p in OUTCOMES.items()}
    return regs, outs


def check(root: str = ".") -> list:
    regs, outs = load(root)
    errs = [e for a, rows in regs.items() for e in check_register(rows, a)]
    errs += check_coherence(regs)
    origin = originators(regs)
    errs += [e for a, rows in outs.items() for e in check_outcomes(rows, a, origin)]
    return errs


def score(root: str = ".") -> tuple:
    """(scored rows, summary). Void and unresolved questions are not scored."""
    regs, outs = load(root)
    outcome = {r["qid"]: r for rows in outs.values() for r in rows}
    scored = []
    for author, rows in regs.items():
        for r in rows:
            o = outcome.get(r["qid"])
            if o is None or o["outcome"] == "void":
                continue
            p, y = float(r["probability"]), int(o["outcome"])
            after = datetime.strptime(r["rule_fixed_at_utc"], TIME) > datetime.strptime(r["stated_at_utc"], TIME)
            scored.append(dict(qid=r["qid"], author=author, kind=r["kind"], probability=p, outcome=y,
                               brier=brier(p, y), log_loss=log_loss(p, y), resolved_on=o["resolved_on"],
                               resolver=o["resolver"], rule_fixed_after=after, stated_at_utc=r["stated_at_utc"]))
    summary = []
    for author in REGISTERS:
        for kind in ("forecast", "nowcast"):
            s = [x for x in scored if x["author"] == author and x["kind"] == kind]
            n_open = sum(1 for r in regs[author] if r["kind"] == kind and r["qid"] not in outcome)
            row = dict(author=author, kind=kind, n_scored=len(s), n_open=n_open,
                       n_rule_fixed_after=sum(x["rule_fixed_after"] for x in s),
                       mean_brier=sum(x["brier"] for x in s) / len(s) if s else float("nan"),
                       mean_log_loss=sum(x["log_loss"] for x in s) / len(s) if s else float("nan"))
            if len(s) >= 20:
                row.update(murphy([x["probability"] for x in s], [x["outcome"] for x in s]))
            summary.append(row)
    # head to head: forecasts both chats made on the same question. Pairs stated more than
    # GAP_HOURS apart are reported separately: the later forecaster may have known more.
    both = {}
    for x in scored:
        if x["kind"] == "forecast":
            both.setdefault(x["qid"], {})[x["author"]] = x
    for label, close in (("head-to-head", True), (f"head-to-head, gap > {GAP_HOURS}h", False)):
        pairs = []
        for d in both.values():
            if len(d) == 2:
                t = [datetime.strptime(d[a]["stated_at_utc"], TIME) for a in ("research", "audit")]
                if (abs((t[0] - t[1]).total_seconds()) <= GAP_HOURS * 3600) == close:
                    pairs.append(d)
        if pairs:
            summary.append(dict(author=label, kind="forecast", n_scored=len(pairs), n_open="", n_rule_fixed_after="",
                                mean_brier=f"research {sum(d['research']['brier'] for d in pairs) / len(pairs):.3f}"
                                           f" vs audit {sum(d['audit']['brier'] for d in pairs) / len(pairs):.3f}",
                                mean_log_loss=""))
    return scored, summary


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    out_path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join("results", "forecast_scores.csv")
    errs = check()
    for e in errs:
        print("ERROR:", e)
    if errs:
        sys.exit(1)
    regs, _ = load()
    print(f"registers valid: {', '.join(f'{a} {len(r)} rows' for a, r in regs.items())}")
    if cmd == "score":
        scored, summary = score()
        os.makedirs("results", exist_ok=True)
        os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
        with open(out_path, "w", newline="") as f:
            cols = ["qid", "author", "kind", "probability", "outcome", "brier", "log_loss", "resolved_on", "resolver",
                    "rule_fixed_after", "stated_at_utc"]
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(scored)
        for s in summary:
            extra = "".join(f", {k} {s[k]:.3f}" for k in ("reliability", "resolution", "uncertainty") if k in s)
            mb = s["mean_brier"] if isinstance(s["mean_brier"], str) else f"{s['mean_brier']:.3f}"
            after = f"  (rule fixed after: {s['n_rule_fixed_after']})" if s.get("n_rule_fixed_after") else ""
            print(f"{s['author']:12} {s['kind']:8} scored {s['n_scored']:>3}  open {s['n_open']!s:>3}  "
                  f"mean Brier {mb}{extra}{after}")
        print(f"wrote {out_path}")
