#!/bin/sh
# Proves contribute skill and existing-repo refactor tooling.
# usage: sh dev/tests/contribute-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
TOOL="$ROOT/scripts/doctor.py"
FIX="$ROOT/dev/tests/fixtures/refactor/messy"
TMP=$(mktemp -d)
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_COMMON_DIR
trap 'rm -rf "$TMP"' EXIT INT TERM
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

SKILL="$ROOT/skills/contribute/SKILL.md"
if [ -f "$SKILL" ] && grep -q 'name: contribute' "$SKILL" && grep -q '^> Original to this repo' "$SKILL"; then
  ok "contribute skill exists with source line"
else
  bad "contribute skill missing"
fi
for token in 'CONTRIBUTING' 'PR template' 'commit' 'Baseline first' 'Minimal change' 'their format' 'reviewer comments' 'scope creep' 'existing open PR' 'attribution' 'resolve a thread' 'REST'; do
  if grep -q "$token" "$SKILL"; then
    ok "contribute names: $token"
  else
    bad "contribute missing: $token"
  fi
done

cp -R "$FIX" "$TMP/messy"
if "$PYTHON" "$TOOL" --root "$TMP/messy" --require-green >"$TMP/doc.out" 2>&1; then
  bad "messy fixture was already green"
else
  ok "doctor refuses a red baseline before issues open"
fi
# The cleanup step brings the fixture green.
printf 'fixed\n' > "$TMP/messy/fixed.txt"
if "$PYTHON" "$TOOL" --root "$TMP/messy" --require-green >"$TMP/doc.out" 2>&1 && grep -q 'baseline: green' "$TMP/doc.out"; then
  ok "doctor accepts the cleaned fixture baseline"
else
  bad "cleaned fixture not green: $(cat "$TMP/doc.out")"
fi

"$PYTHON" "$TOOL" --root "$TMP/messy" --oracle "tests/oracle_test.sh" > "$TMP/messy/oracle.json"
if "$PYTHON" "$TOOL" --root "$TMP/messy" --verify-oracle "$TMP/messy/oracle.json" >/dev/null 2>&1; then
  ok "oracle baseline verifies unchanged"
else
  bad "oracle verify failed before edit"
fi
printf '\n# changed\n' >> "$TMP/messy/tests/oracle_test.sh"
if "$PYTHON" "$TOOL" --root "$TMP/messy" --verify-oracle "$TMP/messy/oracle.json" >/dev/null 2>&1; then
  bad "oracle change was not detected"
else
  ok "frozen oracle test edit is refused"
fi
if "$PYTHON" "$TOOL" --root "$TMP/messy" --owned "src/app.py" --changed "src/app.py,src/other.py" >/dev/null 2>&1; then
  bad "owned-path escape was accepted"
else
  ok "owned-path escape is refused"
fi
if "$PYTHON" "$TOOL" --root "$TMP/messy" --owned "src/app.py" --changed "src/app.py" >/dev/null 2>&1; then
  ok "owned path passes"
else
  bad "owned path rejected"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
