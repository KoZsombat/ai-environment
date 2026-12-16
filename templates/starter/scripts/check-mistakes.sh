#!/bin/sh
# Check docs/mistakes.md rows: each needs a guardrail, level and replay proof.
# usage: sh check-mistakes.sh [file]
# Silent exit 0 when the file is absent or clean; exit 1 with an error otherwise.
set -eu

MAP=${1:-docs/mistakes.md}
[ -f "$MAP" ] || exit 0

awk -v map="$MAP" '
  function trim(s) { gsub(/^[[:space:]]+|[[:space:]]+$/, "", s); return s }
  function is_sep(s) { return s ~ /^:?-+:?$/ }
  function fail(msg) { printf "check-mistakes: %s: %s\n", map, msg > "/dev/stderr"; bad = 1 }
  {
    line = $0
    sub(/\r$/, "", line)
    sub(/^[[:space:]]+/, "", line)
    sub(/[[:space:]]+$/, "", line)

    if (line !~ /^\|/) {
      if (state == 1) state = 2
      next
    }

    if (state == 0) {
      n = split(line, c, "|")
      first = 2
      last = n
      if (line ~ /\|$/) last = n - 1
      cols = last - first + 1
      if (cols != 5 || trim(c[2]) != "mistake" || trim(c[3]) != "enforcer" ||
          trim(c[4]) != "level" || trim(c[5]) != "replay proof" ||
          trim(c[6]) != "status") {
        fail("header must be | mistake | enforcer | level | replay proof | status |")
        fatal = 1
        exit 1
      }
      state = 1
      next
    }

    if (state == 2) next

    n = split(line, c, "|")
    first = 2
    last = n
    if (line ~ /\|$/) last = n - 1
    cols = last - first + 1
    if (cols != 5) {
      fail("line " NR " needs five fields: mistake, enforcer, level, replay proof and status")
      next
    }
    for (i = 2; i <= 6; i++) c[i] = trim(c[i])
    sep = 1
    for (i = 2; i <= 6; i++) if (!is_sep(c[i])) sep = 0
    if (sep) next
    if (c[2] == "" || c[3] == "" || c[4] == "" || c[5] == "" || c[6] == "") {
      fail("line " NR " row needs mistake, enforcer, level, replay proof and status")
      next
    }
    if (c[4] !~ /^(architecture|type|types|lint|test|ci|hook|docs)$/) {
      fail("line " NR " invalid level: " c[4])
      next
    }
    if (c[6] !~ /^(active|proposed|dropped|expired)$/) {
      fail("line " NR " invalid status: " c[6])
      next
    }
  }
  END {
    if (fatal) exit 1
    if (state == 0) {
      printf "check-mistakes: %s: missing mistakes table header\n", map > "/dev/stderr"
      exit 1
    }
    exit (bad ? 1 : 0)
  }
' "$MAP"
