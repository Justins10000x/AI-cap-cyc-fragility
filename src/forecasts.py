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

R017 (forecast calendar; audit/r017_r018_acceptance.md), for rows stated from R017_ON:
    forecasts/calendar.csv   one row per scheduled release: expected time (UTC), originating chat, the
                             qids planned and the baseline named for each
    every row carries release_id and deadline_utc: the originator registers at least 24 hours before
    the release, the other chat counter-forecasts by 2 hours before it; anything later fails `check`.
    The originator's row names the question's type and baseline (base rate with its probability,
    market-implied from src/event_baselines.py, or none). `score` adds Brier skill against each
    baseline, results by question type, and progress to 50 resolved forecasts per chat by 30 Apr 2027.

    python src/forecasts.py check    # validate registers and outcomes
    python src/forecasts.py score    # Brier and log loss -> results/forecast_scores.csv
    python src/forecasts.py score --out audit/scores.csv   # the audit chat writes only in audit/

R023 (the blind forecaster, audit/r023_acceptance.md): blind/register.csv (author blind; columns qid,
author, stated_at_utc, probability, sources, notes), copied in by src/import_blind.py. A blind row
counts only if its qid is in a main register and it was stated by the question's deadline (2 hours
before its release; for a question with no release, before its resolves_by date). Only the first
valid row per qid counts. Rejected rows are reported as warnings, never scored. The blind chat never
originates or resolves. `score` adds it to every table and runs the R023 evaluation (item 5).
"""
import csv
import glob
import math
import os
import re
import sys
from datetime import datetime, timedelta, timezone

COLUMNS = ["qid", "author", "stated_at_utc", "probability", "kind", "statement", "resolution_rule",
           "rule_fixed_at_utc", "resolution_source", "resolves_by", "data_public_when_stated",
           "timing_evidence", "origin"]
OUTCOME_COLUMNS = ["qid", "outcome", "resolved_on", "resolver", "evidence"]
REGISTERS = {"research": "forecasts/register.csv", "audit": "audit/register.csv"}
OUTCOMES = {"audit": "audit/outcomes.csv", "research": "forecasts/outcomes.csv"}  # resolver -> file
BLIND = "blind/register.csv"
BLIND_COLUMNS = ["qid", "author", "stated_at_utc", "probability", "sources", "notes"]
AUTHORS = ("research", "audit", "blind")
EVAL_GAP_DAYS, EVAL_MIN_N, EVAL_CI = 7, 30, 0.90   # R023 item 5, fixed before any blind forecast
QID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
TIME = "%Y-%m-%dT%H:%MZ"
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# Linked questions (audit acceptance test r002, item 3). Each author's probabilities must cohere:
# JOINT (a, b, both): P(both) <= min(P(a), P(b)) and P(a) + P(b) - P(both) <= 1.
# IMPLIES (a, b): a can only happen if b does, so P(a) <= P(b).
JOINT = [("R001-C", "R001-K", "R001-CK")]
IMPLIES = [("R001-K2", "R001-K")]
GAP_HOURS = 24      # head to head: pairs stated further apart than this are reported separately

# --- R017: the forecast calendar ---------------------------------------------------------------
CALENDAR = "forecasts/calendar.csv"
CALENDAR_COLUMNS = ["release_id", "release", "expected_utc", "date_basis", "source", "originator",
                    "question_type", "qids", "baselines", "actual_utc", "date_changed_utc", "note"]
R017_COLUMNS = ["release_id", "deadline_utc", "question_type", "baseline", "baseline_probability",
                "baseline_source"]
R017_ON = "2026-12-12T01:00Z"          # rows stated from here on carry the R017 fields
# where two reference classes were computed, the one not registered: skill is reported against both
# (audit ruling, 22 Dec 2026: the reference class is named in experiments/log.csv before it is computed)
OTHER_BASELINES = os.path.join("forecasts", "other_baselines.csv")
MARKET_PRICES = os.path.join("forecasts", "market_prices.csv")     # dated prediction-market prices (src/market_prices.py); baseline_for() picks the one to score against
LEAD_HOURS = {"originator": 24, "counter": 2}
DATE_BASES = ("announced", "schedule", "estimated")
QUESTION_TYPES = ("company", "macro", "market")
BASELINE_TYPES = ("base_rate", "market_implied", "none")
MARKET_IMPLIED = re.compile(r"^market_implied\(([A-Z.]+),(down|abs),(0?\.\d+)\)$")
MID_BAND = (0.25, 0.75)                # R017 item 5: at least one question per release in this band
MIN_MID_SHARE = 1 / 3
TARGET_N, TARGET_DATE = 50, "2027-04-30"   # R017 item 7
CALENDAR_END = "2027-03-31"
EVENT_BASELINES = "results/event_baselines.csv"   # written by src/event_baselines.py (R018)
# The audit chat writes only in audit/ (DECISIONS 2026-12-04), so the qids and baselines of the releases
# it originates, and any date it corrects, live in its own file; read_calendar merges them in.
AUDIT_CALENDAR = "audit/calendar_qids.csv"
BASE_RATE_VALUE = re.compile(r"^base_rate\((0?\.\d+)\)$")   # a base rate with its value, e.g. base_rate(0.571)
# --- Adjustment scoring (DECISIONS 2026-12-20) ---------------------------------------------------
# On a question with a baseline, a forecast is the baseline plus an adjustment. The adjustment is
# scored on its own: its direction, what a 50/50 blend with the baseline would have scored, and the
# weight w on the adjustment that would have minimised Brier (w = 1: as stated; 0: the baseline).
# From ADJ_RULE_ON, each such forecast's notes give the baseline, the adjustment and the reason;
# `check` warns when a chat's notes never mention the qid. The audit's notes join once it adopts this.
ADJ_RULE_ON = "2026-12-20T00:00Z"
ADJ_NONE = 0.005                       # a move smaller than half a point is "none"
NOTES = {"research": ("forecasts/notes_*.md", "PREDICTIONS_*.md")}
ADJUSTMENTS = "results/forecast_adjustments.csv"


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
        if author not in REGISTERS:                    # the blind chat never originates
            continue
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


def _t(s: str) -> datetime:
    return datetime.strptime(s, TIME)


def baseline_kind(b: str) -> str:
    """'market_implied(ORCL,down,0.10)' -> 'market_implied', 'base_rate(0.571)' -> 'base_rate';
    other names unchanged."""
    if MARKET_IMPLIED.match(b):
        return "market_implied"
    return "base_rate" if BASE_RATE_VALUE.match(b) else b


def read_calendar(root: str = ".", errors: list | None = None) -> list:
    """forecasts/calendar.csv, with the audit's qids, baselines and date corrections merged in from
    audit/calendar_qids.csv for the releases the audit originates. Problems with the merge are
    appended to `errors` when a list is given."""
    errors = errors if errors is not None else []
    cal = read_csv(os.path.join(root, CALENDAR))
    by_id = {c["release_id"]: c for c in cal}
    for c in cal:
        c["qids_from"] = CALENDAR
    seen = set()
    for i, a in enumerate(read_csv(os.path.join(root, AUDIT_CALENDAR)), start=2):
        where = f"{AUDIT_CALENDAR} line {i} ({a.get('release_id')})"
        c = by_id.get(a.get("release_id"))
        if c is None:
            errors.append(f"{where}: no such release in {CALENDAR}"); continue
        if a["release_id"] in seen:
            errors.append(f"{where}: release listed twice"); continue
        seen.add(a["release_id"])
        if c.get("originator") != "audit":
            errors.append(f"{where}: the release is originated by the {c.get('originator')} chat"); continue
        if c.get("qids") or c.get("baselines"):
            errors.append(f"{where}: its qids are also in {CALENDAR}; keep them in one file"); continue
        c["qids"], c["baselines"], c["qids_from"] = a.get("qids", ""), a.get("baselines", ""), AUDIT_CALENDAR
        for k in ("expected_utc", "actual_utc", "date_changed_utc"):
            if a.get(k):
                c[k] = a[k]
    for c in cal:
        c["qid_list"] = [q.strip() for q in c.get("qids", "").split(";") if q.strip()]
        c["baseline_list"] = [b.strip() for b in c.get("baselines", "").split(";") if b.strip()]
    return cal


def stamped_rows(root: str = ".") -> set:
    """(qid, author) of every register row in a stamp digest (forecasts/stamps/*.txt). Those rows are
    fixed for good; a row in no digest can still be corrected before it is committed."""
    out = set()
    for d in glob.glob(os.path.join(root, "forecasts", "stamps", "*.txt")):
        for line in open(d, encoding="utf-8"):
            parts = line.split()
            if len(parts) == 5 and parts[0] == "row":
                out.add((parts[3], parts[4]))
    return out


def check_calendar(cal: list) -> list:
    errs, ids, qids = [], set(), {}
    for i, c in enumerate(cal, start=2):
        where = f"{CALENDAR} line {i} ({c.get('release_id')})"
        missing = [k for k in CALENDAR_COLUMNS if k not in c]
        if missing:
            errs.append(f"{where}: missing columns {missing}"); continue
        if not QID.match(c["release_id"]) or c["release_id"] == "none":
            errs.append(f"{where}: bad release_id")
        if c["release_id"] in ids:
            errs.append(f"{where}: duplicate release_id")
        ids.add(c["release_id"])
        for k in ("expected_utc", "actual_utc", "date_changed_utc"):
            if c[k] or k == "expected_utc":
                try:
                    _t(c[k])
                except ValueError:
                    errs.append(f"{where}: {k} must look like 2026-12-14T21:00Z")
        if c["date_basis"] not in DATE_BASES:
            errs.append(f"{where}: date_basis must be one of {DATE_BASES}")
        if c["originator"] not in REGISTERS:
            errs.append(f"{where}: originator must be research or audit")
        if c["question_type"] not in QUESTION_TYPES:
            errs.append(f"{where}: question_type must be one of {QUESTION_TYPES}")
        if len(c["qid_list"]) != len(c["baseline_list"]):
            errs.append(f"{where}: one baseline per qid")
        for b in c["baseline_list"]:
            if baseline_kind(b) not in BASELINE_TYPES:
                errs.append(f"{where}: baseline {b!r} is not base_rate, none or market_implied(TICKER,down|abs,x)")
        for q in c["qid_list"]:
            if q in qids:
                errs.append(f"{where}: {q} is already listed under {qids[q]}")
            qids[q] = c["release_id"]
    return errs


def check_r017(regs: dict, cal: list, now: datetime | None = None, stamped: set | None = None) -> tuple:
    """(errors, warnings) for the R017 rules. Rows stated before R017_ON are exempt.
    The middle-band rule (item 5) is an error while the rows that break it are in no stamp digest, so
    it can be fixed before commit, and a warning once they are stamped (audit session 11)."""
    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    stamped = stamped or set()
    errs, warns = [], []
    origin = originators(regs)
    by_id = {c["release_id"]: c for c in cal}
    listed = {q: c for c in cal for q in c["qid_list"]}
    for author, rows in regs.items():
        for i, r in enumerate(rows, start=2):
            if r.get("stated_at_utc", "") < R017_ON:
                continue
            where = f"{REGISTERS.get(author, author)} line {i} ({r.get('qid')})"
            missing = [k for k in R017_COLUMNS if k not in r]
            if missing:
                errs.append(f"{where}: stated after {R017_ON}, so it needs the R017 columns {missing}"); continue
            q, rel = r["qid"], r["release_id"]
            role = "originator" if origin.get(q) == author else "counter"
            try:
                stated = _t(r["stated_at_utc"])
            except ValueError:
                continue                                  # reported by check_register
            if rel == "none":
                if r["deadline_utc"] != "none":
                    errs.append(f"{where}: a question tied to no release has deadline_utc none")
                if q in listed:
                    errs.append(f"{where}: {q} is listed under release {listed[q]['release_id']}")
            elif rel not in by_id:
                errs.append(f"{where}: release_id {rel!r} is not in {CALENDAR}")
            else:
                c = by_id[rel]
                lead = timedelta(hours=LEAD_HOURS[role])
                if q not in c["qid_list"]:
                    errs.append(f"{where}: add {q} to release {rel}'s qids in {c.get('qids_from', CALENDAR)}")
                if origin.get(q) != c["originator"]:
                    errs.append(f"{where}: release {rel} is originated by the {c['originator']} chat")
                try:
                    deadline = _t(r["deadline_utc"])
                except ValueError:
                    errs.append(f"{where}: deadline_utc must look like 2026-12-16T21:00Z"); continue
                if stated > deadline:
                    errs.append(f"{where}: stated {r['stated_at_utc']}, after its deadline {r['deadline_utc']}")
                allowed = _t(c["expected_utc"]) - lead
                if deadline > allowed:
                    moved = c["date_changed_utc"] and _t(c["date_changed_utc"]) > stated
                    (warns if moved else errs).append(
                        f"{where}: deadline {r['deadline_utc']} is later than the release time minus "
                        f"{LEAD_HOURS[role]}h ({allowed.strftime(TIME)})" + (" (release moved earlier after registration)" if moved else ""))
                if c["actual_utc"] and stated > _t(c["actual_utc"]) - lead:
                    errs.append(f"{where}: stated less than {LEAD_HOURS[role]}h before the actual release")
            if role == "originator":
                if r["question_type"] not in QUESTION_TYPES:
                    errs.append(f"{where}: question_type must be one of {QUESTION_TYPES}")
                b = r["baseline"]
                if b not in BASELINE_TYPES:
                    errs.append(f"{where}: baseline must be one of {BASELINE_TYPES}")
                elif b == "base_rate":
                    try:
                        bp = float(r["baseline_probability"])
                        if not 0 < bp < 1:
                            raise ValueError
                    except ValueError:
                        errs.append(f"{where}: a base-rate baseline needs baseline_probability strictly between 0 and 1")
                    if not r["baseline_source"]:
                        errs.append(f"{where}: a base-rate baseline needs baseline_source (the frequency and its sample)")
                elif b == "market_implied" and not r["baseline_source"]:
                    errs.append(f"{where}: a market-implied baseline needs baseline_source (the R018 spec)")
                if rel in by_id and q in by_id[rel]["qid_list"]:
                    entry = by_id[rel]["baseline_list"][by_id[rel]["qid_list"].index(q)]
                    named = baseline_kind(entry)
                    if named != b:
                        errs.append(f"{where}: baseline {b} differs from the calendar's {named}")
                    m = BASE_RATE_VALUE.match(entry)
                    if m and b == "base_rate" and r["baseline_probability"] and \
                            abs(float(m.group(1)) - float(r["baseline_probability"])) > 1e-9:
                        errs.append(f"{where}: baseline_probability {r['baseline_probability']} differs from the calendar's {entry}")
    in_band = lambda r: MID_BAND[0] <= float(r["probability"]) <= MID_BAND[1]
    # each release: questions exist by its deadline, and one sits in the middle band
    for c in cal:
        try:
            due = _t(c["expected_utc"]) - timedelta(hours=LEAD_HOURS["originator"])
        except (ValueError, KeyError):
            continue
        if c["expected_utc"][:10] > CALENDAR_END or c.get("originator") not in regs:
            continue
        own = [r for r in regs[c["originator"]] if r["qid"] in c["qid_list"]]
        if not own:
            if now >= due:
                warns.append(f"release {c['release_id']}: no questions registered by its deadline (a release is never dropped)")
        elif not any(in_band(r) for r in own):
            msg = f"release {c['release_id']}: no question between 25% and 75% (R017 item 5)"
            if any((r["qid"], c["originator"]) not in stamped for r in own):
                errs.append(msg + "; its rows are not stamped yet, so fix this before committing")
            elif now >= due:
                warns.append(msg)
    # each chat: at least a third of the questions it originates sit in the middle band
    for author, rows in regs.items():
        own = [r for r in rows if r.get("stated_at_utc", "") >= R017_ON and origin.get(r["qid"]) == author]
        mid = sum(in_band(r) for r in own)
        if len(own) >= 3 and mid / len(own) < MIN_MID_SHARE:
            msg = (f"{author}: only {mid} of {len(own)} questions it originated since {R017_ON} are "
                   f"between 25% and 75% (below a third)")
            new = [r for r in own if (r["qid"], author) not in stamped]
            if new and sum(in_band(r) for r in new) / len(new) < MIN_MID_SHARE:
                errs.append(msg + "; the unstamped ones do not lift it, so fix this before committing")
            else:
                warns.append(msg)
    return errs, warns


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


def blind_rows(root: str, regs: dict, cal: list) -> tuple:
    """(valid blind rows in the main registers' shape, warnings). R023 item 1."""
    raw = read_csv(os.path.join(root, BLIND))
    if not raw:
        return [], []
    warns, valid, seen = [], [], set()
    origin = originators(regs)
    orig_row = {r["qid"]: r for a, rows in regs.items() if a in REGISTERS for r in rows if origin.get(r["qid"]) == a}
    listed = {q: c for c in cal for q in c["qid_list"]}
    by_id = {c["release_id"]: c for c in cal}
    for i, r in sorted(enumerate(raw, start=2), key=lambda x: x[1].get("stated_at_utc", "")):
        where = f"{BLIND} line {i} ({r.get('qid')})"
        missing = [c for c in BLIND_COLUMNS if c not in r]
        if missing:
            warns.append(f"{where}: rejected, missing columns {missing}"); continue
        q = r["qid"]
        if r["author"] != "blind":
            warns.append(f"{where}: rejected, author must be blind"); continue
        if q not in orig_row:
            warns.append(f"{where}: rejected, {q} is in neither main register"); continue
        try:
            p = float(r["probability"]); stated = _t(r["stated_at_utc"])
            if not 0 < p < 1:
                raise ValueError
        except ValueError:
            warns.append(f"{where}: rejected, needs a probability strictly between 0 and 1 and a time like 2026-12-17T12:00Z"); continue
        o = orig_row[q]
        c = by_id.get(o.get("release_id", "")) or listed.get(q)
        if c:
            deadline = _t(c["actual_utc"] or c["expected_utc"]) - timedelta(hours=LEAD_HOURS["counter"])
        elif DATE.match(o.get("resolves_by", "")):
            deadline = datetime.strptime(o["resolves_by"], "%Y-%m-%d")
        else:
            deadline = None
        if deadline is not None and stated > deadline:
            warns.append(f"{where}: rejected, stated {r['stated_at_utc']} after its deadline {deadline.strftime(TIME)}"); continue
        if q in seen:
            warns.append(f"{where}: a later row for {q}; only the first valid row counts"); continue
        seen.add(q)
        valid.append(dict(qid=q, author="blind", stated_at_utc=r["stated_at_utc"], probability=r["probability"],
                          kind="forecast", rule_fixed_at_utc=o["rule_fixed_at_utc"], data_public_when_stated="no",
                          sources=r["sources"], notes=r["notes"]))
    return valid, warns


def load(root: str = ".", warnings: list | None = None) -> tuple:
    regs = {a: read_csv(os.path.join(root, p)) for a, p in REGISTERS.items()}
    outs = {a: read_csv(os.path.join(root, p)) for a, p in OUTCOMES.items()}
    if os.path.exists(os.path.join(root, BLIND)):
        regs["blind"], w = blind_rows(root, regs, read_calendar(root))
        if warnings is not None:
            warnings += w
    return regs, outs


def check(root: str = ".", now: datetime | None = None) -> list:
    return check_all(root, now)[0]


def check_all(root: str = ".", now: datetime | None = None) -> tuple:
    """(errors, warnings). Errors fail `check`; warnings are printed and never hidden."""
    blind_warns = []
    regs, outs = load(root, blind_warns)
    errs = [e for a, rows in regs.items() if a in REGISTERS for e in check_register(rows, a)]
    errs += check_coherence(regs)
    origin = originators(regs)
    errs += [e for a, rows in outs.items() for e in check_outcomes(rows, a, origin)]
    cal = read_calendar(root, errs)
    errs += check_calendar(cal)
    e17, w17 = check_r017({a: r for a, r in regs.items() if a in REGISTERS}, cal, now, stamped_rows(root))
    return errs + e17, w17 + blind_warns + check_adjustment_notes(root, regs, cal)


def check_adjustment_notes(root: str, regs: dict, cal: list) -> list:
    """Warnings: forecasts stated from ADJ_RULE_ON on questions with a baseline whose qid no notes
    file of that chat mentions (the notes must give the baseline, the adjustment and the reason)."""
    info, warns = question_info(regs, cal), []
    for author, pats in NOTES.items():
        text = ""
        for pat in pats:
            for f in sorted(glob.glob(os.path.join(root, pat))):
                text += open(f, encoding="utf-8").read()
        for r in regs.get(author, []):
            b = info.get(r["qid"], {}).get("baseline")
            if r["kind"] == "forecast" and r["stated_at_utc"] >= ADJ_RULE_ON and b in ("base_rate", "market_implied") \
                    and r["qid"] not in text:
                warns.append(f"{REGISTERS[author]} {r['qid']}: a forecast on a question with a baseline; its notes "
                             f"({', '.join(pats)}) should give the baseline, the adjustment and why")
    return warns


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
    for author in [a for a in AUTHORS if a in regs]:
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
    rel = release_of(regs, read_calendar(root))     # questions within a release are correlated (A016 note)
    # head to head: forecasts both chats made on the same question. Pairs stated more than
    # GAP_HOURS apart are reported separately: the later forecaster may have known more.
    both = {}
    for x in scored:
        if x["kind"] == "forecast":
            both.setdefault(x["qid"], {})[x["author"]] = x
    for a, b in (("research", "audit"), ("research", "blind"), ("audit", "blind")):
        name = "" if (a, b) == ("research", "audit") else f" {a}-{b}"
        for label, close in ((f"head-to-head{name}", True), (f"head-to-head{name}, gap > {GAP_HOURS}h", False)):
            pairs = []
            for d in both.values():
                if a in d and b in d:
                    t = [datetime.strptime(d[x]["stated_at_utc"], TIME) for x in (a, b)]
                    if (abs((t[0] - t[1]).total_seconds()) <= GAP_HOURS * 3600) == close:
                        pairs.append(d)
            if pairs:
                rels = len({rel(next(iter(d.values()))["qid"]) for d in pairs})
                summary.append(dict(author=label.strip(), kind="forecast", n_scored=len(pairs), n_open="", n_rule_fixed_after="",
                                    releases=rels,
                                    mean_brier=f"{a} {sum(d[a]['brier'] for d in pairs) / len(pairs):.3f}"
                                               f" vs {b} {sum(d[b]['brier'] for d in pairs) / len(pairs):.3f}",
                                    mean_log_loss=""))
    return scored, summary


def blind_evaluation(root: str = ".", n_boot: int = 4000, seed: int = 0) -> list:
    """R023 item 5, fixed before any blind forecast. On forecast questions that all three chats
    answered and that resolved, with every pair stated within 7 days of each other: each main
    chat's mean Brier minus the blind chat's. "The machinery adds skill" for a chat means the mean
    is below zero and a 90% bootstrap interval, resampling releases (questions within a release are
    correlated), excludes zero. A conclusion is drawn only at n >= 30 common questions."""
    import random
    regs, _ = load(root)
    scored, _ = score(root)
    cal = read_calendar(root)
    origin = originators(regs)
    orig_rel = {r["qid"]: r.get("release_id", "") for a, rows in regs.items() if a in REGISTERS
                for r in rows if origin.get(r["qid"]) == a}
    listed = {q: c["release_id"] for c in cal for q in c["qid_list"]}
    cluster = lambda q: (orig_rel.get(q) if orig_rel.get(q) not in ("", "none", None) else listed.get(q, q))
    by_q = {}
    for x in scored:
        if x["kind"] == "forecast":
            by_q.setdefault(x["qid"], {})[x["author"]] = x
    common = {}
    for q, d in by_q.items():
        if all(a in d for a in AUTHORS):
            ts = [datetime.strptime(d[a]["stated_at_utc"], TIME) for a in AUTHORS]
            if (max(ts) - min(ts)).total_seconds() <= EVAL_GAP_DAYS * 86400:
                common[q] = d
    out = []
    rnd = random.Random(seed)
    for chat in ("research", "audit"):
        diffs = {}
        for q, d in common.items():
            diffs.setdefault(cluster(q), []).append(d[chat]["brier"] - d["blind"]["brier"])
        n = sum(len(v) for v in diffs.values())
        mean = sum(sum(v) for v in diffs.values()) / n if n else float("nan")
        lo = hi = float("nan")
        verdict = f"no conclusion: {n} common resolved questions (needs {EVAL_MIN_N})"
        if n >= EVAL_MIN_N:
            keys, boots = list(diffs), []
            for _ in range(n_boot):
                pick = [diffs[rnd.choice(keys)] for _ in keys]
                m = sum(len(v) for v in pick)
                boots.append(sum(sum(v) for v in pick) / m)
            boots.sort()
            lo, hi = boots[int(n_boot * (1 - EVAL_CI) / 2)], boots[int(n_boot * (1 + EVAL_CI) / 2) - 1]
            verdict = "the machinery adds skill" if mean < 0 and hi < 0 else "no evidence the machinery adds skill"
        out.append(dict(chat=chat, n=n, releases=len(diffs), mean_brier_minus_blind=mean, ci_low=lo, ci_high=hi,
                        verdict=verdict))
    return out


def release_of(regs: dict, cal: list):
    """qid -> release id (questions within a release are correlated), falling back to the qid."""
    origin = originators(regs)
    orig_rel = {r["qid"]: r.get("release_id", "") for a, rows in regs.items() if a in REGISTERS
                for r in rows if origin.get(r["qid"]) == a}
    listed = {q: c["release_id"] for c in cal for q in c["qid_list"]}
    return lambda q: (orig_rel.get(q) if orig_rel.get(q) not in ("", "none", None) else listed.get(q, q))


def adjustments(root: str = ".", n_boot: int = 4000, seed: int = 0) -> tuple:
    """(rows, summary): every resolved forecast on a question with a baseline, as baseline + adjustment,
    and per chat and baseline kind the adjustment's record. w* = sum(a (o - b)) / sum(a^2) is the weight
    on the adjustments that would have minimised Brier; its 90% interval resamples releases. A conclusion
    is drawn only at n >= EVAL_MIN_N."""
    import random
    regs, _ = load(root)
    scored, _ = score(root)
    cal = read_calendar(root)
    vals, rel = baseline_values(regs, root), release_of(regs, cal)
    rows = []
    for x in scored:
        if x["kind"] != "forecast":
            continue
        for kind in ("base_rate", "market_implied"):
            b = baseline_for(vals, x, kind)
            if b is None:
                continue
            a, o = x["probability"] - b, x["outcome"]
            way = "none" if abs(a) < ADJ_NONE else "toward the outcome" if (a > 0) == (o == 1) else "away from the outcome"
            rows.append(dict(qid=x["qid"], author=x["author"], release=rel(x["qid"]), baseline_kind=kind, baseline=b,
                             probability=x["probability"], adjustment=a, outcome=o, direction=way, brier=x["brier"],
                             baseline_brier=brier(b, o), blend_brier=brier(b + a / 2, o),
                             gain=brier(b, o) - x["brier"]))

    def w_star(rs):
        den = sum(r["adjustment"] ** 2 for r in rs)
        return sum(r["adjustment"] * (r["outcome"] - r["baseline"]) for r in rs) / den if den > 0 else float("nan")

    summary, rnd = [], random.Random(seed)
    for author in AUTHORS:
        for kind in ("base_rate", "market_implied"):
            rs = [r for r in rows if r["author"] == author and r["baseline_kind"] == kind]
            if not rs:
                continue
            n, moved = len(rs), [r for r in rs if r["direction"] != "none"]
            by_rel = {}
            for r in rs:
                by_rel.setdefault(r["release"], []).append(r)
            w = w_star(rs)
            lo = hi = float("nan")
            verdict = f"no conclusion: {n} resolved (needs {EVAL_MIN_N})"
            if n >= EVAL_MIN_N:
                keys, boots = list(by_rel), []
                for _ in range(n_boot):
                    v = w_star([r for k in (rnd.choice(keys) for _ in keys) for r in by_rel[k]])
                    if v == v:
                        boots.append(v)
                boots.sort()
                lo, hi = boots[int(len(boots) * (1 - EVAL_CI) / 2)], boots[int(len(boots) * (1 + EVAL_CI) / 2) - 1]
                verdict = ("adjustments point the wrong way" if hi < 0 else
                           "adjustments add information but are too large" if 0 < lo and hi < 1 else
                           "adjustments add information" if lo > 0 else "no evidence the adjustments add information")
            summary.append(dict(author=author, baseline_kind=kind, n=n, releases=len(by_rel),
                                mean_abs_adjustment=sum(abs(r["adjustment"]) for r in rs) / n,
                                share_toward=(sum(r["direction"] == "toward the outcome" for r in moved) / len(moved)
                                              if moved else float("nan")),
                                brier=sum(r["brier"] for r in rs) / n,
                                baseline_brier=sum(r["baseline_brier"] for r in rs) / n,
                                blend_brier=sum(r["blend_brier"] for r in rs) / n,
                                w_star=w, w_ci_low=lo, w_ci_high=hi, verdict=verdict))
    return rows, summary


def question_info(regs: dict, cal: list) -> dict:
    """qid -> {'type', 'baseline'}: from the originator's row (rows stated from R017_ON), else from
    the calendar (questions registered before R017 but listed there), else untyped / unnamed."""
    origin = originators(regs)
    listed = {q: (c, i) for c in cal for i, q in enumerate(c["qid_list"])}
    info = {}
    for author, rows in regs.items():
        for r in rows:
            q = r["qid"]
            if origin.get(q) != author:
                continue
            if r.get("stated_at_utc", "") >= R017_ON and r.get("baseline"):
                info[q] = dict(type=r.get("question_type") or "untyped", baseline=r["baseline"])
            elif q in listed:
                c, i = listed[q]
                info[q] = dict(type=c["question_type"], baseline=baseline_kind(c["baseline_list"][i]))
            else:
                info[q] = dict(type="untyped", baseline="unnamed")
    return info


def baseline_values(regs: dict, root: str = ".") -> dict:
    """qid -> {'base_rate': p, 'market_implied': p} where available. Base rates come from the
    originator's row; market-implied values from that row, or from src/event_baselines.py's output (status
    ok). Dated prediction-market prices go in 'market_series', which beats the row: see baseline_for."""
    origin, vals = originators(regs), {}
    for author, rows in regs.items():
        for r in rows:
            if origin.get(r["qid"]) == author and r.get("baseline") == "base_rate" and r.get("baseline_probability"):
                vals.setdefault(r["qid"], {})["base_rate"] = float(r["baseline_probability"])
            if origin.get(r["qid"]) == author and r.get("baseline") == "market_implied" and r.get("baseline_probability"):
                vals.setdefault(r["qid"], {})["market_implied"] = float(r["baseline_probability"])
    for r in sorted(read_csv(os.path.join(root, MARKET_PRICES)), key=lambda r: r["read_utc"]):
        vals.setdefault(r["qid"], {}).setdefault("market_series", []).append((r["read_utc"], float(r["probability"])))
    for r in read_csv(os.path.join(root, OTHER_BASELINES)):
        vals.setdefault(r["qid"], {})["base_rate, not registered"] = float(r["baseline_probability"])
    for r in read_csv(os.path.join(root, EVENT_BASELINES)):
        if r.get("status") == "ok" and r.get("prob"):
            vals.setdefault(r["qid"], {})["market_implied"] = float(r["prob"])
    return vals


def baseline_for(vals: dict, x: dict, kind: str) -> float | None:
    """The baseline a scored forecast is judged against. With dated market prices: the last one at or before the forecast was stated, and the
    first one only when none came earlier (audit A044), so a chat that answers weeks later isn't scored against a price it could have beaten by
    waiting."""
    v = vals.get(x["qid"], {})
    if kind == "market_implied" and v.get("market_series"):
        seen = [p for t, p in v["market_series"] if t <= x["stated_at_utc"]]
        return seen[-1] if seen else v["market_series"][0][1]
    return v.get(kind)


def skill(root: str = ".", today: str | None = None) -> list:
    """R017 item 6-7 table: per chat (forecasts only), Brier skill against each baseline on the
    questions that have it, results by question type, questions with no baseline, and the target."""
    regs, _ = load(root)
    scored, _ = score(root)
    info, vals = question_info(regs, read_calendar(root)), baseline_values(regs, root)
    today = today or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    out = []
    for author in [a for a in AUTHORS if a in regs]:
        s = [x for x in scored if x["author"] == author and x["kind"] == "forecast"]
        # the skill summary covers only questions with a named baseline (audit session 11): questions
        # with none, and those registered before R017 without one, are not scored against 50% by default
        named = [x for x in s if info.get(x["qid"], {}).get("baseline") in ("base_rate", "market_implied")]
        groups = [("skill", "uninformed (0.5), same questions", named, lambda x: 0.5),
                  ("skill", "base_rate", s, lambda x: vals.get(x["qid"], {}).get("base_rate")),
                  ("skill", "base_rate, not registered", s, lambda x: vals.get(x["qid"], {}).get("base_rate, not registered")),
                  ("skill", "market_implied", s, lambda x: baseline_for(vals, x, "market_implied")),
                  ("reference", "all forecasts vs 0.5 (includes questions with no baseline)", s, lambda x: 0.5)]
        for table, b, pool, base in groups:
            pairs = [(x, base(x)) for x in pool]
            pairs = [(x, pb) for x, pb in pairs if pb is not None]
            n = len(pairs)
            bc = sum(x["brier"] for x, _ in pairs) / n if n else float("nan")
            bb = sum(brier(pb, x["outcome"]) for x, pb in pairs) / n if n else float("nan")
            out.append(dict(author=author, table=table, group=b, n=n, brier=bc, baseline_brier=bb,
                            skill=1 - bc / bb if n and bb > 0 else float("nan")))
        none = [x for x in s if info.get(x["qid"], {}).get("baseline") == "none"]
        out.append(dict(author=author, table="baseline none", group="named none", n=len(none),
                        brier=sum(x["brier"] for x in none) / len(none) if none else float("nan"),
                        baseline_brier=float("nan"), skill=float("nan")))
        for t in QUESTION_TYPES + ("untyped",):
            g = [x for x in s if info.get(x["qid"], {}).get("type", "untyped") == t]
            out.append(dict(author=author, table="by type", group=t, n=len(g),
                            brier=sum(x["brier"] for x in g) / len(g) if g else float("nan"),
                            baseline_brier=float("nan"), skill=float("nan")))
        status = ("met" if len(s) >= TARGET_N else "MISSED" if today > TARGET_DATE else
                  f"open: {len(s)} of {TARGET_N}")
        out.append(dict(author=author, table="target", group=f"{TARGET_N} resolved by {TARGET_DATE}",
                        n=len(s), brier=float("nan"), baseline_brier=float("nan"), skill=float("nan"),
                        status=status))
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    out_path = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join("results", "forecast_scores.csv")
    errs, warns = check_all()
    for e in errs:
        print("ERROR:", e)
    for w in warns:
        print("WARNING:", w)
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
            rels = f" ({s['releases']} releases)" if s.get("releases") else ""
            print(f"{s['author']:12} {s['kind']:8} scored {s['n_scored']:>3}{rels}  open {s['n_open']!s:>3}  "
                  f"mean Brier {mb}{extra}{after}")
        print(f"wrote {out_path}")
        sk = skill()
        skill_path = os.path.splitext(out_path)[0] + "_skill.csv"
        with open(skill_path, "w", newline="") as f:
            cols = ["author", "table", "group", "n", "brier", "baseline_brier", "skill", "status"]
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(sk)
        fmt = lambda v: "" if v != v else f"{v:.3f}"
        for r in sk:
            if r["table"] in ("skill", "reference") and r["n"]:
                print(f"{r['author']:12} {r['table']} vs {r['group']}: n {r['n']}, Brier {fmt(r['brier'])} vs "
                      f"{fmt(r['baseline_brier'])}, skill {fmt(r['skill'])}")
            elif r["table"] == "target":
                print(f"{r['author']:12} target: {r['group']}: {r['status']}")
        print(f"wrote {skill_path}")
        adj_rows, adj_sum = adjustments()
        with open(os.path.join(os.path.dirname(out_path) or ".", os.path.basename(ADJUSTMENTS)), "w", newline="") as f:
            cols = ["qid", "author", "release", "baseline_kind", "baseline", "probability", "adjustment", "outcome",
                    "direction", "brier", "baseline_brier", "blend_brier", "gain"]
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(adj_rows)
        for r in adj_sum:
            print(f"{r['author']:12} adjustments vs {r['baseline_kind']}: n {r['n']} ({r['releases']} releases), "
                  f"mean |move| {r['mean_abs_adjustment']:.3f}, toward the outcome {fmt(r['share_toward'])}; Brier "
                  f"{r['brier']:.3f}, baseline {r['baseline_brier']:.3f}, 50/50 blend {r['blend_brier']:.3f}; "
                  f"best weight on the moves {fmt(r['w_star'])}: {r['verdict']}")
        if "blind" in regs:
            for r in blind_evaluation():
                print(f"R023 {r['chat']} vs blind: n {r['n']} ({r['releases']} releases), mean Brier difference "
                      f"{r['mean_brier_minus_blind']:.3f}, 90% CI {r['ci_low']:.3f} to {r['ci_high']:.3f}: {r['verdict']}")
