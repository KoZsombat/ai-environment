#!/bin/sh
# Proves security-review skill, scanner bad/fixed fixtures and skill counts.
# usage: sh dev/tests/security-review-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
SCAN="$ROOT/skills/security-review/references/security_scan.py"
SKILL="$ROOT/skills/security-review/SKILL.md"
BAD="$ROOT/dev/tests/fixtures/security/bad"
GOOD="$ROOT/dev/tests/fixtures/security/good"
prm=0
badn=0
ok()  { prm=$((prm + 1)); printf 'ok    %s\n' "$1"; }
bad() { badn=$((badn + 1)); printf 'FAIL  %s\n' "$1"; }

if [ -f "$SKILL" ] && grep -q 'name: security-review' "$SKILL" && grep -q '^> Original to this repo' "$SKILL"; then
  ok "security-review skill exists with source line"
else
  bad "security-review skill missing"
fi
for token in 'untrusted input' 'secrets' 'data exposure' 'authentication' 'authorization' 'checklist.md' 'security_scan.py' 'failure path' 'severity' 'file:line' 'proving check'; do
  if grep -q "$token" "$SKILL"; then
    ok "security-review names: $token"
  else
    bad "security-review missing: $token"
  fi
done

if grep -q 'finding bar' "$SKILL" && grep -qiE 'downgraded|dropped' "$SKILL"; then
  ok "security-review downgrades or drops findings without a failure path"
else
  bad "security-review does not downgrade or drop findings without a failure path"
fi

out=$("$PYTHON" "$SCAN" "$BAD" 2>&1)
status=$?
if [ "$status" -ne 0 ]; then
  ok "bad fixture fails the security scan"
else
  bad "bad fixture passed"
fi
for rule in secret sql-concatenation shell-injection raw-html-sink; do
  if printf '%s\n' "$out" | grep -q "FAIL .*$rule"; then
    ok "bad fixture fails rule: $rule"
  else
    bad "bad fixture missing rule: $rule"
  fi
done
good_out=$("$PYTHON" "$SCAN" "$GOOD" 2>&1)
if [ $? -eq 0 ] && printf '%s\n' "$good_out" | grep -qx 'security: ok'; then
  ok "fixed fixture passes the security scan"
else
  bad "fixed fixture failed: $good_out"
fi

printf '\n%s passed, %s failed\n' "$prm" "$badn"
[ "$badn" -eq 0 ]
