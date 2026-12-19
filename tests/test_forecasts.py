"""Tests for src/forecasts.py and src/stamp.py (temporary folders, plus a check of the real register)."""
import csv, os, random
from datetime import datetime, timezone

import pytest

import forecasts as fc
import stamp

ROOT = os.path.join(os.path.dirname(__file__), "..")


def _row(qid, author="research", p="0.3", kind="forecast", public="no",
         stated="2026-12-07T02:00Z", fixed="2026-12-07T02:00Z", **kw):
    r = {c: "x" for c in fc.COLUMNS}
    r.update(qid=qid, author=author, probability=p, kind=kind, data_public_when_stated=public,
             stated_at_utc=stated, rule_fixed_at_utc=fixed, **kw)
    return r


def _write(path, cols, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)


def test_scores_known_values():
    assert fc.brier(0.2, 1) == pytest.approx(0.64) and fc.brier(0.35, 1) == pytest.approx(0.4225)
    assert fc.log_loss(0.5, 0) == pytest.approx(0.693147, abs=1e-6)


def test_murphy_on_a_fixed_example():
    # two forecasts at 0.2 (one happened), two at 0.8 (both happened)
    m = fc.murphy([0.2, 0.2, 0.8, 0.8], [1, 0, 1, 1])
    assert m["reliability"] == pytest.approx(0.5 * 0.09 + 0.5 * 0.04)          # (0.2-0.5)^2, (0.8-1)^2
    assert m["resolution"] == pytest.approx(0.5 * 0.0625 + 0.5 * 0.0625)        # (0.5-0.75)^2, (1-0.75)^2
    assert m["uncertainty"] == pytest.approx(0.1875)
    mean_brier = (0.64 + 0.04 + 0.04 + 0.04) / 4
    assert mean_brier == pytest.approx(m["reliability"] - m["resolution"] + m["uncertainty"])


def test_murphy_decomposition_is_exact():
    rnd = random.Random(1)
    ps = [rnd.choice([0.1, 0.3, 0.5, 0.8]) for _ in range(200)]
    os_ = [int(rnd.random() < p) for p in ps]
    m = fc.murphy(ps, os_)
    mean_brier = sum(fc.brier(p, o) for p, o in zip(ps, os_)) / len(ps)
    assert mean_brier == pytest.approx(m["reliability"] - m["resolution"] + m["uncertainty"])


def test_register_checks_catch_bad_rows():
    errs = fc.check_register([_row("A", kind="nowcast", public="no"),   # nowcast must have public data
                              _row("B", p="1"),                          # 0 < p < 1
                              _row("B"),                                 # duplicate
                              _row("C", fixed="2026-12-09T00:00Z", timing_evidence=""),  # rule after, no note
                              _row("D", resolves_by="2026-12-07"),       # stated on its resolution date
                              _row("bad id")], "research")
    text = " ".join(errs)
    for needle in ("nowcast exactly", "strictly between", "duplicate", "rule fixed after", "resolves_by", "bad qid"):
        assert needle in text


def test_rule_timing_follows_the_acceptance_test():
    # audit A010: a rule fixed BEFORE the probability is the ideal order and must pass;
    # a rule fixed after passes only with timing evidence, and is flagged when scored
    assert fc.check_register([_row("A", stated="2026-12-07T02:34Z", fixed="2026-12-07T02:00Z")], "research") == []
    assert fc.check_register([_row("B", stated="2026-11-17T05:19Z", fixed="2026-12-07T02:00Z",
                                   timing_evidence="rule written after the release")], "research") == []


def test_coherence_of_linked_questions():
    ok = {"research": [_row("R001-C", p="0.25"), _row("R001-K", p="0.25"), _row("R001-CK", p="0.125"),
                       _row("R001-K2", p="0.1")]}
    assert fc.check_coherence(ok) == []
    bad = {"audit": [_row("R001-C", "audit", p="0.2"), _row("R001-K", "audit", p="0.3"),
                     _row("R001-CK", "audit", p="0.25"), _row("R001-K2", "audit", p="0.35")]}
    text = " ".join(fc.check_coherence(bad))
    assert "R001-CK" in text and "R001-K2" in text


