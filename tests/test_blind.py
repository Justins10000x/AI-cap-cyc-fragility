"""R023, the blind forecaster (audit/r023_acceptance.md): import rules, scoring, the evaluation,
stamping, the copy step, and the pack's blindness."""
import csv
import os
from datetime import datetime, timezone

import pytest

import forecasts as fc
import import_blind as ib
import stamp

ROOT = os.path.join(os.path.dirname(__file__), "..")
COLS = fc.COLUMNS + fc.R017_COLUMNS


def _write(path, cols, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)


def _q(qid, author="research", p="0.5", stated="2026-12-15T00:00Z", rel="rel1", deadline=None, rb="2026-12-31"):
    r = {c: "x" for c in COLS}
    lead = 24 if author == "research" else 2
    r.update(qid=qid, author=author, probability=p, kind="forecast", data_public_when_stated="no",
             stated_at_utc=stated, rule_fixed_at_utc="2026-12-15T00:00Z", resolves_by=rb, release_id=rel,
             deadline_utc=deadline or ("none" if rel == "none" else f"2026-12-{20 - (lead == 24)}T{(21 - lead) % 24:02d}:00Z"),
             question_type="company", baseline="none" if author == "research" else "", baseline_probability="",
             baseline_source="")
    return r


def _cal(qids, rid="rel1", expected="2026-12-20T21:00Z"):
    c = {k: "" for k in fc.CALENDAR_COLUMNS}
    c.update(release_id=rid, release="r", expected_utc=expected, date_basis="announced", source="s",
             originator="research", question_type="company", qids=";".join(qids), baselines=";".join(["none"] * len(qids)))
    return c


def _blind(qid, p="0.4", stated="2026-12-20T18:00Z"):
    return dict(qid=qid, author="blind", stated_at_utc=stated, probability=p, sources="s", notes="")


def _root(tmp_path, blind, outcomes=()):
    root = str(tmp_path)
    _write(os.path.join(root, fc.CALENDAR), fc.CALENDAR_COLUMNS, [_cal(["Q1"])])
    _write(os.path.join(root, "forecasts/register.csv"), COLS,
           [_q("Q1"), _q("Q2", rel="none", rb="2027-06-30")])
    _write(os.path.join(root, "audit/register.csv"), COLS,
           [_q("Q1", "audit", p="0.6", stated="2026-12-20T12:00Z", deadline="2026-12-20T19:00Z")])
    _write(os.path.join(root, fc.BLIND), fc.BLIND_COLUMNS, blind)
    _write(os.path.join(root, "audit/outcomes.csv"), fc.OUTCOME_COLUMNS,
           [dict(qid=q, outcome=o, resolved_on="2026-12-21", resolver="audit", evidence="e") for q, o in outcomes])
    return root


def test_blind_rows_are_checked_against_the_deadline(tmp_path):
    root = _root(tmp_path, [_blind("Q1", stated="2026-12-20T18:00Z"),
                            _blind("Q1", p="0.9", stated="2026-12-20T18:30Z"),      # a second valid row: not scored
                            _blind("Q9"),                                             # in neither register
                            _blind("Q2", stated="2027-07-01T00:00Z")])               # no release: after resolves_by
    errs, warns = fc.check_all(root, now=datetime(2026, 12, 16))
    assert errs == []
    text = " ".join(warns)
    assert "only the first valid row counts" in text and "in neither main register" in text and "after its deadline" in text
    regs, _ = fc.load(root)
    assert [(r["qid"], r["probability"]) for r in regs["blind"]] == [("Q1", "0.4")]
    late = _root(tmp_path, [_blind("Q1", stated="2026-12-20T19:30Z")])               # after release - 2h
    assert fc.load(late)[0]["blind"] == []


def test_blind_is_scored_and_compared_three_ways_but_never_originates(tmp_path):
    root = _root(tmp_path, [_blind("Q1")], outcomes=[("Q1", "1")])
    assert fc.originators(fc.load(root)[0])["Q1"] == "research"
    assert fc.check(root, now=datetime(2026, 12, 16)) == []
    scored, summary = fc.score(root)
    s = {(x["author"], x["kind"]): x for x in summary}
    assert s[("blind", "forecast")]["n_scored"] == 1
    assert s[("blind", "forecast")]["mean_brier"] == pytest.approx(0.36)
    assert "research 0.250 vs blind 0.360" in s[("head-to-head research-blind, gap > 24h", "forecast")]["mean_brier"]   # 5 days apart
    assert "audit 0.160 vs blind 0.360" in s[("head-to-head audit-blind", "forecast")]["mean_brier"]


