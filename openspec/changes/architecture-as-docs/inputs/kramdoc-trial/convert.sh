#!/bin/sh
# usage (inside the container): sh convert.sh <outdir> [kramdoc options...]
out=$1
shift
cd /work/in || exit 1
find . -name '*.md' | sort | while read -r f; do
  t=/work/$out/${f%.md}.adoc
  mkdir -p "$(dirname "$t")"
  echo "== $f"
  kramdoc "$@" -o "$t" "$f"
done