def test_originator_cannot_resolve_and_scoring_separates_kinds(tmp_path):
    root = str(tmp_path)
    _write(os.path.join(root, "forecasts/register.csv"), fc.COLUMNS,
           [_row("Q1", p="0.2"), _row("Q2", p="0.35", kind="nowcast", public="yes"), _row("Q3"),
            _row("Q4", p="0.5", stated="2026-11-17T05:19Z", fixed="2026-12-07T02:00Z")])
    _write(os.path.join(root, "audit/register.csv"), fc.COLUMNS,
           [_row("Q1", author="audit", p="0.6", stated="2026-12-08T00:00Z"),       # 22h later
            _row("Q4", author="audit", p="0.9", stated="2026-12-08T00:00Z")])      # 3 weeks later
    _write(os.path.join(root, "forecasts/outcomes.csv"), fc.OUTCOME_COLUMNS,
           [dict(qid="Q1", outcome="1", resolved_on="2026-12-10", resolver="research", evidence="e")])
    assert any("cannot resolve" in e for e in fc.check(root))    # research originated Q1
    _write(os.path.join(root, "forecasts/outcomes.csv"), fc.OUTCOME_COLUMNS, [])
    _write(os.path.join(root, "audit/outcomes.csv"), fc.OUTCOME_COLUMNS,
           [dict(qid="Q1", outcome="1", resolved_on="2026-12-10", resolver="audit", evidence="e"),
            dict(qid="Q2", outcome="1", resolved_on="2026-12-10", resolver="audit", evidence="e"),
            dict(qid="Q3", outcome="void", resolved_on="2026-12-10", resolver="audit", evidence="e"),
            dict(qid="Q4", outcome="1", resolved_on="2026-12-10", resolver="audit", evidence="e")])
    assert fc.check(root) == []
    scored, summary = fc.score(root)
    s = {(x["author"], x["kind"]): x for x in summary}
    assert s[("research", "forecast")]["n_scored"] == 2                       # Q3 void, Q2 is a nowcast
    assert s[("research", "forecast")]["n_rule_fixed_after"] == 1             # Q4's rule came later
    assert s[("research", "forecast")]["mean_brier"] == pytest.approx((0.64 + 0.25) / 2)
    assert s[("research", "nowcast")]["mean_brier"] == pytest.approx(0.4225)
    assert "research 0.640 vs audit 0.160" in s[("head-to-head", "forecast")]["mean_brier"]
    assert "research 0.250 vs audit 0.010" in s[("head-to-head, gap > 24h", "forecast")]["mean_brier"]


def test_stamp_detects_edits_and_deletions_but_allows_growth(tmp_path):
    root = str(tmp_path)
    reg = os.path.join(root, "forecasts/register.csv")
    _write(reg, fc.COLUMNS, [_row("Q1"), _row("Q2")])
    t = datetime(2026, 12, 7, 2, 0, tzinfo=timezone.utc)
    path = stamp.make(root, now=t)
    assert os.path.basename(path) == "20261207T020000Z.txt"
    with pytest.raises(SystemExit):
        stamp.make(root, now=t)                                              # never overwritten
    assert stamp.verify(root)[0] == []
    # growth: a new row and a new column leave stamped rows intact
    _write(reg, fc.COLUMNS + ["extra"], [_row("Q1"), _row("Q2"), _row("Q3")])
    assert stamp.verify(root)[0] == []
    # an edit and a deletion are caught
    _write(reg, fc.COLUMNS, [_row("Q1", p="0.4")])
    found = {(q, what) for _, _, q, _, what in stamp.verify(root)[0]}
    assert found == {("Q1", "edited"), ("Q2", "deleted")}


def test_stamp_reports_appended_and_changed_files(tmp_path):
    root = str(tmp_path)
    w = tmp_path / "WATCHLIST.md"
    w.write_text("# lights\nT1 trips at 10%\n")
    stamp.make(root, now=datetime(2026, 12, 7, 2, 0, tzinfo=timezone.utc))
    assert stamp.verify(root)[2] == []
    w.write_text("# lights\nT1 trips at 10%\n\nNote added later.\n")
    assert [x[1:] for x in stamp.verify(root)[2]] == [("WATCHLIST.md", "appended")]
    w.write_text("# lights\nT1 trips at 12%\n")
    assert [x[1:] for x in stamp.verify(root)[2]] == [("WATCHLIST.md", "changed")]


