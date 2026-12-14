#!/bin/sh
# Check docs/EXEMPLARS.md: every row needs a verify sha, and a stale row only warns.
# usage: sh scripts/check-exemplars.sh [map]
#
# exit 0 when clean, when the map is absent, or when the only findings are
# warnings; exit 1 on a malformed row. Staleness never fails a build.

set -eu

MAP=${1:-docs/EXEMPLARS.md}

[ -f "$MAP" ] || exit 0

if ! grep -q '^|[[:space:]]*pattern[[:space:]]*|' "$MAP"; then
  echo "warning: $MAP has no pattern table"
  exit 0
fi

rows=$(awk -v map="$MAP" '
  function trim(s) { gsub(/^[[:space:]]+|[[:space:]]+$/, "", s); return s }
  /^\|[[:space:]]*pattern[[:space:]]*\|/ { table = 1; next }
  !table || !/^\|/ { next }
  {
    split($0, cell, "|")
    pattern = trim(cell[2]); file = trim(cell[3]); why = trim(cell[4]); sha = trim(cell[5])
    if (pattern ~ /^:?-+:?$/) next
    if (pattern == "" && file == "" && why == "") next
    if (pattern == "" || file == "" || why == "") {
      printf "error: %s: row \"%s\" needs a pattern, a golden file and a why\n", map, pattern > "/dev/stderr"
      bad = 1
      next
    }
    if (sha !~ /^[0-9a-f]+$/ || length(sha) < 7 || length(sha) > 40) {
      printf "error: %s: row \"%s\" needs a verify sha in verified-at, got \"%s\"\n", map, pattern, sha > "/dev/stderr"
      bad = 1
      next
    }
    printf "%s\t%s\n", pattern, file
  }
  END { exit (bad ? 1 : 0) }
' "$MAP") || exit 1

synced=$(sed -n 's/^synced-at:[[:space:]]*//p' "$MAP" | head -n 1)
if [ -z "$synced" ]; then
  echo "warning: $MAP has no synced-at marker"
  synced="-"
elif [ "$synced" = "-" ] && [ -n "$rows" ]; then
  echo "warning: $MAP has rows but no synced-at sha"
fi

case "$synced" in
  ""|-) ;;
  *)
    if ! git rev-parse --verify --quiet "$synced^{commit}" >/dev/null 2>&1; then
      echo "warning: cannot resolve synced-at $synced"
      synced="-"
    fi
    ;;
esac

printf '%s\n' "$rows" | while IFS="$(printf '\t')" read -r pattern file; do
  [ -n "$file" ] || continue
  if [ ! -e "$file" ]; then
    echo "stale: $file (missing) <- $pattern"
    continue
  fi
  case "$synced" in
    ""|-) continue ;;
  esac
  if [ -n "$(git diff --name-only "$synced" -- "$file" 2>/dev/null)" ]; then
    echo "stale: $file <- $pattern"
  fi
done

exit 0
