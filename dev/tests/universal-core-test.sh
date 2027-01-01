#!/bin/sh
# Proves the stack-neutral core invariant rejects framework rules in a skill.
# usage: sh dev/tests/universal-core-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
VAL="$ROOT/scripts/skill-validate.py"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

if "$PYTHON" "$VAL" --skills-dir "$ROOT/skills" --readme "$ROOT/README.md" >/dev/null 2>&1; then
  ok "real core skills stay stack-neutral"
else
  bad "real core skills fail stack-neutral validation"
fi

mkdir -p "$TMP/skills/core"
cat > "$TMP/skills/core/SKILL.md" <<'EOF'
---
name: core
description: Core neutral skill that names surfaces rather than frameworks.
---
# core
> Original to this repo.
Related: `verify` (fallback: run the checks yourself)
## Steps
Guess the surface and run the checks.
EOF
printf '`core`\n' > "$TMP/README.md"
if "$PYTHON" "$VAL" --skills-dir "$TMP/skills" --readme "$TMP/README.md" >/dev/null 2>&1; then
  ok "neutral fixture skill passes"
else
  bad "neutral fixture failed"
fi
printf '\nUse React for every screen.\n' >> "$TMP/skills/core/SKILL.md"
if "$PYTHON" "$VAL" --skills-dir "$TMP/skills" --readme "$TMP/README.md" >"$TMP/ucore.out" 2>&1; then
  bad "framework rule in core skill passed"
else
  if grep -q 'stack-neutral' "$TMP/ucore.out"; then
    ok "framework rule in a core skill fails validation"
  else
    bad "failure did not name stack-neutral: $(cat "$TMP/ucore.out")"
  fi
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
