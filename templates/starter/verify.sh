#!/bin/sh
# The one command that proves this repo. Extend it; never weaken it.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$ROOT"

fail() { echo "FAIL $*" >&2; exit 1; }

# 1. The memory files the loop depends on.
for f in AGENTS.md README.md .editorconfig \
  docs/CONTEXT.md docs/decisions.md docs/EXEMPLARS.md docs/specs/README.md \
  docs/security.md docs/CONSTRAINTS.md \
  docs/feature-map.md docs/mistakes.md docs/program.md; do
  [ -f "$f" ] || fail "missing $f"
done
grep -q '^verify:' AGENTS.md || fail "AGENTS.md names no verify: command"
grep -Eq '^autonomy: L[0-4]$' AGENTS.md || fail "AGENTS.md needs autonomy: L0, L1, L2, L3 or L4"

# 2. Static checks. Add the project's linter here once the stack exists.
shells=$(find . -type f -name '*.sh' -not -path './.git/*')
for s in $shells; do
  sh -n "$s" || fail "shell syntax: $s"
done

# 3. The exemplar table: a bad row fails, a stale one only warns.
sh scripts/check-exemplars.sh

# 4. Workplace state gates.
sh scripts/check-mistakes.sh || fail "check-mistakes.sh"
sh scripts/check-feature-map.sh || fail "check-feature-map.sh"
sh scripts/program-check.sh || fail "program-check.sh"

# 5. Tests. One file per behavior under tests/, named *-test.sh.
for t in tests/*-test.sh; do
  [ -f "$t" ] || continue
  sh "$t" || fail "$t"
done

echo "verify: ok"
