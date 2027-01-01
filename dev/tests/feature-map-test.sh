#!/bin/sh
# Proves the feature-map check warns on drift and never crashes.
# usage: sh dev/tests/feature-map-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
CHECK="$ROOT/skills/create-verification-skill/references/check-feature-map.sh"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# A pre-commit hook exports GIT_DIR and friends; the fixture repo must not
# inherit pointers into the caller's repository.
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY \
  GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_COMMON_DIR GIT_NAMESPACE \
  GIT_PREFIX GIT_CEILING_DIRECTORIES GIT_CONFIG GIT_CONFIG_PARAMETERS

pass=0
fail=0

ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

cd "$TMP" || exit 1
git init -q
git config user.email test@example.com
git config user.name test
mkdir -p docs src
printf 'one\n' > src/app.js
printf 'other\n' > src/other.js
printf 'util\n' > src/util.js
git add -A
git commit -qm base
sha=$(git rev-parse HEAD)

write_map() {
  cat > docs/feature-map.md <<EOF
# Feature map: test

synced-at: $1

| Feature | Paths | How a user reaches it | How to drive it | Evidence that proves it |
| --- | --- | --- | --- | --- |
| App | src/app.js, src/util.js | home | open it | screenshot |
| Other | - | menu | click it | log line |
EOF
}

write_map "$sha"
git add -A
git commit -qm map

# Fresh map: no stale line, exit 0, default path works.
out=$(sh "$CHECK" 2>&1)
status=$?
if [ "$status" -eq 0 ] && ! printf '%s' "$out" | grep -q '^stale:'; then
  ok "fresh map is silent and exits 0"
else
  bad "fresh map: exit $status, output '$out'"
fi

# A change to a mapped path is reported, exit still 0.
printf 'two\n' >> src/app.js
out=$(sh "$CHECK" docs/feature-map.md 2>&1)
status=$?
if [ "$status" -eq 0 ] && printf '%s\n' "$out" | grep -qx 'stale: src/app.js'; then
  ok "mapped change prints stale and exits 0"
else
  bad "mapped change: exit $status, output '$out'"
fi

# An unmapped change stays silent.
git checkout -q -- src/app.js
printf 'changed\n' >> src/other.js
out=$(sh "$CHECK" docs/feature-map.md 2>&1)
status=$?
if [ "$status" -eq 0 ] && [ -z "$out" ]; then
  ok "unmapped change is silent"
else
  bad "unmapped change: exit $status, output '$out'"
fi

# A missing marker warns, never crashes.
printf '# Feature map: test\n\n| Feature | Paths |\n| --- | --- |\n| App | src/app.js |\n' > docs/feature-map.md
out=$(sh "$CHECK" docs/feature-map.md 2>&1)
status=$?
if [ "$status" -eq 0 ] && printf '%s\n' "$out" | grep -q '^warning:'; then
  ok "missing marker prints warning and exits 0"
else
  bad "missing marker: exit $status, output '$out'"
fi

# An unknown sha warns, never crashes.
write_map 0123456789abcdef0123456789abcdef01234567
out=$(sh "$CHECK" docs/feature-map.md 2>&1)
status=$?
if [ "$status" -eq 0 ] && printf '%s\n' "$out" | grep -q '^warning:'; then
  ok "unknown sha prints warning and exits 0"
else
  bad "unknown sha: exit $status, output '$out'"
fi

# A malformed table does not crash.
printf '# Feature map: test\n\nsynced-at: %s\n\n| Feature | Evidence |\n| --- | --- |\n| App | screenshot |\n' "$sha" > docs/feature-map.md
out=$(sh "$CHECK" docs/feature-map.md 2>&1)
status=$?
if [ "$status" -eq 0 ]; then
  ok "table without a Paths column stays quiet"
else
  bad "malformed table: exit $status, output '$out'"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
