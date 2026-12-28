"""
snapshot.py -- frozen, hash-verified copies of data/, so every result can name the data it used.

Why: each download overwrites data/. Without snapshots, a write-up computed on an older download
cannot be reproduced exactly (found in the 4 Dec 2026 audit).

Layout:
    data/snapshots/<label>/            a frozen copy of data/ (git-ignored, stays on the Mac)
    data/snapshots/<label>/MANIFEST.json
    data_manifests/<label>.json        the same manifest, tracked in git: proof of what each file was

A snapshot is never edited. To fix data, download again and make a new snapshot.
Every write-up names the snapshot its numbers came from ("data snapshot 20261202").

Usage (repo root; standard library only, so any python3 works):
    python src/snapshot.py make [--label YYYYMMDD] [--note "..."]   freeze data/ now
    python src/snapshot.py register DIR --label L --note "..."      manifest for an existing folder
    python src/snapshot.py verify LABEL                              re-hash a snapshot
    python src/snapshot.py current                                   which snapshot data/ matches
    python src/snapshot.py list
fetch_data.py calls `make` automatically after every download.
"""
from __future__ import annotations
import argparse, datetime as dt, hashlib, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"snapshots", "__pycache__", "nport", "markets", "booms"}   # nport: large SEC fund files with checksums of their own (bond_holders.py);
                                                             # markets: betting prices, a dated log kept in forecasts/market_prices.csv


def paths(data_dir: str | None = None, manifest_dir: str | None = None) -> tuple[str, str, str]:
    data = data_dir or os.environ.get("DATA_DIR", os.path.join(ROOT, "data"))
    return data, os.path.join(data, "snapshots"), manifest_dir or os.path.join(ROOT, "data_manifests")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# The SEC's site adds a script to the end of every page it serves, and its address changes with each download (audit A047, which found the pattern).
SEC_SCRIPT = re.compile(rb'<script[^>]*src="/[^"]{20,}"[^>]*>\s*</script>(?=\s*</body>\s*</html>\s*$)', re.I)


def content_sha256(path: str) -> str | None:
    """For a saved SEC page, the hash without that script: the one that can be repeated on another day. None for any other file."""
    if not path.endswith((".htm", ".html")):
        return None
    with open(path, "rb") as f:
        return hashlib.sha256(SEC_SCRIPT.sub(b"", f.read())).hexdigest()


def entry(path: str) -> dict:
    """sha256 is of the file as saved, which shows whether our copy has been altered. content_sha256 says whether two copies hold the same filing."""
    e = dict(sha256=sha256(path), bytes=os.path.getsize(path))
    c = content_sha256(path)
    return dict(e, content_sha256=c) if c else e


def data_files(base: str) -> list[str]:
    """Relative paths of every data file under base, excluding snapshots/ and hidden files."""
    out = []
    for d, dirs, files in os.walk(base):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not x.startswith("."))
        for f in sorted(files):
            if not f.startswith(".") and f != "MANIFEST.json":
                out.append(os.path.relpath(os.path.join(d, f), base))
    return sorted(out)


def manifest_for(base: str, label: str, note: str = "") -> dict:
    files = {r: entry(os.path.join(base, r)) for r in data_files(base)}
    return dict(label=label, created=dt.datetime.now().isoformat(timespec="seconds"), note=note,
                n_files=len(files), total_bytes=sum(v["bytes"] for v in files.values()), files=files)


def _write(man: dict, snap_dir: str, manifest_dir: str) -> None:
    os.makedirs(manifest_dir, exist_ok=True)
    for p in (os.path.join(snap_dir, "MANIFEST.json"), os.path.join(manifest_dir, f"{man['label']}.json")):
        with open(p, "w") as f:
            json.dump(man, f, indent=1, sort_keys=True)


