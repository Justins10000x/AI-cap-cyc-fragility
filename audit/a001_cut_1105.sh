#!/usr/bin/env bash
# A001 (v3.1 headline): rerun src/nvda_valuation.py on snapshot 20261202 with every *_us_d.csv cut at
# 2026-11-05, the last close in the original v3.1 run (data from that run was never snapshotted).
# Writes only under $HOME/audit_scratch. Expected: P/S p = 0.202, price control p = 0.068.
set -e; S=$HOME/audit_scratch
rm -rf $S/data_cut1105 $S/repo_cut; cp -r $S/repo/data $S/data_cut1105; rm -rf $S/data_cut1105/snapshots
for f in $S/data_cut1105/*_us_d.csv; do awk -F, 'NR==1 || $1<="2026-11-05"' $f > $f.tmp && mv $f.tmp $f; done
mkdir -p $S/repo_cut/results && cp -r $S/repo/src $S/repo_cut/
cd $S/repo_cut && DATA_DIR=$S/data_cut1105 MPLBACKEND=Agg ~/auditenv/bin/python src/nvda_valuation.py 2>&1 | grep -E "GSADF|Control|T="
