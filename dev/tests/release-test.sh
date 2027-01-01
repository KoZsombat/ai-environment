#!/bin/sh
# Tests the version bump and the generated changelog entry.
set -eu

# A pre-commit hook exports GIT_DIR and GIT_INDEX_FILE; the fixture below makes
# its own repo and must not inherit the caller's index.
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR GIT_NAMESPACE GIT_PREFIX

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)

pass=0
fail=0
ok() { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
check() {
  if [ "$2" = "$3" ]; then ok "$1"; else bad "$1 (got $2, expected $3)"; fi
}

check "patch bumps the last number" "$(sh "$ROOT/scripts/next-version.sh" patch v1.2.3)" "v1.2.4"
check "minor bumps the last number" "$(sh "$ROOT/scripts/next-version.sh" minor v1.2.3)" "v1.2.4"
check "major bumps the middle number" "$(sh "$ROOT/scripts/next-version.sh" major v1.2.3)" "v1.3.0"
check "release bumps the first number" "$(sh "$ROOT/scripts/next-version.sh" release v1.2.3)" "v2.0.0"
check "release accepts a prerelease suffix" "$(sh "$ROOT/scripts/next-version.sh" release v0.7.2 beta.1)" "v1.0.0-beta.1"
check "stable drops a prerelease suffix" "$(sh "$ROOT/scripts/next-version.sh" stable v1.0.0-beta.1)" "v1.0.0"
check "no tags starts at v0.0.1" "$(sh "$ROOT/scripts/next-version.sh" patch v0.0.0)" "v0.0.1"
if out=$(sh "$ROOT/scripts/next-version.sh" stable v1.2.3 2>&1); then
  bad "stable accepted a plain tag"
else
  case "$out" in
    *prerelease*) ok "stable refuses a tag without a prerelease suffix" ;;
    *) bad "stable failure does not name prerelease: $out" ;;
  esac
fi

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM
cd "$tmp"
git init -q
git config user.email test@example.com
git config user.name test
printf 'a\n' > a.txt
git add a.txt
git commit -qm 'feat: add a'
git tag v1.0.0
printf 'b\n' > b.txt
git add b.txt
git commit -qm 'fix: repair b'

entry=$(sh "$ROOT/scripts/changelog-entry.sh" v1.0.0 HEAD 1.0.1)
case "$entry" in
  *"## [1.0.1] - "*) ok "entry has the new version" ;;
  *) bad "entry is missing the version" ;;
esac
case "$entry" in
  *"- fix: repair b"*) ok "entry lists the change" ;;
  *) bad "entry is missing the change" ;;
esac
case "$entry" in
  *"feat: add a"*) bad "entry includes the previous release" ;;
  *) ok "entry excludes the previous release" ;;
esac

printf '# Changelog\n\n## [1.0.0] - 2026-01-01\n\n- old\n' > CHANGELOG.md
printf '%s\n' "$entry" > entry.md
sh "$ROOT/scripts/changelog-prepend.sh" entry.md CHANGELOG.md
if head -n 3 CHANGELOG.md | grep -q '## \[1.0.1\]'; then
  ok "entry is prepended"
else
  bad "entry was not prepended"
fi
if awk '/^## \[/{ if ($0 ~ /1\.0\.1/ && !n) n=NR; if ($0 ~ /1\.0\.0/ && !o) o=NR } END { exit !(n && o && n < o) }' CHANGELOG.md; then
  ok "new entry comes before the old one"
else
  bad "entry order is wrong"
fi

# Behavioral release-plan tests in an isolated tag repository.
plan_repo="$tmp/plan-repo"
mkdir -p "$plan_repo"
cd "$plan_repo"
git init -q
git config user.email test@example.com
git config user.name test
git commit --allow-empty -qm base
git tag v0.7.2

plan_run() {
  printf '%s\n' "$@" | sh "$ROOT/scripts/release-plan.sh" workflow_run
}
has_line() {
  printf '%s\n' "$1" | grep -qx "$2"
}

out=$(plan_run)
if has_line "$out" 'bump=patch' && has_line "$out" 'next=v0.7.3' && has_line "$out" 'skip_label=true'; then
  ok "a plain PR with no commits plans no release"
else
  bad "plain PR plan: $out"
fi

out=$(plan_run release:minor)
if has_line "$out" 'bump=minor' && has_line "$out" 'next=v0.7.3'; then
  ok "release:minor plans the patch bump"
else
  bad "release:minor plan: $out"
fi

out=$(plan_run release:major)
if has_line "$out" 'bump=major' && has_line "$out" 'next=v0.8.0'; then
  ok "release:major plans the middle bump"
else
  bad "release:major plan: $out"
fi

out=$(plan_run release:release)
if has_line "$out" 'bump=release' && has_line "$out" 'next=v1.0.0-beta.1'; then
  ok "release:release from 0.x plans v1.0.0-beta.1"
else
  bad "release:release plan: $out"
fi

out=$(plan_run release:skip)
if has_line "$out" 'skip_label=true'; then
  ok "release:skip plans no release"
