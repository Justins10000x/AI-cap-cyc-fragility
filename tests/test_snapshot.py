"""Tests for src/snapshot.py (temporary folders only)."""
import json, os

import snapshot as sn


def _data(tmp_path):
    d = tmp_path / "data"; (d / "filings").mkdir(parents=True)
    (d / "a.csv").write_text("x,1\n"); (d / "filings" / "b.htm").write_text("<p>hi</p>")
    return str(d), str(tmp_path / "manifests")


def test_make_copies_and_writes_tracked_manifest(tmp_path):
    d, m = _data(tmp_path)
    label = sn.make("20261202", "test", d, m)
    assert label == "20261202"
    assert os.path.exists(os.path.join(d, "snapshots", label, "filings", "b.htm"))
    man = json.load(open(os.path.join(m, f"{label}.json")))
    assert set(man["files"]) == {"a.csv", os.path.join("filings", "b.htm")} and man["n_files"] == 2
    assert sn.verify(label, d, m) == []


def test_snapshots_are_never_overwritten_and_excluded_from_data(tmp_path):
    d, m = _data(tmp_path)
    assert sn.make("20261202", "", d, m) == "20261202"
    assert sn.make("20261202", "", d, m) == "20261202-2"          # same day: new label, old one intact
    assert all(not f.startswith("snapshots") for f in sn.data_files(d))


def test_verify_catches_changes_and_current_identifies_the_match(tmp_path):
    d, m = _data(tmp_path)
    label = sn.make("20261202", "", d, m)
    assert sn.current(d, m) == label
    open(os.path.join(d, "a.csv"), "a").write("y,2\n")            # data/ moves on
    assert sn.current(d, m) is None
    open(os.path.join(d, "snapshots", label, "a.csv"), "a").write("tamper\n")
    assert sn.verify(label, d, m) == ["changed: a.csv"]


def test_fund_files_do_not_count_as_market_data(tmp_path):
    d, m = _data(tmp_path)
    sn.make("20261202", "", d, m)
    os.makedirs(os.path.join(d, "nport"))
    open(os.path.join(d, "nport", "2026q3_nport.zip"), "w").write("big")
    assert sn.current(d, m) == "20261202"


def test_a_filing_downloaded_again_is_the_same_filing(tmp_path):
    import snapshot as s
    page = lambda k: b"<html><body><p>10-Q</p><script type=\"text/javascript\" src=\"/" + k * 30 + b"\"></script></body></html>\n"
    a, b, c = (tmp_path / n for n in ("a.htm", "b.htm", "c.htm"))
    a.write_bytes(page(b"x")); b.write_bytes(page(b"y")); c.write_bytes(page(b"y").replace(b"10-Q", b"10-K"))
    A, B, C = (s.entry(str(f)) for f in (a, b, c))
    assert A["sha256"] != B["sha256"] and A["content_sha256"] == B["content_sha256"] != C["content_sha256"]
    j = tmp_path / "x.json"; j.write_text("{}")
    assert "content_sha256" not in s.entry(str(j))
