#!/bin/sh
# Proves two non-web surfaces pass the same surface contract and docs avoid browser assumptions.
# usage: sh dev/tests/universal-surfaces-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
CHECK="$ROOT/skills/verify/references/check-surface.py"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

for surface in cli api; do
  mkdir -p "$TMP/$surface-work"
  out=$("$PYTHON" "$CHECK" "$ROOT/dev/tests/fixtures/surfaces/${surface}_adapter.py" \
    --workdir "$TMP/$surface-work" --evidence-dir "$TMP/$surface-evidence" 2>&1)
  if [ $? -eq 0 ] && printf '%s\n' "$out" | grep -q "surface contract: PASS (surface=$surface)"; then
    ok "non-web $surface surface passes the shared contract"
  else
    bad "$surface failed: $out"
  fi
done
if grep -qi 'never assume a browser' "$ROOT/skills/loop/SKILL.md" && \
   grep -qi 'never assume a browser' "$ROOT/skills/verify/references/surface-driver.md" && \
   grep -q 'no driver' "$ROOT/skills/verify/SKILL.md"; then
  ok "loop and verify do not assume a browser; missing adapter reports no driver"
else
  bad "missing no-browser / no-driver wording"
fi
if "$PYTHON" "$CHECK" "$TMP/no-such-adapter" >"$TMP/usurf.out" 2>&1; then
  bad "missing adapter passed"
else
  if grep -qi 'no driver' "$TMP/usurf.out"; then
    ok "missing adapter reports no driver rather than passing"
  else
    bad "missing adapter output: $(cat "$TMP/usurf.out")"
  fi
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
