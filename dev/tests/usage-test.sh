#!/bin/sh
# Prove scripts/usage.sh reads an omp event log into one token, cost and wall line.
# usage: sh dev/tests/usage-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SCRIPT="$ROOT/scripts/usage.sh"
FIXTURE="$ROOT/dev/tests/fixtures/usage-log.jsonl"

pass=0
fail=0
ok() { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

printf '\n== fixture\n'
out=$(sh "$SCRIPT" "$FIXTURE" 2> "$TMP/err")
if [ "$out" = "tokens 455 cost 0.003000 wall 6.000" ]; then
  ok "two assistant messages sum to the known totals"
else
  bad "fixture printed: $out $(cat "$TMP/err")"
fi

if sh "$SCRIPT" - < "$FIXTURE" > "$TMP/stdin-out" 2>&1; then
  if [ "$(cat "$TMP/stdin-out")" = "$out" ]; then
    ok "stdin reads the same log"
  else
    bad "stdin printed: $(cat "$TMP/stdin-out")"
  fi
else
  bad "stdin path exited non-zero: $(cat "$TMP/stdin-out")"
fi

printf '\n== interactive session\n'
SESSION_FIXTURE="$ROOT/dev/tests/fixtures/usage-session.jsonl"
out=$(sh "$SCRIPT" "$SESSION_FIXTURE" 2> "$TMP/err")
if [ "$out" = "tokens 65 cost 0.004000 wall 600.000" ]; then
  ok "interactive message events sum to the known totals"
else
  bad "interactive fixture printed: $out $(cat "$TMP/err")"
fi
CHILD_FIXTURE="$ROOT/dev/tests/fixtures/usage-session-child.jsonl"
out=$(cat "$SESSION_FIXTURE" "$CHILD_FIXTURE" | sh "$SCRIPT" - 2> "$TMP/err")
if [ "$out" = "tokens 75 cost 0.006000 wall 600.000" ]; then
  ok "concatenated main and child session logs sum distinct files"
else
  bad "concatenated interactive logs printed: $out $(cat "$TMP/err")"
fi
out=$(sh "$SCRIPT" --json "$SESSION_FIXTURE" 2> "$TMP/err")
if [ "$out" = '{"tokens":65,"cost":0.004000,"wall":600.000}' ]; then
  ok "--json reads interactive message events"
else
  bad "--json interactive printed: $out $(cat "$TMP/err")"
fi

printf '\n== zero\n'
cat > "$TMP/zero.jsonl" <<'EOF'
{"type":"session","version":3,"id":"zero","timestamp":"2023-11-14T22:13:20.000Z","cwd":"/tmp"}
{"type":"message_end","message":{"role":"assistant","content":[{"type":"text","text":"cached"}],"usage":{"input":0,"output":0,"cacheRead":0,"cacheWrite":0,"totalTokens":0,"cost":{"total":0}},"timestamp":1700000000000}}
EOF
if out=$(sh "$SCRIPT" "$TMP/zero.jsonl" 2> "$TMP/err") &&
   [ "$out" = "tokens 0 cost 0.000000 wall 0.000" ]; then
  ok "a zero-usage log reports zero"
else
  bad "zero log printed: ${out:-none} $(cat "$TMP/err")"
fi

printf '\n== malformed and missing\n'
printf 'not an event log\n' > "$TMP/bad.log"
if sh "$SCRIPT" "$TMP/bad.log" > "$TMP/out" 2> "$TMP/err"; then
  bad "a text file was accepted"
else
  if grep -qi 'malformed' "$TMP/err"; then
    ok "a text file is rejected with a malformed message"
  else
    bad "a text file failed without a malformed message: $(cat "$TMP/err")"
  fi
fi

: > "$TMP/empty.log"
if sh "$SCRIPT" "$TMP/empty.log" > "$TMP/out" 2> "$TMP/err"; then
  bad "an empty file was accepted"
else
  ok "an empty file is rejected"
fi

if sh "$SCRIPT" "$TMP/missing.log" > "$TMP/out" 2> "$TMP/err"; then
  bad "a missing file was accepted"
else
  if grep -qi 'no such file' "$TMP/err"; then
    ok "a missing file is rejected by name"
  else
    bad "a missing file failed without naming it: $(cat "$TMP/err")"
  fi
fi

printf '\n== usage errors\n'
if sh "$SCRIPT" "$FIXTURE" "$FIXTURE" > "$TMP/out" 2> "$TMP/err"; then
  bad "two paths were accepted"
else
  ok "more than one path is rejected"
fi

printf '\n== --json\n'
printf '{"tokens":455,"cost":0.003000,"wall":6.000}\n' > "$TMP/expected.json"
if sh "$SCRIPT" --json "$FIXTURE" > "$TMP/out" 2> "$TMP/err"; then
  if cmp -s "$TMP/expected.json" "$TMP/out"; then
    ok "--json with the fixture prints the exact JSON line"
  else
    bad "--json printed: $(cat "$TMP/out")"
  fi
else
  bad "--json with the fixture failed: $(cat "$TMP/err")"
fi
if sh "$SCRIPT" --json - < "$FIXTURE" > "$TMP/out" 2> "$TMP/err"; then
  if cmp -s "$TMP/expected.json" "$TMP/out"; then
    ok "--json with stdin prints the same JSON line"
  else
    bad "--json stdin printed: $(cat "$TMP/out")"
  fi
else
  bad "--json stdin failed: $(cat "$TMP/err")"
fi
if sh "$SCRIPT" --json "$FIXTURE" "$FIXTURE" > "$TMP/out" 2> "$TMP/err"; then
  bad "--json with two paths was accepted"
else
  if [ -s "$TMP/err" ] && grep -q 'usage' "$TMP/err"; then
    ok "--json with two paths exits 2 with a usage message"
  else
    bad "--json two paths stderr: $(cat "$TMP/err")"
  fi
fi
if sh "$SCRIPT" --json "$TMP/bad.log" > "$TMP/out" 2> "$TMP/err"; then
  bad "--json on a malformed log was accepted"
else
  if [ -s "$TMP/err" ] && grep -qi 'malformed' "$TMP/err"; then
    ok "--json on a malformed log exits 1 with a malformed message"
  else
    bad "--json malformed stderr: $(cat "$TMP/err")"
  fi
fi
if sh "$SCRIPT" --json "$TMP/missing.log" > "$TMP/out" 2> "$TMP/err"; then
  bad "--json on a missing file was accepted"
else
  if grep -q 'missing.log' "$TMP/err"; then
    ok "--json on a missing file exits 2 and names the file"
  else
    bad "--json missing file stderr: $(cat "$TMP/err")"
  fi
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
