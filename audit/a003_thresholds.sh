#!/usr/bin/env bash
# A003 (part 1, no git): print every threshold constant in src/watchlist.py next to the
# threshold wording in WATCHLIST.md, for a side-by-side read. Run from the repo root (read-only).
grep -nE "^[A-Z0-9_ ,]+= " src/watchlist.py | grep -vE "ROOT|DATA|HYPERSCALERS|_ON ="
echo "---- WATCHLIST.md 'trips when' cells"
grep -E "^\| (T[0-9]|C1|E[12]|S[1-4]|M[12]|H[1-4])" WATCHLIST.md | awk -F'|' '{print $2 "|" $4}'
