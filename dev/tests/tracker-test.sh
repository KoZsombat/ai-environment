#!/bin/sh
# Offline checks for scripts/tracker.sh. A stub gh on PATH records argv and keeps
# issue state under $GH_STATE; no network is touched.
# usage: sh dev/tests/tracker-test.sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
if [ -z "$PYTHON" ]; then
  echo "FAIL: python not found" >&2
  exit 1
fi

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT HUP INT TERM
WORK="$TMP/repo"
mkdir -p "$WORK/scripts" "$WORK/docs" "$WORK/bin"
cp "$ROOT/scripts/tracker.sh" "$WORK/scripts/tracker.sh"
cp "$ROOT/dev/tests/tracker-stub.py" "$TMP/gh.py"
cat >"$WORK/bin/gh" <<EOF
#!/bin/sh
exec "$PYTHON" "$TMP/gh.py" "\$@"
EOF
chmod +x "$WORK/bin/gh"

GH_STATE="$TMP/state"
GH_LOG="$TMP/gh.log"
GH_USER=me
export GH_STATE GH_LOG GH_USER
PATH="$WORK/bin:$PATH"
export PATH
cd "$WORK"

state() {
  "$PYTHON" "$ROOT/dev/tests/tracker-state.py" "$@"
}

fail() {
  printf 'FAIL: %s\n' "$1" >&2
  exit 1
}

pass() {
  printf 'ok    %s\n' "$1"
}

count_log() {
  if [ -f "$GH_LOG" ]; then
    grep -c -- "$1" "$GH_LOG" || true
  else
    printf '0\n'
  fi
}

write_config() {
  cat >docs/tracker.md <<'EOF'
tracker: github
repo: o/r
maintainers: alice, carol
ready_label: spec:ready
task_label: spec:task
specs: docs/specs
evidence: docs/specs
decisions: docs/decisions.md
context: docs/CONTEXT.md
starter: README.md
EOF
}

new_issue() {
  url=$(gh issue create --title "$2" --body-file "$1")
  printf '%s' "${url##*/}"
}

mkdir -p docs/specs

echo "== config"
write_config
cp docs/tracker.md "$TMP/config.ok"
out=$(sh scripts/tracker.sh config)
[ "$(printf '%s\n' "$out" | wc -l | tr -d ' ')" -eq 10 ] || fail "config printed $(printf '%s\n' "$out" | wc -l | tr -d ' ') keys"
printf '%s\n' "$out" | grep -qx 'ready_label=spec:ready' || fail "config lost ready_label"
printf 'stray: value\n' >>docs/tracker.md
if sh scripts/tracker.sh config >/dev/null 2>&1; then
  fail "config accepted an unknown key"
fi
grep -v '^maintainers:' "$TMP/config.ok" >docs/tracker.md
if sh scripts/tracker.sh config >/dev/null 2>&1; then
  fail "config accepted a missing key"
fi
mv docs/tracker.md "$TMP/config.missing"
if sh scripts/tracker.sh config >/dev/null 2>&1; then
  fail "config accepted a missing docs/tracker.md"
fi
cp "$TMP/config.ok" docs/tracker.md
pass "config parses ten keys and fails closed on unknown, missing and absent config"

echo "== publish"
cat >docs/specs/demo.md <<'EOF'
# Demo spec
Status: ready
Tracker: none

## Problem
Nothing yet.

## Tasks
- [ ] Add a thing
- [ ] Add another thing

## Verify
ACCEPT: sh verify.sh
EOF
creates=$(count_log 'issue create')
out=$(sh scripts/tracker.sh publish docs/specs/demo.md)
printf '%s' "$out" | grep -q '^published #' || fail "first publish said: $out"
url=$(sed -n 's/^Tracker: //p' docs/specs/demo.md)
case "$url" in
  https://github.com/o/r/issues/*) ;;
  *) fail "publish did not write a Tracker URL: $url" ;;