def test_stamped_lines_may_be_surrounded_but_not_edited(tmp_path):
    # audit refinement (8 Dec): inserted lines are fine; a changed or deleted stamped line fails
    root = str(tmp_path)
    w = tmp_path / "WATCHLIST.md"
    w.write_text("# lights\n\nT1 trips at 10%\nT2 trips at 20%\n")
    stamp.make(root, now=datetime(2026, 12, 8, 0, 0, tzinfo=timezone.utc))
    w.write_text("# lights\n\n> Note added 9 Dec.\nT1 trips at 10%\n\nT2 trips at 20%\n## v2\n")
    assert stamp.verify(root)[0] == []
    w.write_text("# lights\nT1 trips at 10%\nT2 trips at 25%\n")
    assert [(x[1], x[2], x[4]) for x in stamp.verify(root)[0]] == [("WATCHLIST.md", "line 3", "changed or deleted")]


def test_the_real_register_is_valid_and_its_stamps_hold():
    assert fc.check(ROOT) == []
    rows = fc.read_csv(os.path.join(ROOT, "forecasts/register.csv"))
    assert len(rows) > 0 and all(r["author"] == "research" for r in rows)
    assert stamp.verify(ROOT)[0] == []


# ---------------------------------------------------------------- R017: the forecast calendar
def _cal(release_id="rel1", expected="2026-12-20T21:00Z", originator="research", qids="A;B",
         baselines="base_rate;market_implied(XYZ,down,0.10)", qtype="company", **kw):
    c = {k: "" for k in fc.CALENDAR_COLUMNS}
    c.update(release_id=release_id, release="r", expected_utc=expected, date_basis="announced", source="s",
             originator=originator, question_type=qtype, qids=qids, baselines=baselines, **kw)
    return c


def _r17(qid, author="research", p="0.5", stated="2026-12-15T00:00Z", release_id="rel1",
         deadline="2026-12-19T21:00Z", qtype="company", baseline="base_rate", bp="0.3", bs="3 of 10", **kw):
    r = _row(qid, author=author, p=p, stated=stated, fixed=stated, resolves_by="2026-12-31", **kw)
    r.update(release_id=release_id, deadline_utc=deadline, question_type=qtype, baseline=baseline,
             baseline_probability=bp, baseline_source=bs)
    return r


def _parsed(cals):
    for c in cals:
        c["qid_list"] = [q for q in c["qids"].split(";") if q]
        c["baseline_list"] = [b for b in c["baselines"].split(";") if b]
    return cals


def test_calendar_checks():
    bad = _parsed([_cal(expected="20 Dec"), _cal("rel2", originator="me", qids="C", baselines="guess"),
                   _cal("rel3", qids="A;D", baselines="none")])
    text = " ".join(fc.check_calendar(bad))
    for needle in ("expected_utc", "originator", "is not base_rate", "one baseline per qid", "already listed"):
        assert needle in text
    assert fc.check_calendar(_parsed([_cal()])) == []


def test_r017_rows_need_their_fields_and_deadlines():
    cal = _parsed([_cal()])
    ok = {"research": [_r17("A"), _r17("B", baseline="market_implied", bp="", bs="R018 spec")],
          "audit": [_r17("A", "audit", stated="2026-12-20T18:30Z", deadline="2026-12-20T19:00Z", baseline="")]}
    assert fc.check_r017(ok, cal)[0] == []
    cases = {
        "after its deadline": _r17("A", stated="2026-12-20T00:00Z"),                       # 21h before: too late
        "minus 24h": _r17("A", deadline="2026-12-20T00:00Z", stated="2026-12-19T00:00Z"),  # deadline set too late
        "not in": _r17("A", release_id="rel9"),
        "add Z to": _r17("Z"),
        "question_type": _r17("A", qtype="vibes"),
        "baseline_probability": _r17("A", bp=""),
        "differs from the calendar": _r17("A", baseline="none"),
        "needs the R017 columns": {k: v for k, v in _r17("A").items() if k != "deadline_utc"},
    }
    for needle, row in cases.items():
        errs = fc.check_r017({"research": [row], "audit": []}, cal)[0]
        assert any(needle in e for e in errs), (needle, errs)
    late_counter = {"research": [_r17("A")],
                    "audit": [_r17("A", "audit", stated="2026-12-20T20:00Z", deadline="2026-12-20T20:00Z")]}
    assert any("minus 2h" in e for e in fc.check_r017(late_counter, cal)[0])
    wrong_side = {"research": [], "audit": [_r17("A", "audit")]}                         # audit can't originate rel1
    assert any("originated by the research chat" in e for e in fc.check_r017(wrong_side, cal)[0])
    old = {"research": [_row("A", stated="2026-12-07T02:00Z")], "audit": []}            # before R017: exempt
    assert fc.check_r017(old, cal)[0] == []


