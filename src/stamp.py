"""stamp.py -- external timestamps for the pre-registration record (OpenTimestamps).

A digest lists a SHA-256 for every pre-registration file, and one for every row of the forecast
registers. The founder stamps the digest with OpenTimestamps (`ots stamp <digest>`), which anchors
its hash in the Bitcoin blockchain. Anyone can then check that each file and each row existed by
that time, without trusting git or GitHub. Rows are hashed one by one, so registers can keep
growing: `verify` checks that no row in any stamped digest has since been edited or deleted.
Standard library only.

    python src/stamp.py make      # writes forecasts/stamps/<UTC time>.txt; then run `ots stamp` on it
    python src/stamp.py verify    # stamped rows unchanged? proofs present? (--ots also runs `ots verify`)
"""
import csv
import glob
import hashlib
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone

REGISTERS = ["forecasts/register.csv", "audit/register.csv", "blind/register.csv"]
WATCHED = ["WATCHLIST.md", "HYPOTHESES.md", "PREDICTIONS_*.md", "forecasts/README.md",
           "forecasts/register.csv", "audit/register.csv", "blind/register.csv",
           "forecasts/a1_prints/*.json"]      # A1's frozen first values (X038): never edited or deleted
# The blind register (R023) may hold several rows per qid (only the first valid one is scored), so
# its rows are keyed by qid@stated_at_utc.
MULTI_ROW = {"blind/register.csv"}
STAMPS = os.path.join("forecasts", "stamps")


