#!/bin/sh
# Proves every guardrail rule fails on a bad fixture and passes on the exemplar.
# usage: sh dev/tests/guardrails-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
CHECK="$ROOT/skills/verify/references/guardrails.py"
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
BAD="$ROOT/dev/tests/fixtures/guardrails/bad"
GOOD="$ROOT/dev/tests/fixtures/guardrails/good"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

out=$("$PYTHON" "$CHECK" --root "$BAD" \
  --changed "src/app.py,src/api/route.py" \
  --owned-map "$BAD/guardrails.owned" \
  --pr-body "$BAD/pr-body.txt" 2>&1)
status=$?
if [ "$status" -ne 0 ]; then
  ok "the bad fixture fails"
else
  bad "bad fixture passed"
fi
for rule in secret suppression tautological-test boundary-import feature-map owned-path-escape fix-agent-mistake; do
  if printf '%s\n' "$out" | grep -q "FAIL $rule"; then
    ok "bad fixture fails rule: $rule"
  else
    bad "bad fixture did not report $rule"
  fi
done

good_out=$("$PYTHON" "$CHECK" --root "$GOOD" \
  --changed "src/api/route.py,tests/test_app.py" \
  --owned-map "$GOOD/guardrails.owned" \
  --pr-body "$GOOD/pr-body.txt" 2>&1)
good_status=$?
if [ "$good_status" -eq 0 ] && printf '%s\n' "$good_out" | grep -qx 'guardrails: ok'; then
  ok "the exemplar passes every rule"
else
  bad "exemplar failed: exit $good_status, output '$good_out'"
fi

# Detector names the repo's own tool and never writes config.
for pair in "pyproject.toml:python ruff/pytest" "package.json:js eslint" "go.mod:go go-vet" "Cargo.toml:rust clippy"; do
  file=${pair%%:*}
  expect=${pair#*:}
  d="$TMP/${file%.*}"
  mkdir -p "$d"
  : > "$d/$file"
  got=$("$PYTHON" "$CHECK" --detect "$d" 2>&1)
  if printf '%s\n' "$got" | grep -qF "$expect"; then
    ok "detects $file -> $expect"
  else
    bad "detect $file: got '$got'"
  fi
done
mkdir -p "$TMP/unknown"
got=$("$PYTHON" "$CHECK" --detect "$TMP/unknown" 2>&1)
case "$got" in
  unknown*) ok "unknown stack names its own tool and stops" ;;
  *) bad "unknown stack detection: $got" ;;
esac
if [ -z "$(find "$TMP" -name 'eslint*' -o -name 'ruff*' -o -name 'pyproject.toml' -newer "$CHECK" 2>/dev/null | grep -v '/pyproject.toml$')" ]; then
  ok "detection writes no config files"
else
  bad "detection wrote config files"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