def test_the_evaluation_needs_thirty_and_resamples_releases(tmp_path):
    root = str(tmp_path)
    qids = [f"Q{i}" for i in range(36)]
    cal = [_cal(qids[i * 3:(i + 1) * 3], rid=f"rel{i}") for i in range(12)]
    research = [_q(q, rel=f"rel{i // 3}", p="0.8") for i, q in enumerate(qids)]
    audit = [_q(q, "audit", rel=f"rel{i // 3}", p="0.6", stated="2026-12-20T12:00Z", deadline="2026-12-20T19:00Z")
             for i, q in enumerate(qids)]
    _write(os.path.join(root, fc.CALENDAR), fc.CALENDAR_COLUMNS, cal)
    _write(os.path.join(root, "forecasts/register.csv"), COLS, research)
    _write(os.path.join(root, "audit/register.csv"), COLS, audit)
    _write(os.path.join(root, fc.BLIND), fc.BLIND_COLUMNS, [_blind(q, p="0.5") for q in qids])
    _write(os.path.join(root, "audit/outcomes.csv"), fc.OUTCOME_COLUMNS,
           [dict(qid=q, outcome="1" if i % 6 else "0", resolved_on="2026-12-21", resolver="audit", evidence="e")
            for i, q in enumerate(qids)])
    ev = {r["chat"]: r for r in fc.blind_evaluation(root, n_boot=1000)}
    assert ev["research"]["n"] == 36 and ev["research"]["releases"] == 12
    assert ev["research"]["verdict"] == "the machinery adds skill" and ev["research"]["ci_high"] < 0
    few = {r["chat"]: r for r in fc.blind_evaluation(_root(tmp_path / "b", [_blind("Q1")], [("Q1", "1")]))}
    assert few["research"]["verdict"].startswith("no conclusion: 1 common")


def test_stamps_cover_blind_rows_one_by_one(tmp_path):
    root = str(tmp_path)
    _write(os.path.join(root, fc.BLIND), fc.BLIND_COLUMNS,
           [_blind("Q1"), _blind("Q1", p="0.9", stated="2026-12-20T18:30Z")])
    stamp.make(root, now=datetime(2026, 12, 18, 0, 0, tzinfo=timezone.utc))
    assert stamp.verify(root)[0] == []
    _write(os.path.join(root, fc.BLIND), fc.BLIND_COLUMNS,
           [_blind("Q1", p="0.45"), _blind("Q1", p="0.9", stated="2026-12-20T18:30Z")])
    assert [(x[2], x[4]) for x in stamp.verify(root)[0]] == [("Q1@2026-12-20T18:00Z", "edited")]


def test_the_copy_step_is_append_only(tmp_path):
    src, dest = str(tmp_path / "t3.csv"), str(tmp_path / "blind" / "register.csv")
    _write(src, fc.BLIND_COLUMNS, [_blind("Q1")])
    assert ib.copy(src, dest) == 1
    _write(src, fc.BLIND_COLUMNS, [_blind("Q1"), _blind("Q2")])
    assert ib.copy(src, dest) == 1
    _write(src, fc.BLIND_COLUMNS, [_blind("Q1", p="0.45"), _blind("Q2")])            # an edit
    with pytest.raises(SystemExit):
        ib.copy(src, dest)


PACK = os.path.join(ROOT, "audit", "blind_pack", "questions_open.csv")


@pytest.mark.skipif(not os.path.exists(PACK), reason="the audit's pack is not built here")
@pytest.mark.xfail(strict=True, reason="audit/a023_blind_pack.py takes research's counter-forecast rows for "
                                       "audit-originated questions (reported 18 Dec); remove this mark once fixed")
def test_the_pack_is_blind():
    with open(PACK, newline="", encoding="utf-8") as f:
        pack = list(csv.DictReader(f))
    assert set(pack[0]) <= {"qid", "statement", "resolution_rule", "release_utc", "forecast_deadline_utc", "resolves_by"}
    regs, _ = fc.load(ROOT)
    leak = {r[c] for a in ("research", "audit") for r in regs[a]
            for c in ("timing_evidence", "baseline_source", "origin") if len(r.get(c) or "") > 20}
    for q in pack:
        text = " ".join(q.values())
        assert not any(l in text for l in leak), q["qid"]
        assert not q["resolution_rule"].startswith("Identical to"), f"{q['qid']}: a counter-forecast row's rule"
