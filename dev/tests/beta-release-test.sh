#!/bin/sh
# Final beta-release acceptance check.
# usage: sh dev/tests/beta-release-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR GIT_NAMESPACE GIT_PREFIX
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

for file in \
  skills/browser-verify/SKILL.md skills/contribute/SKILL.md skills/security-review/SKILL.md \
  skills/verify/references/surface-driver.md skills/verify/references/check-surface.py \
  skills/verify/references/check-evidence.sh skills/verify/references/risk-tiers.md \
  skills/verify/references/guardrails.py scripts/repo-conventions.py scripts/landing.py \
  scripts/doctor.py scripts/skill-validate.py scripts/routing-eval.py scripts/host-dist.py \
  scripts/release-plan.sh scripts/release-suggest.sh scripts/latest-version.sh scripts/host-install.sh \
  extras/omp/plugin.json extras/invocation.json; do
  if [ -f "$ROOT/$file" ]; then ok "required beta artifact: $file"; else bad "missing $file"; fi
done

for needle in 'Start here: web app or open-source PR' 'browser-verify' 'contribute' 'verified' 'unverified'; do
  if grep -q "$needle" "$ROOT/README.md"; then ok "README states: $needle"; else bad "README missing: $needle"; fi
done
if grep -q 'Beta status (2026-12-19)' "$ROOT/TODO.md"; then ok "TODO records beta status"; else bad "TODO missing beta status"; fi

if "$PYTHON" "$ROOT/scripts/skill-validate.py" --skills-dir "$ROOT/skills" --readme "$ROOT/README.md" >/dev/null 2>&1; then
  ok "skills pass structural validation"
else
  bad "skill validation failed"
fi
if "$PYTHON" "$ROOT/scripts/host-dist.py" check >/dev/null 2>&1; then
  ok "host manifests pass parity"
else
  bad "host manifest check failed"
fi
if sh "$ROOT/dev/tests/release-test.sh" >/dev/null 2>&1; then
  ok "release mapping and prerelease window tests pass"
else
  bad "release tests failed"
fi
if sh "$ROOT/dev/tests/surface-contract-test.sh" >/dev/null 2>&1; then
  ok "surface contract fixture passes two unrelated surfaces"
else
  bad "surface contract test failed"
fi
if sh "$ROOT/dev/tests/guardrails-test.sh" >/dev/null 2>&1; then
  ok "guardrail pack fails bad fixture and passes exemplar"
else
  bad "guardrails test failed"
fi

# Promotion from any 0.x tag releases v1.0.0-beta.1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
git init -q
git config user.email test@example.com
git config user.name test
git commit --allow-empty -qm base
git tag v0.9.9
out=$(printf 'release:release\n' | sh "$ROOT/scripts/release-plan.sh" workflow_run)
if printf '%s\n' "$out" | grep -qx 'next=v1.0.0-beta.1' && printf '%s\n' "$out" | grep -qx 'bump=release'; then
  ok "promotion plan cuts v1.0.0-beta.1 from the 0.x line"
else
  bad "promotion plan: $out"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
