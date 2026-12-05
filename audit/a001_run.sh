#!/usr/bin/env bash
# A001 runner: run one or more src scripts in the scratch repo, log exit code + time.
# Usage: a001_run.sh "script.py args" ...
cd "$HOME/audit_scratch/repo" || exit 1
PY="$HOME/auditenv/bin/python"
export MPLBACKEND=Agg
for cmd in "$@"; do
  s=$(date +%s)
  $PY src/$cmd > "$HOME/audit_scratch/logs/$(echo $cmd | tr ' /' '__').log" 2>&1
  rc=$?
  echo "$cmd | exit $rc | $(( $(date +%s) - s ))s" | tee -a "$HOME/audit_scratch/logs/runs.txt"
done
