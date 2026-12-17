"""
import_blind.py -- the R023 copy step: bring the blind forecaster's register into the repo.

The founder runs it after each blind-chat session and before the next release:
    python3 src/import_blind.py ~/Desktop/AI-ccf-blind/register.csv
    python3 src/stamp.py make        # then: ots stamp forecasts/stamps/<file>.txt, commit, push

The copy is append-only. Every row already in blind/register.csv must still be in the new file,
unchanged, or nothing is copied: a stamped blind row can never be edited or removed. Rows the
scorer will reject (unknown qid, stated after the deadline) are still copied, so the record shows
them; `python3 src/forecasts.py check` lists them as warnings.
"""
from __future__ import annotations
import csv
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(ROOT, "blind", "register.csv")
COLUMNS = ["qid", "author", "stated_at_utc", "probability", "sources", "notes"]


def rows(path: str) -> list:
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        if r.fieldnames != COLUMNS:
            raise SystemExit(f"{path}: columns must be exactly {COLUMNS}, found {r.fieldnames}")
        return [tuple(x[c] for c in COLUMNS) for x in r]


def copy(src: str, dest: str = DEST) -> int:
    new = rows(src)
    old = rows(dest) if os.path.exists(dest) else []
    missing = [r for r in old if r not in new]
    if missing:
        raise SystemExit(f"refused: {len(missing)} row(s) already in {dest} are changed or gone in {src}, "
                         f"e.g. {missing[0][:3]}. Blind rows are never edited; add new rows instead.")
    if any(r[1] != "blind" for r in new):
        raise SystemExit("refused: every row's author must be blind")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copyfile(src, dest)
    return len(new) - len(old)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    n = copy(os.path.expanduser(sys.argv[1]))
    print(f"copied: {n} new row(s) -> {DEST}. Next: python3 src/forecasts.py check, then python3 src/stamp.py make")