def test_r017_middle_band_is_an_error_until_stamped_then_a_warning():
    cal = _parsed([_cal(), _cal("rel2", qids="C", baselines="none", expected="2026-12-18T21:00Z")])
    regs = {"research": [_r17("A", p="0.9"), _r17("B", p="0.1", baseline="market_implied", bp="", bs="x")],
            "audit": []}
    late = datetime(2026, 12, 21)
    e, w = fc.check_r017(regs, cal, now=late)                                 # nothing stamped: fix before commit
    assert any("rel1: no question between 25% and 75%" in x and "not stamped" in x for x in e)
    assert any("rel2: no questions registered" in x for x in w)               # nothing to fix: a warning
    stamped = {("A", "research"), ("B", "research")}
    e, w = fc.check_r017(regs, cal, now=late, stamped=stamped)
    assert e == [] and any("rel1: no question between 25% and 75%" in x for x in w)
    assert fc.check_r017(regs, cal, now=datetime(2026, 12, 14), stamped=stamped) == ([], [])   # before the deadline
    # the share rule: unstamped rows that keep the share below a third are an error, stamped ones a warning
    regs["research"].append(_r17("C", p="0.05", release_id="rel2", deadline="2026-12-17T21:00Z", baseline="none"))
    e = fc.check_r017(regs, cal, now=late, stamped=stamped)[0]
    assert any("below a third" in x and "unstamped" in x for x in e)
    e, w = fc.check_r017(regs, cal, now=late, stamped=stamped | {("C", "research")})
    assert e == [] and any("below a third" in x for x in w)
    regs["research"].append(_r17("D", p="0.5", release_id="rel2", deadline="2026-12-17T21:00Z", baseline="none"))
    cal[1]["qid_list"].append("D"); cal[1]["baseline_list"].append("none")
    e, w = fc.check_r017(regs, cal, now=late, stamped=stamped | {("C", "research")})
    assert not any("below a third" in x for x in e)                           # the new row lifts the new rows


def test_audit_qids_are_read_from_the_audits_own_file(tmp_path):
    root = str(tmp_path)
    cols = fc.COLUMNS + fc.R017_COLUMNS
    _write(os.path.join(root, fc.CALENDAR), fc.CALENDAR_COLUMNS,
           [_cal(), _cal("arel", originator="audit", qids="", baselines="", qtype="macro")])
    _write(os.path.join(root, fc.AUDIT_CALENDAR), ["release_id", "qids", "baselines", "expected_utc", "note"],
           [dict(release_id="arel", qids="M1;M2", baselines="base_rate(0.571);none", expected_utc="2026-12-22T15:00Z")])
    audit_row = lambda q, bp="0.571", b="base_rate": _r17(q, "audit", release_id="arel", deadline="2026-12-21T15:00Z",
                                                          qtype="macro", baseline=b, bp=bp)
    _write(os.path.join(root, "forecasts/register.csv"), cols, [])
    _write(os.path.join(root, "audit/register.csv"), cols, [audit_row("M1"), audit_row("M2", b="none", bp="")])
    now = datetime(2026, 12, 15)
    assert fc.check(root, now=now) == []
    cal = {c["release_id"]: c for c in fc.read_calendar(root)}
    assert cal["arel"]["qid_list"] == ["M1", "M2"] and cal["arel"]["expected_utc"] == "2026-12-22T15:00Z"
    # the deadline follows the audit's corrected date (22 Dec, not the calendar's 20 Dec)
    assert cal["arel"]["qids_from"] == fc.AUDIT_CALENDAR
    _write(os.path.join(root, "audit/register.csv"), cols, [audit_row("M1", bp="0.6"), audit_row("M2", b="none", bp="")])
    assert any("differs from the calendar's base_rate(0.571)" in e for e in fc.check(root, now=now))
    # a research release can't be taken over, and qids may not sit in both files
    _write(os.path.join(root, fc.AUDIT_CALENDAR), ["release_id", "qids", "baselines"],
           [dict(release_id="rel1", qids="X", baselines="none"), dict(release_id="nope", qids="Y", baselines="none")])
    text = " ".join(fc.check(root, now=now))
    assert "originated by the research chat" in text and "no such release" in text


