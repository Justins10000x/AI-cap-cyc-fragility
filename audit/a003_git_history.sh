#!/usr/bin/env bash
# A003 (part 2): FOR THE FOUNDER TO RUN on the Mac, from the repo root. Read-only git commands only
# (log/show; nothing is staged, committed or changed). The audit chat does not run git.
# Output goes to audit/a003_git_history.txt, which the audit chat reads next session to check that
# no threshold, stated probability or prediction changed after its data was seen.
set -e
OUT=audit/a003_git_history.txt
{
  echo "# generated $(date -u +%FT%TZ) by audit/a003_git_history.sh"
  for f in WATCHLIST.md src/watchlist.py PREDICTIONS_nvda_q3fy27.md SCORECARD.md DECISIONS.md \
           experiments/log.csv data_manifests/20261202.json src/history.py src/market.py; do
    echo; echo "================ COMMITS: $f"
    git --no-pager log --follow --date=iso-strict --format='%h %ad %an | %s' -- "$f"
  done
  echo; echo "================ FULL PATCHES (WATCHLIST.md, src/watchlist.py, PREDICTIONS, SCORECARD)"
  git --no-pager log -p --date=iso-strict --format='@@@ %h %ad %an | %s' -- \
      WATCHLIST.md src/watchlist.py PREDICTIONS_nvda_q3fy27.md SCORECARD.md
} > "$OUT"
echo "wrote $OUT ($(wc -l < "$OUT") lines)"
