#!/bin/sh
# List or delete done specs. usage: sh scripts/prune-specs.sh [--delete]
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
SPECS="$ROOT/docs/specs"
DELETE=0
[ "${1:-}" = "--delete" ] && DELETE=1

if [ ! -d "$SPECS" ]; then
  echo "no specs directory"
  exit 0
fi

found=0
for spec in "$SPECS"/*.md; do
  [ -f "$spec" ] || continue
  [ "$(basename "$spec")" = "README.md" ] && continue
  grep -q '^Status: done' "$spec" || continue
  found=$((found + 1))
  echo "$spec"
  if [ "$DELETE" -eq 1 ]; then
    log="${spec%.md}.log.md"
    rm -f "$spec" "$log"
    echo "deleted $spec ${log}"
  fi
done

if [ "$found" -eq 0 ]; then
  echo "no done specs"
elif [ "$DELETE" -eq 0 ]; then
  echo "dry run; pass --delete to remove"
fi
