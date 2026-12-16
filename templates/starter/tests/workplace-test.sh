#!/bin/sh
# Workplace gates must fail on malformed state and stay silent when clean.
set -eu

# Fixtures make their own repos; keep hook env from leaking into them.
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR GIT_NAMESPACE GIT_PREFIX

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
CHECK_MISTAKES="$ROOT/scripts/check-mistakes.sh"
CHECK_MAP="$ROOT/scripts/check-feature-map.sh"
CHECK_PROGRAM="$ROOT/scripts/program-check.sh"

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

gitq() { git -c user.name=verify -c user.email=verify@example.invalid "$@"; }

fail() { echo "FAIL: $*" >&2; exit 1; }

expect_pass() {
  label=$1
  shift
  if out=$(sh "$@" 2>&1); then :; else fail "$label exited nonzero: $out"; fi
  [ -z "$out" ] || fail "$label was not silent: $out"
}

expect_fail() {
  label=$1
  shift
  if out=$(sh "$@" 2>&1); then fail "$label passed: $out"; fi
  [ -n "$out" ] || fail "$label failed without an error message"
}

# Mistake table.
expect_pass "missing mistakes file" "$CHECK_MISTAKES" "$TMP/no-mistakes.md"

cat > "$TMP/mistakes-ok.md" <<'EOF'
# Mistakes and gates

| mistake | enforcer | level | replay proof | status |
| --- | --- | --- | --- | --- |
| ignored errors | no-silent-catch | lint | sh tests/catch-test.sh | active |
EOF
expect_pass "valid mistakes table" "$CHECK_MISTAKES" "$TMP/mistakes-ok.md"

cat > "$TMP/mistakes-schema.md" <<'EOF'
| mistake | enforcer | level | replay proof | status |
| --- | --- | --- | --- | --- |
| implicit type | config | types | sh test.sh | active |
| repeated shortcut | hook | hook | sh hook.sh | proposed |
| old rule | old config | docs | sh old.sh | dropped |
EOF
expect_pass "mistake table accepts types, hook, proposed and dropped" "$CHECK_MISTAKES" "$TMP/mistakes-schema.md"

cat > "$TMP/mistakes-missing.md" <<'EOF'
| mistake | enforcer | level | replay proof | status |
| --- | --- | --- | --- | --- |
| ignored errors | no-silent-catch | lint | sh tests/catch-test.sh | |
EOF
expect_fail "mistake row with missing field" "$CHECK_MISTAKES" "$TMP/mistakes-missing.md"

cat > "$TMP/mistakes-level.md" <<'EOF'
| mistake | enforcer | level | replay proof | status |
| --- | --- | --- | --- | --- |
| ignored errors | no-silent-catch | vibes | sh tests/catch-test.sh | active |
EOF
expect_fail "mistake row with invalid level" "$CHECK_MISTAKES" "$TMP/mistakes-level.md"

cat > "$TMP/mistakes-status.md" <<'EOF'
| mistake | enforcer | level | replay proof | status |
| --- | --- | --- | --- | --- |
| ignored errors | no-silent-catch | lint | sh tests/catch-test.sh | pending |
EOF
expect_fail "mistake row with invalid status" "$CHECK_MISTAKES" "$TMP/mistakes-status.md"

cat > "$TMP/mistakes-header.md" <<'EOF'
| mistake | enforcer | level | status |
| --- | --- | --- | --- |
EOF
expect_fail "mistake table with malformed header" "$CHECK_MISTAKES" "$TMP/mistakes-header.md"

# Program table.
mkdir -p "$TMP/prog/docs/specs"
cat > "$TMP/prog/docs/specs/ready.md" <<'EOF'
# Ready

Status: ready

ACCEPT: sh verify.sh
EOF
cat > "$TMP/prog/docs/specs/done.md" <<'EOF'
# Done

Status: done

ACCEPT: sh verify.sh
EOF
cat > "$TMP/prog/docs/specs/draft.md" <<'EOF'
# Draft

Status: draft

ACCEPT: sh verify.sh
EOF
cat > "$TMP/prog/docs/specs/noaccept.md" <<'EOF'
# No accept

Status: ready
EOF

mkdir -p "$TMP/empty"
(
  cd "$TMP/empty"
  expect_pass "missing default program" "$CHECK_PROGRAM"
)

cd "$TMP/prog"
cat > docs/program.md <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| alpha | docs/specs/ready.md | 1 | src/alpha | queued |
| beta | docs/specs/done.md | 2 | src/beta, tests/beta | done |
EOF
expect_pass "valid program with ready and done specs" "$CHECK_PROGRAM"

