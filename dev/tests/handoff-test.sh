#!/bin/sh
# Proves the handoff skill: credit, intent, takeover, modernization, cleanup.
# usage: sh dev/tests/handoff-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SKILL="$ROOT/skills/handoff/SKILL.md"
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

if [ -f "$SKILL" ] && grep -q 'name: handoff' "$SKILL" && grep -q '^> Original to this repo' "$SKILL"; then
  ok "handoff skill exists with source line"
else
  bad "handoff skill missing"
fi
for token in 'Co-authored-by' 'MODERNIZE' 'REWORK' 'CLOSE' 'CONTINUE' 'DROP' 'range-diff' '--force-with-lease' 'recorded handle' 'original author' 'Hand back' 'What this is:' "What's left:"; do
  if grep -qF -- "$token" "$SKILL"; then
    ok "handoff names: $token"
  else
    bad "handoff missing: $token"
  fi
done
if grep -qF 'Related:' "$SKILL" && grep -qF 'fallback:' "$SKILL" && grep -qF '`ship`' "$SKILL"; then
  ok "handoff composes ship with a fallback"
else
  bad "handoff Related line incomplete"
fi
if grep -qF 'tests/handoff-test.sh' "$ROOT/verify.sh"; then
  ok "verify.sh runs tests/handoff-test.sh"
else
  bad "verify.sh does not run tests/handoff-test.sh"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
