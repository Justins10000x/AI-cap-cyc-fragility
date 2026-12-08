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