else
  bad "release:skip plan: $out"
fi

git tag v1.0.0-beta.1
out=$(plan_run)
if has_line "$out" 'skip_prerelease=true'; then
  ok "automatic release is suppressed while a prerelease is latest"
else
  bad "prerelease suppression plan: $out"
fi
if [ "$(sh "$ROOT/scripts/latest-version.sh")" = "v1.0.0-beta.1" ]; then
  ok "latest-version picks the prerelease while it is highest"
else
  bad "latest-version did not pick v1.0.0-beta.1"
fi

out=$(sh "$ROOT/scripts/release-plan.sh" workflow_dispatch stable)
if has_line "$out" 'next=v1.0.0'; then
  ok "manual stable dispatch drops the prerelease suffix"
else
  bad "stable dispatch plan: $out"
fi

if out=$(sh "$ROOT/scripts/release-plan.sh" workflow_dispatch patch 2>&1); then
  bad "manual patch dispatch was accepted during a prerelease"
else
  case "$out" in
    *prerelease*stable*) ok "manual non-stable dispatch is refused during a prerelease" ;;
    *) bad "manual dispatch refusal text: $out" ;;
  esac
fi

git tag v1.0.0
if [ "$(sh "$ROOT/scripts/latest-version.sh")" = "v1.0.0" ]; then
  ok "latest-version prefers stable over same-version prerelease"
else
  bad "latest-version did not pick stable v1.0.0"
fi
out=$(plan_run release:major)
if has_line "$out" 'next=v1.1.0' && has_line "$out" 'skip_prerelease=false'; then
  ok "automatic release resumes after stable v1.0.0"
else
  bad "post-stable plan: $out"
fi

# Release bump suggestion from commits since the latest tag.
suggest_repo="$tmp/suggest-repo"
mkdir -p "$suggest_repo"
cd "$suggest_repo"
git init -q
git config user.email test@example.com
git config user.name test
git commit --allow-empty -qm 'fix: seed'
git tag v1.2.3

out=$(sh "$ROOT/scripts/release-suggest.sh")
if has_line "$out" 'bump=skip' && has_line "$out" 'next=none'; then
  ok "suggestions skip when there are no commits since the latest tag"
else
  bad "empty suggestion: $out"
fi

git commit --allow-empty -qm 'fix: repair'
out=$(sh "$ROOT/scripts/release-suggest.sh")
if has_line "$out" 'bump=minor' && has_line "$out" 'next=v1.2.4'; then
  ok "maintenance commits recommend a patch target"
else
  bad "maintenance suggestion: $out"
fi

git commit --allow-empty -qm 'feat(ui): add panel'
out=$(sh "$ROOT/scripts/release-suggest.sh")
if has_line "$out" 'bump=major' && has_line "$out" 'next=v1.3.0'; then
  ok "a feature commit recommends a middle target"
else
  bad "feature suggestion: $out"
fi
out=$(printf '' | sh "$ROOT/scripts/release-plan.sh" workflow_run)
if has_line "$out" 'bump=major' && has_line "$out" 'next=v1.3.0' && has_line "$out" 'skip_label=false'; then
  ok "an unlabeled PR infers the bump from commits since the latest tag"
else
  bad "inferred plan: $out"
fi

git commit --allow-empty -qm 'fix: change contract' -m 'BREAKING CHANGE: old API removed'
out=$(sh "$ROOT/scripts/release-suggest.sh")
if has_line "$out" 'bump=release' && has_line "$out" 'next=v2.0.0' && printf '%s\n' "$out" | grep -q '^reason=breaking change:'; then
  ok "a BREAKING CHANGE body recommends a first-number target"
else
  bad "breaking suggestion: $out"
fi

git tag v2.0.0
git commit --allow-empty -qm 'feat!: drop the legacy adapter'
out=$(sh "$ROOT/scripts/release-suggest.sh")
if has_line "$out" 'bump=release' && has_line "$out" 'next=v3.0.0'; then
  ok "a bang breaking subject recommends a first-number target"
else
  bad "subject breaking suggestion: $out"
fi

workflow="$ROOT/.github/workflows/release.yml"
if grep -q 'scripts/release-plan.sh' "$workflow" && grep -q -- '--prerelease' "$workflow"; then
  ok "release workflow uses the release plan and marks prerelease releases"
else
  bad "release workflow does not use release-plan.sh or --prerelease"
fi
if grep -q 'rev-parse origin/main' "$workflow" && grep -q 'steps.current.outputs.skip' "$workflow"; then
  ok "release workflow skips stale verify runs"
else
  bad "release workflow does not guard against stale verify runs"
fi
if grep -q 'release-suggest.sh' "$ROOT/README.md" && grep -q 'x.y+1.0' "$ROOT/README.md" && grep -q 'release:skip' "$ROOT/README.md" && grep -q 'automatically' "$ROOT/README.md"; then
  ok "README documents automatic releases and bump recommendation"
else
  bad "README does not document automatic releases and bump recommendation"
fi

printf '%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
