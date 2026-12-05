#!/usr/bin/env bash
# A008: for each headline number in README.md, report whether any script log (stdout of src/*.py
# on snapshot 20261202) prints it. "absent" = no committed script prints that exact token today
# (it may still be derivable by hand from a printed table; each absent one is then checked by hand).
L="$HOME/audit_scratch/logs"
while IFS='|' read -r tok claim; do
  [ -z "$tok" ] && continue
  hits=$(grep -lF -- "$tok" "$L"/*.log 2>/dev/null | xargs -n1 basename 2>/dev/null | tr '\n' ' ')
  printf '%-10s | %-55s | %s\n' "$tok" "$claim" "${hits:-ABSENT}"
done <<'LIST'
0.82|CoreWeave DD with leases
2.99|Oracle DD with leases
0.91|CoreWeave DD
3.30|Oracle DD
2.78|absorption shift
$47.5B|CoreWeave debt
79%|share of CoreWeave debt due/new within a year
$332B|Oracle OpenAI backlog
4.6|Oracle backlog x revenue
$218B|Microsoft OpenAI backlog floor
0.88|CoreWeave DD after shock
$28B|Nvidia second round
5.5|H1 median lead
3.19|revenue per $ capital 2021
1.51|revenue per $ capital now
$741B|Nvidia FY28 guide
$1.4T|capex needed
0.80|Nvidia cash conversion
$279B|Nvidia commitments
$1,618B|capital five
$687B|capital 2y ago
13.2%|return if profit grows same
$82B|locked-in depreciation
+47%|depreciation growth
116%|capex/OCF
$563B|liquid funds
$540B|long-term debt five
$856B|OpenAI compute
$840B|OpenAI revenue 2026-30
$156B|OpenAI must raise
$520B|OpenAI at 50% growth
$186B|suppliers sell less
$99B|Nvidia deployed exposure
66%|Nvidia exposure share
$31B|Nvidia new money six months
$36B|AI cloud commitments
$47.9B|private stakes
$108.5B|guarantees
23%|investment gains share of pretax
$35.6B|CoreWeave debt (Nov)
0.20|NVDA P/S GSADF p
0.068|NVDA price same window p
64th|NVDA P/S percentile
LIST