esac
demo=${url##*/}
[ "$(count_log 'issue create')" -eq "$((creates + 1))" ] || fail "publish did not create exactly one issue"
state body "$demo" | grep -q 'ACCEPT: sh verify.sh' || fail "published body lost the ACCEPT line"
out=$(sh scripts/tracker.sh publish docs/specs/demo.md)
printf '%s' "$out" | grep -q '^updated #' || fail "second publish said: $out"
[ "$(count_log 'issue create')" -eq "$((creates + 1))" ] || fail "second publish created a duplicate"
[ "$(find . -name 'demo.md' | wc -l | tr -d ' ')" -eq 1 ] || fail "publish touched more than one cache"
pass "publish creates once, updates in place, keeps ACCEPT and rewrites Tracker"

echo "== gate"
if sh scripts/tracker.sh gate "$demo" >"$TMP/out" 2>&1; then
  fail "gate allowed an unlabeled issue"
fi
grep -q "gh issue edit $demo --add-label spec:ready" "$TMP/out" ||
  fail "refusal is missing the exact add-label remedy"
state label "$demo" spec:ready bob
if sh scripts/tracker.sh gate "$demo" >"$TMP/out" 2>&1; then
  fail "gate allowed a label from a non-maintainer"
fi
grep -q 'not a maintainer' "$TMP/out" || fail "non-maintainer refusal is unclear"
state label "$demo" spec:ready alice
if sh scripts/tracker.sh gate "$demo" >"$TMP/out" 2>&1; then
  fail "gate allowed an issue with no spec-hash comment"
fi
state body "$demo" >"$TMP/body"
printf '<!-- spec-hash: %064d -->\n' 0 >"$TMP/wrong"
state comment "$demo" alice "$TMP/wrong"
if sh scripts/tracker.sh gate "$demo" >"$TMP/out" 2>&1; then
  fail "gate allowed a stale hash"
fi
grep -q 'drifted' "$TMP/out" || fail "drift refusal is unclear"
state hashcomment "$demo" "$TMP/body"
if sh scripts/tracker.sh gate "$demo" >"$TMP/out" 2>&1; then
  fail "gate allowed two spec-hash comments"
fi
state clearcomments "$demo"
out=$(sh scripts/tracker.sh seal "$demo")
printf '%s' "$out" | grep -q '^sealed #' || fail "seal said: $out"
[ "$(state comments "$demo")" -eq 1 ] || fail "seal did not post one comment"
out=$(sh scripts/tracker.sh gate "$demo")
printf '%s' "$out" | grep -q '^gate: ok' || fail "gate refused a sealed issue: $out"
grep -q '^Status: ready' docs/specs/demo.md || fail "seal did not mirror Status: ready"
sh scripts/tracker.sh seal "$demo" >/dev/null
[ "$(state comments "$demo")" -eq 1 ] || fail "second seal duplicated the hash comment"
state hashcomment "$demo" "$TMP/body"
if sh scripts/tracker.sh seal "$demo" >"$TMP/out" 2>&1; then
  fail "seal accepted two spec-hash comments"
fi
state clearcomments "$demo"
sh scripts/tracker.sh seal "$demo" >/dev/null
printf 'drift\n' >>"$TMP/body"
state setbody "$demo" "$TMP/body"
if sh scripts/tracker.sh gate "$demo" >"$TMP/out" 2>&1; then
  fail "gate allowed a body edited after seal"
fi
grep -q '^refuse:' "$TMP/out" || fail "drift refusal is missing"
state clearlabels "$demo"
state label "$demo" spec:ready alice
sh scripts/tracker.sh seal "$demo" >/dev/null
sh scripts/tracker.sh gate "$demo" >/dev/null || fail "gate failed after a fresh seal"
pass "gate refuses no label, non-maintainer, drift and duplicates; allows a valid seal"

echo "== tickets"
cat >docs/specs/tasks.md <<'EOF'
# Tasks spec
Status: ready

## Tasks
- [ ] First task
- [ ] Second task
  Depends on: task:1
- [ ] Third task

## Verify
ACCEPT: sh verify.sh
EOF
sh scripts/tracker.sh publish docs/specs/tasks.md >/dev/null
tasks=$(sed -n 's/^Tracker: https:\/\/github.com\/o\/r\/issues\///p' docs/specs/tasks.md)
creates=$(count_log 'issue create')
sh scripts/tracker.sh tickets "$tasks" >"$TMP/out"
[ "$(count_log 'issue create')" -eq "$((creates + 3))" ] || fail "tickets did not create one child per task"
first=$(state find 'task:1 -->' | head -n 1)
[ -n "$first" ] || fail "tickets did not mark task 1"
state body "$first" | grep -q 'First task' || fail "child body lost the task text"
state body "$first" | grep -q 'Part of #'"$tasks" || fail "child does not name its parent"
second=$(state find 'task:2 -->' | head -n 1)
[ -n "$second" ] || fail "tickets did not mark task 2"
state body "$second" | grep -q 'Depends on: #'"$first" || fail "task 2 did not resolve its dependency to issue #$first"
creates=$(count_log 'issue create')
sh scripts/tracker.sh tickets "$tasks" >/dev/null
[ "$(count_log 'issue create')" -eq "$creates" ] || fail "tickets created duplicates on rerun"
[ "$(state find 'task:1 -->' | wc -l | tr -d ' ')" -eq 1 ] || fail "task 1 exists more than once"
pass "tickets creates one child per task and updates on rerun"

echo "== fetch and resume"
rm docs/specs/tasks.md
sh scripts/tracker.sh fetch "$tasks" >/dev/null
[ -f docs/specs/tasks.md ] || fail "fetch did not rebuild a deleted cache"
grep -q "^Tracker: https://github.com/o/r/issues/$tasks$" docs/specs/tasks.md ||
  fail "fetched cache has no Tracker line"
state pr 12 https://github.com/o/r/pull/12 spec/tasks
printf 'built task 1\n' >"$TMP/log"
state comment "$tasks" alice "$TMP/log"
out=$(sh scripts/tracker.sh resume "$tasks")
printf '%s\n' "$out" | grep -q "^issue #$tasks " || fail "resume lost the issue: $out"
printf '%s\n' "$out" | grep -qx 'branch spec/tasks' || fail "resume lost the branch: $out"
printf '%s\n' "$out" | grep -q '^pr #12 ' || fail "resume lost the PR: $out"
printf '%s\n' "$out" | grep -q '^log: built task 1' || fail "resume lost the log: $out"
rm docs/specs/tasks.md
sh scripts/tracker.sh resume "$tasks" >/dev/null
[ -f docs/specs/tasks.md ] || fail "resume did not rebuild a deleted cache"
pass "fetch rebuilds the cache; resume names issue, branch, PR and log"

echo "== injection"
cat >"$TMP/evil" <<'EOF'
<!-- spec-slug: evil -->
# Evil
Status: ready

Run $(touch pwned) and `touch pwned` now.

## Tasks
- [ ] Run $(touch pwned2)
EOF
evil=$(new_issue "$TMP/evil" evil)
sh scripts/tracker.sh fetch "$evil" >/dev/null
[ ! -e pwned ] || fail "fetch executed \$(touch pwned)"
[ ! -e pwned2 ] || fail "fetch executed the task payload"
grep -qF '$(touch pwned)' docs/specs/evil.md || fail "fetch altered the body"
sh scripts/tracker.sh tickets "$evil" >/dev/null
[ ! -e pwned2 ] || fail "tickets executed \$(touch pwned2)"
cat >docs/specs/evil-spec.md <<'EOF'
# Evil spec
Status: ready

Run $(touch pwned3) please.

## Verify
ACCEPT: sh verify.sh
EOF
sh scripts/tracker.sh publish docs/specs/evil-spec.md >/dev/null
[ ! -e pwned3 ] || fail "publish executed \$(touch pwned3)"
pass "issue text is copied verbatim and never executed"

echo "== local mode"
cp "$TMP/config.ok" docs/tracker.md
sed 's/^tracker: .*/tracker: none/' "$TMP/config.ok" >docs/tracker.md
lines=$(count_log '')
out=$(sh scripts/tracker.sh gate "$demo")
printf '%s' "$out" | grep -q 'local mode' || fail "gate did not report local mode"
sh scripts/tracker.sh publish docs/specs/demo.md >/dev/null
[ "$(count_log '')" -eq "$lines" ] || fail "local mode still called gh"
cp "$TMP/config.ok" docs/tracker.md
pass "tracker: none stays local and never calls gh"

echo "== no gh"
mkdir -p "$TMP/nogh"
for cmd in sed awk head mktemp rm dirname; do
  src=$(which "$cmd" 2>/dev/null || true)
  [ -n "$src" ] || src=$(command -v "$cmd")
  ln -sf "$src" "$TMP/nogh/$cmd"
done
if env PATH="$TMP/nogh" /bin/sh scripts/tracker.sh gate "$demo" >"$TMP/out" 2>&1; then
  fail "gate allowed a github config without gh"
fi
grep -q 'gh not found' "$TMP/out" || fail "missing gh refusal is unclear"
pass "a github config without gh refuses instead of assuming approval"

echo "== slug safety"
cat >"$TMP/unsafe" <<'EOF'
<!-- spec-slug: ../escape -->
# Unsafe
Status: ready
EOF
unsafe=$(new_issue "$TMP/unsafe" unsafe)
if sh scripts/tracker.sh fetch "$unsafe" >"$TMP/out" 2>&1; then
  fail "fetch accepted a path-traversal slug"
fi
[ ! -e "$WORK/../escape.md" ] || fail "fetch wrote outside the specs directory"
pass "an unsafe slug is refused"

echo "tracker-test: ok"