def sha256_file(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_register(path: str) -> tuple[list, dict]:
    """Columns in file order, and rows keyed by (qid, author); in a multi-row register by
    (qid@stated_at_utc, author). Duplicate keys are an error."""
    multi = any(path.replace(os.sep, "/").endswith(m) for m in MULTI_ROW)
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols, rows = list(reader.fieldnames or []), {}
        for r in reader:
            qid = r["qid"].strip() + (f"@{r['stated_at_utc'].strip()}" if multi else "")
            key = (qid, r["author"].strip())
            if key in rows:
                raise SystemExit(f"{path}: duplicate row {key}")
            rows[key] = r
    return cols, rows


def line_hashes(path: str) -> list:
    """Short hashes of a file's non-blank lines, in order (64 bits each: ample to detect edits)."""
    with open(path, encoding="utf-8") as f:
        return [hashlib.sha256(l.rstrip("\r\n").encode("utf-8")).hexdigest()[:16] for l in f if l.strip()]


def first_missing(stamped: list, current: list) -> int | None:
    """Index of the first stamped line not found, in order, among the current lines; None if every
    stamped line is still there (lines may have been inserted around them)."""
    it = iter(current)
    for k, h in enumerate(stamped):
        if not any(h == c for c in it):
            return k
    return None


def row_hash(row: dict, cols: list) -> str:
    """Hash of the fields that existed when the row was stamped. A column added later doesn't
    change it; any edit to a stamped field does."""
    canon = "\x1f".join(f"{c}={(row.get(c) or '').strip()}" for c in cols)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def make(root: str = ".", now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    lines = ["# Pre-registration digest: AI-capital-cycle-fragility",
             f"made_at_utc {now.strftime('%Y-%m-%dT%H:%M:%SZ')}",
             "# Check: `python src/stamp.py verify`, then `ots verify` on this file's .ots proof."]
    for pattern in WATCHED:
        for p in sorted(glob.glob(os.path.join(root, pattern))):
            rel = os.path.relpath(p, root)
            lines.append(f"file {sha256_file(p)} {os.path.getsize(p)} {rel}")
            if rel not in REGISTERS:            # registers are checked row by row instead
                lines.append(f"lines {rel} {','.join(line_hashes(p))}")
    for reg in REGISTERS:
        p = os.path.join(root, reg)
        if not os.path.exists(p):
            continue
        cols, rows = read_register(p)
        lines.append(f"columns {reg} {','.join(cols)}")
        for (qid, author), r in rows.items():
            if " " in qid or " " in author:
                raise SystemExit(f"{reg}: spaces are not allowed in qid/author ({qid!r}, {author!r})")
            lines.append(f"row {row_hash(r, cols)} {reg} {qid} {author}")
    out = os.path.join(root, STAMPS)
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, now.strftime("%Y%m%dT%H%M%SZ") + ".txt")
    if os.path.exists(path):
        raise SystemExit(f"{path} exists; digests are never overwritten")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path


def file_status(path: str, sha: str, size: int | None) -> str:
    """'unchanged', 'appended' (the stamped bytes are still the file's start), 'changed' or 'deleted'."""
    if not os.path.exists(path):
        return "deleted"
    data = open(path, "rb").read()
    if hashlib.sha256(data).hexdigest() == sha:
        return "unchanged"
    if size is not None and len(data) >= size and hashlib.sha256(data[:size]).hexdigest() == sha:
        return "appended"
    return "changed"


def verify(root: str = ".") -> tuple[list, list, list]:
    """(problems, digests, file_changes).
    A problem is (digest, register, qid, author, 'edited' | 'deleted'): a stamped row changed.
    A file change is (digest, path, 'appended' | 'changed' | 'deleted'). Prose files legitimately get
    dated notes, so these are warnings, not failures. But where a digest also stamped the file line by
    line (audit refinement, 8 Dec), a stamped line that is changed or deleted is a hard problem:
    (digest, path, 'line N', '', 'changed or deleted'). Inserted lines are fine."""
    problems, digests, files, cache = [], [], [], {}
    for d in sorted(glob.glob(os.path.join(root, STAMPS, "*.txt"))):
        cols = {}
        n_rows = 0
        for line in open(d, encoding="utf-8"):
            parts = line.split()
            if parts and parts[0] == "lines":
                path = os.path.join(root, parts[1])
                stamped = parts[2].split(",") if len(parts) > 2 else []
                if not os.path.exists(path):
                    problems.append((os.path.basename(d), parts[1], "file", "", "deleted"))
                else:
                    k = first_missing(stamped, line_hashes(path))
                    if k is not None:
                        problems.append((os.path.basename(d), parts[1], f"line {k + 1}", "", "changed or deleted"))
                continue
            if parts and parts[0] == "file":
                sha, size, path = (parts[1], int(parts[2]), parts[3]) if len(parts) == 4 else (parts[1], None, parts[2])
                st = file_status(os.path.join(root, path), sha, size)
                if st != "unchanged":
                    files.append((os.path.basename(d), path, st))
                continue
            if not parts or parts[0] not in ("columns", "row"):
                continue
            if parts[0] == "columns":
                cols[parts[1]] = parts[2].split(",")
                continue
            _, h, reg, qid, author = parts
            n_rows += 1
            if reg not in cache:
                p = os.path.join(root, reg)
                cache[reg] = read_register(p)[1] if os.path.exists(p) else {}
            r = cache[reg].get((qid, author))
            if r is None:
                problems.append((os.path.basename(d), reg, qid, author, "deleted"))
            elif row_hash(r, cols[reg]) != h:
                problems.append((os.path.basename(d), reg, qid, author, "edited"))
        digests.append((os.path.basename(d), n_rows, os.path.exists(d + ".ots")))
    return problems, digests, files


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "verify"
    if cmd == "make":
        path = make()
        rel = os.path.relpath(path)
        print(f"wrote {rel}\nnext, on the Mac:  ots stamp {rel}   (then commit the .ots file)")
    elif cmd == "verify":
        problems, digests, files = verify()
        for name, n, has_proof in digests:
            print(f"{name}: {n} rows, proof {'present' if has_proof else 'MISSING (run ots stamp)'}")
            if has_proof and "--ots" in sys.argv:
                if shutil.which("ots"):
                    subprocess.run(["ots", "verify", os.path.join(STAMPS, name + ".ots")])
                else:
                    print("  `ots` not installed: pip install opentimestamps-client")
        for name, path, st in files:
            if st != "appended":
                print(f"note: {path} {st} since {name}; review the git diff (dated notes only)")
        for p in problems:
            print("STAMPED ROW CHANGED:", *p)
        print("all stamped rows unchanged" if not problems else f"{len(problems)} stamped rows changed")
        sys.exit(1 if problems else 0)
    else:
        raise SystemExit(__doc__)
