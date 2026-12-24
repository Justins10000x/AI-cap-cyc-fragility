"""R009 must-pass item 2 (audit/r009_lr_update_acceptance.md), plus the table checks and block states."""
import pytest

import blocks as bk
import lr_update as lu

BMAP = [dict(block="B1", state_list=["stress", "neither"], light_list=["T1a"]),
        dict(block="B10", state_list=["stress", "neither", "easing"], light_list=["M2", "Y1"])]


def _tables(b1=((0.1, 0.3, 0.4), (0.9, 0.7, 0.6)), b10=((0.1, 0.3, 0.6), (0.6, 0.5, 0.3), (0.3, 0.2, 0.1))):
    t = {}
    for v in lu.VARIANTS:
        t[("B1", v)] = dict(zip(["stress", "neither"], b1))
        t[("B10", v)] = dict(zip(["stress", "neither", "easing"], b10))
    return t


def test_all_no_reading_returns_the_prior_exactly():
    for prior in lu.PRIORS.values():
        r = lu.run(_tables(), {"B1": "no_reading", "B10": "no_reading"}, prior)
        assert all(r["central"][i] == pytest.approx(prior[i], abs=1e-12) for i in range(3))


def test_equal_likelihoods_return_the_prior_and_posteriors_sum_to_one():
    t = _tables(b1=((0.5, 0.5, 0.5), (0.5, 0.5, 0.5)))
    r = lu.run(t, {"B1": "stress", "B10": "no_reading"}, lu.PRIORS["research"])
    assert r["central"] == pytest.approx(lu.PRIORS["research"])
    r = lu.run(_tables(), {"B1": "stress", "B10": "easing"}, lu.PRIORS["audit"])
    for k in (*lu.VARIANTS, "corner F1", "corner F2", "corner F3", "central, top 3 blocks"):
        assert sum(r[k]) == pytest.approx(1.0)


def test_the_four_to_one_cap_binds():
    l = lu.capped((0.1, 0.3, 0.6))                         # 6 : 1 between F3 and F1
    assert lu.max_ratio(l) == pytest.approx(4.0) and l[1] == 0.3 and l[2] == 0.6
    r = lu.run(_tables(), {"B1": "no_reading", "B10": "stress"}, (1 / 3, 1 / 3, 1 / 3))
    assert r["central"][2] / r["central"][0] == pytest.approx(4.0)


def test_recompute_from_prior_counts_a_persistent_state_once():
    t, s = _tables(), {"B1": "stress", "B10": "stress"}
    first = lu.run(t, s, lu.PRIORS["research"])["central"]
    second = lu.run(t, s, lu.PRIORS["research"])["central"]         # the same states a month later
    assert first == second


def test_table_checks():
    good = _tables()
    assert lu.check_tables(good, BMAP) == []
    bad = _tables(b1=((0.1, 0.3, 0.4), (0.8, 0.7, 0.6)))           # F1 column sums to 0.9
    assert any("sums to" in e for e in lu.check_tables(bad, BMAP))
    wrong = _tables(b10=((0.1, 0.6, 0.3), (0.6, 0.2, 0.3), (0.3, 0.2, 0.4)))  # credit stress favours F2; easing F3
    text = " ".join(lu.check_tables(wrong, BMAP))
    assert "favour F3 over F2" in text and "must favour F1" in text
    # a block that starts in stress needs a stress_more state
    assert any("should be" in e for e in lu.check_tables(good, BMAP, start={"B10": ("stress", 1)}))


def test_top_blocks_and_uninformative_flag():
    t = _tables(b1=((0.5, 0.52, 0.5), (0.5, 0.48, 0.5)))
    assert lu.top_blocks(t, 1) == ["B10"]
    rep = lu.block_report(t, {"B1": "stress", "B10": "easing"}).set_index("block")
    assert rep.loc["B1", "uninformative"] and not rep.loc["B10", "uninformative"]


def test_log_score_of_tables():
    t = _tables()
    path = [{"B1": "stress", "B10": "stress"}, {"B1": "neither", "B10": "no_reading"}]
    import math
    assert lu.log_score(t, path, "F3") == pytest.approx(math.log(0.4) + math.log(0.6) + math.log(0.6))


def test_block_states_from_light_states():
    m = {b["block"]: b for b in bk.read_map()}
    lights = {"T6a": "neither", "T9": "neither", "M2": "stress", "Y1": "neither", "Y8": "easing"}
    assert bk.block_state(m["B10"], lights) == ("stress", 1)                  # stress beats easing
    assert bk.block_state(m["B10"], {**lights, "M2": "neither"}) == ("easing", 0)
    h = {"H1": "stress", "H2": "stress", "H3": "neither", "H4": "neither"}
    assert bk.block_state(m["B8"], h) == ("no_reading", 2)                    # ruled out on 23 Dec 2026 (A038)
    ruled, bk.RULED_OUT = bk.RULED_OUT, set()
    try:
        assert bk.block_state(m["B8"], h) == ("on_2plus", 2)
    finally:
        bk.RULED_OUT = ruled
    assert bk.block_state(m["B14"], {"Y5": "no_reading"}) == ("no_reading", 0)
    assert bk.block_state(m["B5"], {"T5": "neither", "X3": "easing", "X4": "neither"}) == ("neither", 0)


