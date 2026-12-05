#!/usr/bin/env bash
# A008: for each committed results/*.csv and *.png, list the src/ files that mention its name
# (a writer must mention it). "NONE" = no script in src/ can have produced it. Run from repo root.
for f in results/*.csv results/*.png; do
  b=$(basename "$f"); stem="${b%.*}"
  w=$(grep -lE "${stem}" src/*.py 2>/dev/null | xargs -n1 basename 2>/dev/null | tr '\n' ' ')
  printf '%-36s %s\n' "$b" "${w:-NONE}"
done