def make(label: str | None = None, note: str = "", data_dir: str | None = None,
         manifest_dir: str | None = None) -> str:
    """Copy data/ into data/snapshots/<label>/ and write its manifest. A label already used gets
    a -2, -3 ... suffix; an existing snapshot is never overwritten."""
    data, snaps, mans = paths(data_dir, manifest_dir)
    base = label or dt.date.today().strftime("%Y%m%d")
    label, k = base, 2
    while os.path.exists(os.path.join(snaps, label)) or os.path.exists(os.path.join(mans, f"{label}.json")):
        label, k = f"{base}-{k}", k + 1
    dest = os.path.join(snaps, label)
    for r in data_files(data):
        os.makedirs(os.path.dirname(os.path.join(dest, r)), exist_ok=True)
        shutil.copy2(os.path.join(data, r), os.path.join(dest, r))
    _write(manifest_for(dest, label, note), dest, mans)
    return label


def register(folder: str, label: str, note: str = "", manifest_dir: str | None = None) -> dict:
    """Write a manifest for an existing snapshot folder (e.g. files recovered from elsewhere)."""
    _, _, mans = paths(None, manifest_dir)
    if os.path.exists(os.path.join(mans, f"{label}.json")):
        raise FileExistsError(f"manifest {label} already exists")
    man = manifest_for(folder, label, note)
    _write(man, folder, mans)
    return man


def verify(label: str, data_dir: str | None = None, manifest_dir: str | None = None) -> list[str]:
    """Problems found re-hashing a snapshot against its tracked manifest (empty list = intact)."""
    data, snaps, mans = paths(data_dir, manifest_dir)
    man = json.load(open(os.path.join(mans, f"{label}.json")))
    folder = os.path.join(snaps, label)
    problems = []
    present = set(data_files(folder)) if os.path.isdir(folder) else set()
    for r, meta in man["files"].items():
        p = os.path.join(folder, r)
        if r not in present:
            problems.append(f"missing: {r}")
        elif sha256(p) != meta["sha256"]:
            problems.append(f"changed: {r}")
    problems += [f"extra: {r}" for r in sorted(present - set(man["files"]))]
    return problems


def is_manifest(name: str) -> bool:
    """A snapshot's own list is named by its date. Other downloads leave lists here too (booms_<date>.json)."""
    return name.endswith(".json") and name[:8].isdigit()


def current(data_dir: str | None = None, manifest_dir: str | None = None) -> str | None:
    """Label of the newest snapshot whose files match data/ now, or None. A filing downloaded again matches if only the SEC's script differs."""
    data, _, mans = paths(data_dir, manifest_dir)
    if not os.path.isdir(mans):
        return None
    now = {r: entry(os.path.join(data, r)) for r in data_files(data)}
    same = lambda a, b: a["sha256"] == b["sha256"] or ("content_sha256" in b and a.get("content_sha256") == b["content_sha256"])
    for f in sorted(os.listdir(mans), reverse=True):
        if is_manifest(f):
            man = json.load(open(os.path.join(mans, f)))
            if man["files"].keys() == now.keys() and all(same(now[r], m) for r, m in man["files"].items()):
                return man["label"]
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="frozen, hash-verified copies of data/")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make"); m.add_argument("--label"); m.add_argument("--note", default="")
    r = sub.add_parser("register"); r.add_argument("folder"); r.add_argument("--label", required=True)
    r.add_argument("--note", default="")
    v = sub.add_parser("verify"); v.add_argument("label")
    sub.add_parser("current"); sub.add_parser("list")
    a = ap.parse_args()
    if a.cmd == "make":
        print(f"snapshot {make(a.label, a.note)} written")
    elif a.cmd == "register":
        man = register(a.folder, a.label, a.note)
        print(f"manifest {a.label}: {man['n_files']} files, {man['total_bytes'] / 1e6:.1f} MB")
    elif a.cmd == "verify":
        p = verify(a.label)
        print("intact" if not p else "\n".join(p))
        return 1 if p else 0
    elif a.cmd == "current":
        print(current() or "data/ matches no snapshot (run: python src/snapshot.py make)")
    else:
        mans = paths()[2]
        for f in sorted(os.listdir(mans)) if os.path.isdir(mans) else []:
            if is_manifest(f):
                x = json.load(open(os.path.join(mans, f)))
                print(f"{x['label']:20s} {x['n_files']:4d} files {x['total_bytes'] / 1e6:7.1f} MB  {x['note']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
