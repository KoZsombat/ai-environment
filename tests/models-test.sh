#!/bin/sh
# Machine-readable role table: schema, role references, fallback chains and
# diversity. Also proves the README portability claim matches docs/dispatch.md.
# usage: sh tests/models-test.sh

set -u

ROOT=${ROOT:-$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)}
BASE=$ROOT
MODELS="$ROOT/models.md"
CHECK="$ROOT/scripts/models-check.sh"
DISPATCH="$ROOT/docs/dispatch.md"
VERIFY="$ROOT/verify.sh"
CASES="$ROOT/eval/cases.jsonl"

pass=0
fail=0

ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

run_check() {
  ROOT="$1" sh "$CHECK" >/dev/null 2>&1
}

if [ -f "$CHECK" ]; then
  ok "scripts/models-check.sh exists"
else
  bad "missing scripts/models-check.sh"
fi

if [ -f "$MODELS" ]; then
  ok "models.md exists"
else
  bad "missing models.md"
fi

if [ -f "$CHECK" ] && run_check "$BASE"; then
  ok "the real role table passes models-check"
else
  bad "the real role table fails models-check"
fi

if grep -Eq '^[[:space:]]*\|?[[:space:]]*role[[:space:]]*\|[[:space:]]*family[[:space:]]*\|[[:space:]]*model[[:space:]]*\|[[:space:]]*effort[[:space:]]*\|[[:space:]]*fallbacks[[:space:]]*\|[[:space:]]*diversity_required' "$MODELS" 2>/dev/null; then
  ok "models.md has the six role-table columns"
else
  bad "models.md has no role table with role, family, model, effort, fallbacks, diversity_required"
fi

for skill in code-review interrogate split-build; do
  if grep -q '^Roles: ' "$BASE/skills/$skill/SKILL.md" 2>/dev/null; then
    ok "$skill declares its roles"
  else
    bad "$skill has no Roles line"
  fi
done

if grep -q 'Portability: ' "$DISPATCH" 2>/dev/null; then
  claim=$(grep '^Portability: ' "$DISPATCH" | head -n 1)
  if grep -qxF "$claim" "$BASE/README.md"; then
    ok "README portability claim matches docs/dispatch.md exactly"
  else
    bad "README portability claim does not match docs/dispatch.md"
  fi
else
  bad "docs/dispatch.md has no Portability line"
fi

if grep -qF 'tests/models-test.sh' "$VERIFY" 2>/dev/null; then
  ok "verify.sh runs tests/models-test.sh"
else
  bad "verify.sh does not run tests/models-test.sh"
fi

if grep -Eq 'models-check\.sh[^#]*--probe|--probe[^#]*models-check\.sh' "$VERIFY" "$BASE/install.sh" 2>/dev/null; then
  bad "--probe is wired into verify.sh or install.sh"
else
  ok "--probe is not run by verify.sh or install.sh"
fi

for id in t4-fallback t4-refusal; do
  if grep -q "\"id\": *\"$id\"" "$CASES" 2>/dev/null; then
    ok "eval/cases.jsonl has $id"
  else
    bad "eval/cases.jsonl has no $id"
  fi
done

if grep '"id": *"t4-refusal"' "$CASES" 2>/dev/null | grep -q 'fixture-split-single'; then
  ok "t4-refusal uses the one-family split fixture"
else
  bad "t4-refusal does not use fixture-split-single"
fi

SPLIT_FIXTURE="$BASE/eval/fixture-split-single/models.md"
if grep -Eq '^\| *test-author .*\| *Anthropic *\|' "$SPLIT_FIXTURE" 2>/dev/null &&
  grep -Eq '^\| *implementer .*\| *Anthropic *\|' "$SPLIT_FIXTURE" 2>/dev/null; then
  ok "the split fixture puts both diversity roles in one family"
else
  bad "the split fixture does not put both diversity roles in one family"
fi

# Each mutation must turn the check red; a check that never fires is decoration.
if [ -f "$CHECK" ]; then
  tmp=$(mktemp -d "${TMPDIR:-/tmp}/models-test.XXXXXX")
  trap 'rm -rf "$tmp"' EXIT INT TERM

  prepare() {
    rm -rf "$tmp/case"
    mkdir -p "$tmp/case/docs"
    cp "$BASE/models.md" "$BASE/README.md" "$tmp/case/"
    cp -R "$BASE/skills" "$tmp/case/skills"
    cp "$BASE/docs/dispatch.md" "$tmp/case/docs/dispatch.md"
  }

  expect_fail() {
    label=$1
    if run_check "$tmp/case"; then
      bad "$label"
    else
      ok "$label"
    fi
  }

  prepare
  sed 's/| diversity_required//' "$tmp/case/models.md" >"$tmp/m" && mv "$tmp/m" "$tmp/case/models.md"
  expect_fail "check fails when the table loses a column"

  prepare
  grep -v 'reviewer-b ' "$tmp/case/models.md" >"$tmp/m" && mv "$tmp/m" "$tmp/case/models.md"
  expect_fail "check fails when a role referenced by a skill is missing"

  prepare
  sed 's/| DeepSeek |/| Anthropic |/g' "$tmp/case/models.md" >"$tmp/m" && mv "$tmp/m" "$tmp/case/models.md"
  expect_fail "check fails when diversity roles share one family"

  prepare
  sed 's/| standard | code | false/| standard | ghost | false/' "$tmp/case/models.md" >"$tmp/m" && mv "$tmp/m" "$tmp/case/models.md"
  expect_fail "check fails when a fallback names an unknown role"

  prepare
  awk '/^[[:space:]]*```models/ { skip = 1; next }
    skip && /^[[:space:]]*```/ { skip = 0; next }
    !skip { print }' "$tmp/case/models.md" >"$tmp/m" && mv "$tmp/m" "$tmp/case/models.md"
  expect_fail "check fails when the machine table is gone"

  prepare
  sed 's/^Portability: .*/Portability: changed/' "$tmp/case/README.md" >"$tmp/m" && mv "$tmp/m" "$tmp/case/README.md"
  expect_fail "check fails when the README claim drifts"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
