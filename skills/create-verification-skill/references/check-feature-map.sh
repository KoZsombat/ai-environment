#!/bin/sh
# Report drift between docs/feature-map.md and the code it maps.
# usage: sh check-feature-map.sh [map]
# Always exits 0: staleness is a warning, never a failed rung.
set -u
set -f

MAP=${1:-docs/feature-map.md}
[ -f "$MAP" ] || exit 0

sha=$(sed -n 's/^synced-at:[[:space:]]*//p' "$MAP" | head -n 1 | tr -d ' \t\r')
if [ -z "$sha" ]; then
  printf 'warning: %s has no synced-at marker\n' "$MAP"
  exit 0
fi
if [ "$sha" = "-" ]; then
  exit 0
fi
if ! git rev-parse --verify --quiet "$sha^{commit}" >/dev/null 2>&1; then
  printf 'warning: unknown synced-at sha %s in %s\n' "$sha" "$MAP"
  exit 0
fi

paths=$(awk -F'|' '
  function trim(s) {
    gsub(/^[[:space:]]+/, "", s)
    gsub(/[[:space:]]+$/, "", s)
    return s
  }
  {
    if ($0 !~ /^[[:space:]]*\|/) {
      if (in_table) { in_table = 0; header = 0 }
      next
    }
    if (!in_table) {
      for (i = 1; i <= NF; i++) {
        if (trim($i) == "Paths") { header = i; in_table = 1; next }
      }
      next
    }
    cell = trim($(header))
    if (cell == "" || cell ~ /^:?-{1,}:?$/) next
    n = split(cell, parts, ",")
    for (j = 1; j <= n; j++) {
      p = trim(parts[j])
      if (p != "" && p != "-") print p
    }
  }
' "$MAP")

[ -n "$paths" ] || exit 0

set --
old_ifs=$IFS
IFS='
'
for p in $paths; do
  IFS=$old_ifs
  set -- "$@" "$p"
done
IFS=$old_ifs

git diff --name-only "$sha" -- "$@" 2>/dev/null | while IFS= read -r f; do
  [ -n "$f" ] && printf 'stale: %s\n' "$f"
done

exit 0