def test_skill_against_each_baseline(tmp_path):
    root = str(tmp_path)
    cols = fc.COLUMNS + fc.R017_COLUMNS
    _write(os.path.join(root, fc.CALENDAR), fc.CALENDAR_COLUMNS,
           [_cal(qids="A;B;C", baselines="base_rate;market_implied(XYZ,down,0.10);none")])
    _write(os.path.join(root, "forecasts/register.csv"), cols,
           [_r17("A", p="0.6", bp="0.3"), _r17("B", p="0.2", baseline="market_implied", bp="", bs="R018"),
            _r17("C", p="0.7", baseline="none", bp="", bs="")])
    _write(os.path.join(root, "audit/register.csv"), cols,
           [_r17("A", "audit", p="0.5", stated="2026-12-20T18:00Z", deadline="2026-12-20T19:00Z", baseline="")])
    _write(os.path.join(root, "audit/outcomes.csv"), fc.OUTCOME_COLUMNS,
           [dict(qid=q, outcome=o, resolved_on="2026-12-21", resolver="audit", evidence="e") for q, o in (("A", "1"), ("B", "0"), ("C", "1"))])
    os.makedirs(os.path.join(root, "results"))
    _write(os.path.join(root, fc.EVENT_BASELINES), ["qid", "status", "prob"], [dict(qid="B", status="ok", prob="0.4")])
    assert fc.check(root, now=datetime(2026, 12, 21)) == []
    sk = {(r["author"], r["table"], r["group"]): r for r in fc.skill(root, today="2026-12-21")}
    br = sk[("research", "skill", "base_rate")]
    assert br["n"] == 1 and br["brier"] == pytest.approx(0.16) and br["skill"] == pytest.approx(1 - 0.16 / 0.49)
    mi = sk[("research", "skill", "market_implied")]
    assert mi["n"] == 1 and mi["skill"] == pytest.approx(1 - 0.04 / 0.16)
    assert sk[("research", "skill", "uninformed (0.5), same questions")]["n"] == 2     # C has no baseline: out
    assert sk[("research", "reference", "all forecasts vs 0.5 (includes questions with no baseline)")]["n"] == 3
    assert sk[("research", "baseline none", "named none")]["n"] == 1
    assert sk[("research", "by type", "company")]["n"] == 3
    assert sk[("audit", "skill", "base_rate")]["skill"] == pytest.approx(1 - 0.25 / 0.49)   # the question's baseline
    assert sk[("research", "target", f"50 resolved by {fc.TARGET_DATE}")]["status"] == "open: 3 of 50"
    assert fc.skill(root, today="2027-05-01")[-1]["status"] == "MISSED"


def test_adjustment_scoring_and_the_notes_warning(tmp_path):
    root = str(tmp_path)
    cols = fc.COLUMNS + fc.R017_COLUMNS
    _write(os.path.join(root, fc.CALENDAR), fc.CALENDAR_COLUMNS, [_cal(qids="A;B", baselines="base_rate;base_rate")])
    _write(os.path.join(root, "forecasts/register.csv"), cols,
           [_r17("A", p="0.6", bp="0.3"), _r17("B", p="0.2", bp="0.5")])
    _write(os.path.join(root, "audit/register.csv"), cols, [])
    _write(os.path.join(root, "audit/outcomes.csv"), fc.OUTCOME_COLUMNS,
           [dict(qid=q, outcome="1", resolved_on="2026-12-21", resolver="audit", evidence="e") for q in "AB"])
    rows, summary = fc.adjustments(root)
    by = {r["qid"]: r for r in rows}
    assert by["A"]["adjustment"] == pytest.approx(0.3) and by["A"]["direction"] == "toward the outcome"
    assert by["B"]["direction"] == "away from the outcome"
    assert by["A"]["blend_brier"] == pytest.approx(0.3025) and by["B"]["blend_brier"] == pytest.approx(0.4225)
    s = summary[0]
    assert s["author"] == "research" and s["n"] == 2 and s["releases"] == 1
    assert s["w_star"] == pytest.approx((0.3 * 0.7 - 0.3 * 0.5) / 0.18)     # 1/3: shrink the moves
    assert s["share_toward"] == pytest.approx(0.5) and s["verdict"].startswith("no conclusion")
    # from ADJ_RULE_ON, a forecast on a baselined question needs a mention in the chat's notes
    regs = {"research": [_r17("C", stated="2026-12-21T00:00Z", bp="0.4")], "audit": []}
    cal = _parsed([_cal(qids="C", baselines="base_rate")])
    assert len(fc.check_adjustment_notes(root, regs, cal)) == 1
    os.makedirs(os.path.join(root, "forecasts"), exist_ok=True)
    open(os.path.join(root, "forecasts", "notes_2026-12-21.md"), "w").write("C: base rate 0.40, +0.10 because ...")
    assert fc.check_adjustment_notes(root, regs, cal) == []
