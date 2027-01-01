#!/bin/sh
# Routines skill contract: budgets, source, Related fallbacks, seven linked
# references with trigger/command/check sections, registration and portability.
# usage: sh dev/tests/routines-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
DIR="$ROOT/skills/routines"
SKILL="$DIR/SKILL.md"
README="$ROOT/README.md"
ROUTER="$ROOT/skills/router/SKILL.md"
VERIFY="$ROOT/verify.sh"
REFS="dead-code-deletion fuzz-crashes inline-shipped-experiments flaky-tests ci-speed bundle-size docs-freshness"
OWNERS="verify diagnosing-bugs retro code-review"
STACK_CMDS='npx |npm |yarn |pnpm |pytest|cargo |go test|go build|mvn |gradle|bundle exec|dotnet |mix test|rake |sleep '

pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }

check_ref() {
  f=$1
  for h in '## Trigger' '## Run command' '## Deterministic check' '## Next step'; do
    grep -qxF "$h" "$f" || echo "missing $h"
  done
  grep -qi 'Discover' "$f" || echo "command is not discovered from the project"
  grep -qi 'project' "$f" || echo "no project command source"
  grep -q 'exit 0' "$f" || echo "no exit 0 check"
  grep -qi 'nonzero' "$f" || echo "no failing exit next step"
}

truth "routines skill exists" test -f "$SKILL"

if [ -f "$SKILL" ]; then
  truth "name matches the directory" grep -q '^name: routines$' "$SKILL"
  truth "routines is marked original" grep -q '^> Original to this repo' "$SKILL"

  desc=$(awk '/^description:/ { sub(/^description:[ \t]*/, ""); print; exit }' "$SKILL")
  words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
  if [ -n "$desc" ] && [ "$words" -le 35 ]; then
    ok "routines description is $words words (<=35)"
  else
    bad "routines description is ${words:-missing} words (>35 or missing)"
  fi

  body_lines=$(awk '/^---$/ { n++; next } n >= 2 { count++ } END { print count + 0 }' "$SKILL")
  if [ "$body_lines" -le 150 ]; then
    ok "routines body is $body_lines lines (<=150)"
  else
    bad "routines body is $body_lines lines (>150)"
  fi

  truth "Related line has a fallback" grep -q '^Related:.*fallback:' "$SKILL"
  for owner in $OWNERS; do
    truth "Related names $owner with a fallback" grep -qF -- "\`$owner\` (fallback:" "$SKILL"
  done

  for ref in $REFS; do
    truth "SKILL links references/$ref.md" grep -qF "](references/$ref.md)" "$SKILL"
    file="$DIR/references/$ref.md"
    truth "reference $ref exists" test -f "$file"
    if [ -f "$file" ]; then
      findings=$(check_ref "$file")
      if [ -z "$findings" ]; then
        ok "reference $ref has trigger, discovered command, check and next step"
      else
        bad "reference $ref: $(printf '%s' "$findings" | tr '\n' '; ')"
      fi
      truth "reference $ref states exit 0" grep -q 'exit 0' "$file"
      truth "reference $ref discovers the project command" grep -qi 'Discover' "$file"
    fi
  done

  count=$(find "$DIR/references" -type f -name '*.md' 2>/dev/null | wc -l | tr -d ' ')
  if [ "$count" -eq 7 ]; then
    ok "routines has exactly seven references"
  else
    bad "routines has $count references, expected 7"
  fi

  if grep -rnE "$STACK_CMDS" "$DIR" >/dev/null 2>&1; then
    bad "routines contains a stack-specific command literal: $(grep -rnE "$STACK_CMDS" "$DIR" | head -n 1)"
  else
    ok "routines uses only discovered commands"
  fi
fi

truth "README lists routines" grep -qF '`routines`' "$README"
truth "router maps a maintenance chore to routines" grep -q '| .*maintenance.*| `routines` |' "$ROUTER"
truth "verify.sh runs routines-test.sh" grep -qF 'tests/routines-test.sh' "$VERIFY"

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM
if [ -f "$DIR/references/ci-speed.md" ]; then
  sed '/^## Trigger$/d' "$DIR/references/ci-speed.md" > "$tmp/missing-trigger.md"
  if [ -n "$(check_ref "$tmp/missing-trigger.md")" ]; then
    ok "self-test: a missing trigger section is caught"
  else
    bad "self-test: a missing trigger section was not caught"
  fi
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