def test_every_light_is_in_exactly_one_block():
    import pandas as pd, os
    codes = []
    for f in ("watchlist_status.csv", "watchlist_easing.csv", "watchlist_structure.csv"):
        codes += pd.read_csv(os.path.join(bk.ROOT, "results", f)).code.tolist()
    codes = [c for c in codes if c not in ("X5", "T6")] + ["T6a", "T6b"]
    placed = [l for b in bk.read_map() for l in b["light_list"]]
    assert not set(placed) & bk.NOT_YET_IN_A_BLOCK
    assert sorted(placed) == sorted(set(codes) - bk.NOT_YET_IN_A_BLOCK)


def test_a_block_with_no_new_reading_since_the_start_reads_no_reading(monkeypatch):
    now = {"M1": ("stress", "+2.93 (2026-12-07)")}
    monkeypatch.setattr(bk, "light_states", lambda root=None, with_latest=False:
                        now if with_latest else {k: v[0] for k, v in now.items()})
    get = lambda **kw: bk.block_states(bk.ROOT, **kw).set_index("block").loc["B9", "state"]
    assert get(start={"B9": ("stress", 1)}, start_latest={"M1": "+2.93 (2026-12-07)"}) == "no_reading"
    assert get(start={"B9": ("stress", 1)}, start_latest={"M1": "+2.10 (2026-12-01)"}) == "stress"


def test_a_market_reading_dated_before_the_start_is_no_reading(monkeypatch):
    # B14 (audit session 15): Y5's first reading, the 30 Nov month-end, predates the 13 Dec start
    now = {"Y5": ("neither", "average -12.3% vs NAV (2026-11-30; ARCC, OBDC, BXSL)"),
           "T5": ("stress", "ORCL -3.9% (2026-11-30)"), "X3": ("easing", "x"), "X4": ("easing", "y")}
    monkeypatch.setattr(bk, "light_states", lambda root=None, with_latest=False:
                        now if with_latest else {k: v[0] for k, v in now.items()})
    get = lambda day, blk: bk.block_states(bk.ROOT, start={}, start_latest={"Y5": "nan", "T5": "ORCL +1.0% (2026-08-31)"},
                                           start_day=day).set_index("block").loc[blk, "state"]
    assert get("2026-12-13", "B14") == "no_reading"
    assert get("2026-11-15", "B14") == "neither"          # dated after the start: counts
    assert get("2026-12-13", "B5") == "stress"            # a filing-based light: the date test does not apply
    assert bk.latest_start_day() == "2026-12-13"


def test_a_block_seen_before_sealing_is_neutral_in_the_headline():
    t, s = _tables(), {"B1": "stress", "B10": "stress"}
    seen = lu.run(t, s, lu.PRIORS["audit"], seen={"B1"})
    without = lu.run(t, {"B1": "no_reading", "B10": "stress"}, lu.PRIORS["audit"])
    full = lu.run(t, s, lu.PRIORS["audit"])
    assert seen["central"] == pytest.approx(without["central"])
    assert seen["central, with seen blocks"] == pytest.approx(full["central"])
    assert lu.SEEN_BEFORE_SEALING["audit"] == {"B5"} and lu.SEEN_BEFORE_SEALING["research"] == set()


def test_a_policy_caused_change_adds_a_policy_neutral_line(tmp_path):
    t, s = _tables(), {"B1": "stress", "B10": "stress"}
    r = lu.run(t, s, lu.PRIORS["research"], policy={"B1"})
    without = lu.run(t, {"B1": "no_reading", "B10": "stress"}, lu.PRIORS["research"])
    assert r["central, policy-neutral"] == pytest.approx(without["central"])
    assert r["central"] == pytest.approx(lu.run(t, s, lu.PRIORS["research"])["central"])     # the headline is unchanged
    assert "central, policy-neutral" not in lu.run(t, s, lu.PRIORS["research"])
    import trips
    (tmp_path / "reported").mkdir()
    (tmp_path / "reported" / "trips.csv").write_text(
        ",".join(trips.COLUMNS) + "\n2026-12-18,T5,r,policy,q,c,research,2026-12-22,,,\n2026-12-03,M1,r,market,q,c,research,2026-12-22,,,\n")
    bmap = bk.read_map()
    assert trips.policy_blocks(bmap, "2026-12-13", str(tmp_path)) == {"B5"}
    assert trips.policy_blocks(bmap, "2026-12-20", str(tmp_path)) == set()          # before the start: not a change


def test_half_weight_is_the_square_root_of_the_evidence_and_leaves_the_headline_alone():
    t = {("B1", v): {"stress": (0.1, 0.2, 0.4), "neither": (0.9, 0.8, 0.6)} for v in lu.VARIANTS}
    r = lu.run(t, {"B1": "stress"}, (0.5, 0.25, 0.25))
    w = [0.5 * 0.1, 0.25 * 0.2, 0.25 * 0.4]; h = [0.5 * 0.1 ** 0.5, 0.25 * 0.2 ** 0.5, 0.25 * 0.4 ** 0.5]
    assert r["central"] == pytest.approx([x / sum(w) for x in w]) and r["central, half weight"] == pytest.approx([x / sum(h) for x in h])
