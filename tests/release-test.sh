#!/bin/sh
# Tests the version bump and the generated changelog entry.
set -eu

# A pre-commit hook exports GIT_DIR and GIT_INDEX_FILE; the fixture below makes
# its own repo and must not inherit the caller's index.
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR GIT_NAMESPACE GIT_PREFIX

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

pass=0
fail=0
ok() { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
check() {
  if [ "$2" = "$3" ]; then ok "$1"; else bad "$1 (got $2, expected $3)"; fi
}

check "patch bumps the last number" "$(sh "$ROOT/scripts/next-version.sh" patch v1.2.3)" "v1.2.4"
check "minor zeroes the last number" "$(sh "$ROOT/scripts/next-version.sh" minor v1.2.3)" "v1.3.0"
check "major zeroes the middle and last" "$(sh "$ROOT/scripts/next-version.sh" major v1.2.3)" "v2.0.0"
check "no tags starts at v0.0.1" "$(sh "$ROOT/scripts/next-version.sh" patch v0.0.0)" "v0.0.1"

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

workflow="$ROOT/.github/workflows/release.yml"
if grep -q 'release:skip' "$workflow" && grep -q 'skip_label' "$workflow"; then
  ok "release workflow skips PRs labeled release:skip"
else
  bad "release workflow does not handle release:skip"
fi
if grep -q 'release:skip' "$ROOT/README.md"; then
  ok "README documents release:skip"
else
  bad "README does not document release:skip"
fi

printf '%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
