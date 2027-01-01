#!/bin/sh
# Optional 10x faster check: folded into verify and code-review, no new skill.
# usage: sh dev/tests/tenx-test.sh
set -u

ROOT=${ROOT:-$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)}
VERIFY_SKILL="$ROOT/skills/verify/SKILL.md"
LADDER="$ROOT/skills/verify/references/verification-ladder.md"
CODE_REVIEW="$ROOT/skills/code-review/SKILL.md"
VERIFY_SH="$ROOT/verify.sh"

pass=0
fail=0

ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

check() {
  label=$1
  file=$2
  needle=$3
  if grep -qF -- "$needle" "$file" 2>/dev/null; then
    ok "$label names: $needle"
  else
    bad "$label missing: $needle"
  fi
}

check_optional() {
  label=$1
  file=$2
  if grep -qiF -- 'optional outside performance-sensitive changes' "$file" 2>/dev/null; then
    ok "$label scopes the check as optional outside performance-sensitive changes"
  else
    bad "$label does not state the optional scope"
  fi
}

QUESTION='Can this be at least 10x faster? If not, prove the ceiling'

for pair in \
  "verify skill:$VERIFY_SKILL" \
  "verification ladder:$LADDER" \
  "code-review skill:$CODE_REVIEW"; do
  label=${pair%%:*}
  file=${pair#*:}
  check "$label" "$file" "$QUESTION"
  check "$label" "$file" 'measured baseline'
  check "$label" "$file" 'limiting fact'
  check_optional "$label" "$file"
done

check "code-review evidence" "$CODE_REVIEW" 'before and after number'

# No new 10x skill: no directory or skill frontmatter named 10x.
if [ ! -d "$ROOT/skills/10x" ] && ! grep -rl '^name: *10x' "$ROOT"/skills/*/SKILL.md >/dev/null 2>&1; then
  ok "no new 10x skill directory or skill"
else
  bad "a 10x skill exists"
fi

if grep -qF -- 'tests/tenx-test.sh' "$VERIFY_SH" 2>/dev/null; then
  ok "verify.sh runs tests/tenx-test.sh"
else
  bad "verify.sh does not run tests/tenx-test.sh"
fi

# This check must fail on a mutated copy.
# TENX_MUTATE=0 stops the child run from mutating again.
if [ "${TENX_MUTATE:-1}" = 1 ]; then
  tmp=$(mktemp -d "${TMPDIR:-/tmp}/tenx.XXXXXX")
  trap 'find "$tmp" -depth -delete' EXIT INT TERM

  copy() {
    dest=$1
    mkdir -p "$dest/skills"
    cp -R "$ROOT/skills/verify" "$dest/skills/verify"
    cp -R "$ROOT/skills/code-review" "$dest/skills/code-review"
    cp "$ROOT/verify.sh" "$dest/verify.sh"
  }

  run_mutant() {
    ROOT="$1" TENX_MUTATE=0 sh "$0" >/dev/null 2>&1
  }

  copy "$tmp/m1"
  grep -vF "$QUESTION" "$tmp/m1/skills/verify/SKILL.md" >"$tmp/mutant" &&
    mv "$tmp/mutant" "$tmp/m1/skills/verify/SKILL.md"
  if run_mutant "$tmp/m1"; then
    bad "check passes with the 10x question removed from verify"
  else
    ok "check fails with the 10x question removed from verify"
  fi

  copy "$tmp/m2"
  grep -vF 'limiting fact' "$tmp/m2/skills/code-review/SKILL.md" >"$tmp/mutant" &&
    mv "$tmp/mutant" "$tmp/m2/skills/code-review/SKILL.md"
  if run_mutant "$tmp/m2"; then
    bad "check passes with the ceiling proof removed from code-review"
  else
    ok "check fails with the ceiling proof removed from code-review"
  fi

  copy "$tmp/m3"
  grep -viF 'optional outside performance-sensitive changes' "$tmp/m3/skills/verify/references/verification-ladder.md" >"$tmp/mutant" &&
    mv "$tmp/mutant" "$tmp/m3/skills/verify/references/verification-ladder.md"
  if run_mutant "$tmp/m3"; then
    bad "check passes with the optional scope removed from the ladder"
  else
    ok "check fails with the optional scope removed from the ladder"
  fi
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
