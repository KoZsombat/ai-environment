#!/bin/sh
# Sum an omp JSON event log into one line: tokens <n> cost <usd> wall <seconds>.
# usage: sh scripts/usage.sh [event-log]    (stdin when the path is absent or -)
# omp --mode json writes message_end events; an interactive session transcript
# (~/.omp/agent/sessions/<project>/<session>.jsonl) writes message events.
# Only assistant events carry usage, so turn/agent copies are not counted twice.
# Wall is the span from the first to the last timestamp in the log.
set -eu

json=0
if [ "$#" -gt 0 ] && [ "$1" = "--json" ]; then
  json=1
  shift
fi

if [ "$#" -gt 1 ]; then
  printf 'usage: %s [--json] [event-log]\n' "$0" >&2
  exit 2
fi

if [ "$#" -eq 1 ] && [ "$1" != "-" ] && [ "$1" != "" ]; then
  if [ ! -f "$1" ]; then
    printf 'usage: no such file: %s\n' "$1" >&2
    exit 2
  fi
  if [ ! -r "$1" ]; then
    printf 'usage: cannot read: %s\n' "$1" >&2
    exit 2
  fi
fi

scan() {
  awk -v json="$json" '
    function has(s, key) {
      return match(s, "\"" key "\"[ \t]*:") > 0
    }

    function field(s, key,   pat, value) {
      pat = "\"" key "\"[ \t]*:[ \t]*[-0-9.eE+]+"
      if (!match(s, pat)) return 0
      value = substr(s, RSTART, RLENGTH)
      sub(/^[^:]*:[ \t]*/, "", value)
      return value + 0
    }

    function days(y, m, d,   era, yoe, doy, doe) {
      if (m <= 2) y--
      era = int(y / 400)
      yoe = y - era * 400
      doy = int((153 * (m + (m > 2 ? -3 : 9)) + 2) / 5) + d - 1
      doe = yoe * 365 + int(yoe / 4) - int(yoe / 100) + doy
      return era * 146097 + doe - 719468
    }

    function iso_ms(s,   y, mo, d, h, mi, sec, frac, tail, sign, oh, om, ms) {
      y = substr(s, 1, 4) + 0
      mo = substr(s, 6, 2) + 0
      d = substr(s, 9, 2) + 0
      h = substr(s, 12, 2) + 0
      mi = substr(s, 15, 2) + 0
      sec = substr(s, 18, 2) + 0
      ms = (days(y, mo, d) * 86400 + h * 3600 + mi * 60 + sec) * 1000
      tail = substr(s, 20)
      if (substr(tail, 1, 1) == ".") {
        frac = substr(tail, 2)
        sub(/[^0-9].*$/, "", frac)
        if (length(frac) >= 3) ms += substr(frac, 1, 3) + 0
        else if (length(frac) == 2) ms += (frac + 0) * 10
        else if (length(frac) == 1) ms += (frac + 0) * 100
      }
      if (match(tail, /[+-][0-9][0-9]:[0-9][0-9]$/)) {
        sign = substr(tail, RSTART, 1)
        oh = substr(tail, RSTART + 1, 2) + 0
        om = substr(tail, RSTART + 4, 2) + 0
        ms += (sign == "+" ? -1 : 1) * (oh * 3600 + om * 60) * 1000
      }
      return ms
    }

    function note(ms) {
      if (ms <= 0) return
      if (!seen || ms < first) first = ms
      if (!seen || ms > last) last = ms
      seen = 1
    }

    {
      line = $0
      if (line !~ /^[ \t]*\{/) next
      objects++
      if (line ~ /"type"[ \t]*:/) typed++

      rest = line
      while (match(rest, /"(timestamp|completedAt)"[ \t]*:[ \t]*[0-9]+/)) {
        token = substr(rest, RSTART, RLENGTH)
        sub(/^[^:]*:[ \t]*/, "", token)
        note(token + 0)
        rest = substr(rest, RSTART + RLENGTH)
      }
      if (match(line, /"timestamp"[ \t]*:[ \t]*"[0-9][0-9][0-9][0-9]-[^"]*"/)) {
        token = substr(line, RSTART, RLENGTH)
        sub(/^[^:]*:[ \t]*"/, "", token)
        sub(/"$/, "", token)
        note(iso_ms(token))
      }

      if (line !~ /"type"[ \t]*:[ \t]*"(message_end|message)"/) next
      if (line !~ /"role"[ \t]*:[ \t]*"assistant"/) next

      if (match(line, /"usage"[ \t]*:[ \t]*\{[^}]*\}/)) {
        usage = substr(line, RSTART, RLENGTH)
        input = field(usage, "input")
        output = field(usage, "output")
        cache_read = field(usage, "cacheRead")
        cache_write = field(usage, "cacheWrite")
        if (has(usage, "totalTokens")) total += field(usage, "totalTokens")
        else total += input + output + cache_read + cache_write
        if (match(line, /"cost"[ \t]*:[ \t]*\{[^}]*\}/)) {
          cost += field(substr(line, RSTART, RLENGTH), "total")
        }
        messages++
      }
    }

    END {
      if (objects == 0 || typed == 0) exit 3
      if (messages == 0) exit 4
      wall = (seen && last > first) ? (last - first) / 1000 : 0
      if (json)
        printf "{\"tokens\":%.0f,\"cost\":%.6f,\"wall\":%.3f}\n", total, cost, wall
      else
        printf "tokens %.0f cost %.6f wall %.3f\n", total, cost, wall
    }
  ' "$@"
}

status=0
if [ "$#" -eq 1 ] && [ "$1" != "-" ] && [ "$1" != "" ]; then
  scan "$1" || status=$?
else
  scan || status=$?
fi

case $status in
  0) exit 0 ;;
  3) printf 'usage: malformed log: no omp JSON events\n' >&2; exit 1 ;;
  4) printf 'usage: malformed log: no assistant usage events\n' >&2; exit 1 ;;
  *) printf 'usage: could not parse the log\n' >&2; exit 1 ;;
esac