cat > "$TMP/prog/same-feature.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| alpha | docs/specs/ready.md | 1 | src/alpha, src/alpha/file.py | queued |
EOF
expect_pass "one feature may own a directory and a child path" "$CHECK_PROGRAM" "$TMP/prog/same-feature.md"

cat > "$TMP/prog/overlap-same-wave.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| alpha | docs/specs/ready.md | 1 | src/alpha | queued |
| beta | docs/specs/ready.md | 1 | src/alpha/file.py | queued |
EOF
expect_fail "same-wave overlapping owned paths" "$CHECK_PROGRAM" "$TMP/prog/overlap-same-wave.md"

cat > "$TMP/prog/overlap-other-wave.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| alpha | docs/specs/ready.md | 1 | src/alpha | queued |
| beta | docs/specs/ready.md | 2 | src/alpha/file.py | queued |
EOF
expect_pass "same owned paths in different waves" "$CHECK_PROGRAM" "$TMP/prog/overlap-other-wave.md"

cat > "$TMP/prog/draft.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| gamma | docs/specs/draft.md | 1 | src/gamma | queued |
EOF
expect_fail "program row with draft spec" "$CHECK_PROGRAM" "$TMP/prog/draft.md"

cat > "$TMP/prog/missing.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| delta | docs/specs/missing.md | 1 | src/delta | queued |
EOF
expect_fail "program row with missing spec" "$CHECK_PROGRAM" "$TMP/prog/missing.md"

cat > "$TMP/prog/noaccept.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| epsilon | docs/specs/noaccept.md | 1 | src/epsilon | queued |
EOF
expect_fail "program row with spec lacking ACCEPT" "$CHECK_PROGRAM" "$TMP/prog/noaccept.md"

cat > "$TMP/prog/duplicate.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| alpha | docs/specs/ready.md | 1 | src/alpha | queued |
| alpha | docs/specs/done.md | 2 | src/beta | queued |
EOF
expect_fail "duplicate feature in program" "$CHECK_PROGRAM" "$TMP/prog/duplicate.md"

cat > "$TMP/prog/bad-wave.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| alpha | docs/specs/ready.md | one | src/alpha | queued |
EOF
expect_fail "program row with non-numeric wave" "$CHECK_PROGRAM" "$TMP/prog/bad-wave.md"

cat > "$TMP/prog/bad-status.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| alpha | docs/specs/ready.md | 1 | src/alpha | shipped |
EOF
expect_fail "program row with unknown status" "$CHECK_PROGRAM" "$TMP/prog/bad-status.md"

cat > "$TMP/prog/bad-header.md" <<'EOF'
| feature | spec | wave | status |
| --- | --- | --- | --- |
EOF
expect_fail "program table with malformed header" "$CHECK_PROGRAM" "$TMP/prog/bad-header.md"

# Feature map drift reports stale paths and still exits 0.
mkdir -p "$TMP/map/docs" "$TMP/map/src"
cd "$TMP/map"
gitq init -q
printf 'one\n' > src/app.txt
cat > docs/feature-map.md <<'EOF'
# Feature map

synced-at: -

| Feature | Paths | How a user reaches it | How to drive it | Evidence that proves it |
| --- | --- | --- | --- | --- |
| app | src/app.txt | open the app | sh verify.sh | tests/app-test.sh |
EOF
gitq add -A
gitq commit -qm fixture

sed "s/^synced-at: .*/synced-at: -/" docs/feature-map.md > "$TMP/map/map-dash.md"
expect_pass "feature map with synced-at dash" "$CHECK_MAP" "$TMP/map/map-dash.md"

sha=$(git rev-parse HEAD)
sed "s/^synced-at: .*/synced-at: $sha/" docs/feature-map.md > "$TMP/map/map-sha.md"
mv "$TMP/map/map-sha.md" docs/feature-map.md
gitq commit -qam "record sync point"

expect_pass "fresh feature map" "$CHECK_MAP" docs/feature-map.md

printf 'two\n' >> src/app.txt
gitq commit -qam "change mapped file"
if out=$(sh "$CHECK_MAP" docs/feature-map.md); then :; else fail "stale feature map exited nonzero"; fi
printf '%s\n' "$out" | grep -q '^stale: src/app.txt$' || fail "stale feature map missed src/app.txt: $out"

echo "workplace-test: ok"
