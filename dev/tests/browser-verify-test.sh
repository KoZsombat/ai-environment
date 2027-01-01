#!/bin/sh
# Proves the browser verification skill and risk-tier evidence gate.
# usage: sh dev/tests/browser-verify-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

SKILL="$ROOT/skills/browser-verify/SKILL.md"
GATE="$ROOT/skills/verify/references/check-evidence.sh"
TIERS="$ROOT/skills/verify/references/risk-tiers.md"

if [ -f "$SKILL" ] && grep -q 'name: browser-verify' "$SKILL" && grep -q '^> Original to this repo' "$SKILL"; then
  ok "browser-verify skill exists with source line"
else
  bad "browser-verify skill missing or malformed"
fi
for token in 'Profile isolation' 'Untrusted content' 'Read-only JavaScript' '1440 and 390' 'Core Web Vitals' 'accessibility tree' 'short video' 'trace'; do
  if grep -q "$token" "$SKILL"; then
    ok "browser-verify names: $token"
  else
    bad "browser-verify missing: $token"
  fi
done
for ref in scenarios.md checklists.md; do
  if grep -q "$ref" "$SKILL"; then
    ok "browser-verify links $ref"
  else
    bad "browser-verify does not link $ref"
  fi
done
if [ -f "$TIERS" ] && grep -q 'check-evidence.sh --tier ui' "$TIERS" && grep -q 'ui' "$TIERS"; then
  ok "risk-tier map exists and names the ui gate"
else
  bad "risk-tier map missing or incomplete"
fi
if grep -q 'risk-tiers.md' "$ROOT/skills/verify/SKILL.md"; then
  ok "verify skill links the risk-tier map"
else
  bad "verify skill does not link risk-tiers.md"
fi

printf 'console log\n' > "$TMP/log.txt"
printf 'fake png\n' > "$TMP/shot.png"
: > "$TMP/empty"

if sh "$GATE" --tier ui "$TMP/log.txt" >/dev/null 2>&1; then
  bad "ui tier passed without a visual artifact"
else
  out=$(sh "$GATE" --tier ui "$TMP/log.txt" 2>&1)
  case "$out" in
    *'no runtime evidence'*screenshot*|*'no runtime evidence'*video*) ok "ui tier refuses a missing visual artifact" ;;
    *) bad "ui tier refusal text: $out" ;;
  esac
fi
if sh "$GATE" --tier ui "$TMP/shot.png" "$TMP/log.txt" >/dev/null 2>&1; then
  ok "ui tier accepts visual plus log evidence"
else
  bad "ui tier rejected valid evidence"
fi
if sh "$GATE" --tier ui "$TMP/shot.png" >/dev/null 2>&1; then
  bad "ui tier passed without a log artifact"
else
  ok "ui tier refuses a missing log artifact"
fi
if sh "$GATE" --tier api "$TMP/log.txt" >/dev/null 2>&1; then
  ok "api tier accepts response/log evidence"
else
  bad "api tier rejected response evidence"
fi
if sh "$GATE" --tier ui "$TMP/shot.png" "$TMP/empty" >/dev/null 2>&1; then
  bad "ui tier accepted an empty evidence file"
else
  ok "ui tier refuses an empty evidence file"
fi
if sh "$GATE" --tier unknown "$TMP/log.txt" >/dev/null 2>&1; then
  bad "unknown tier accepted"
else
  ok "unknown tier is refused"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
