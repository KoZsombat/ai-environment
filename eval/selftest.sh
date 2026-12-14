#!/bin/sh
# Prove the harness green and red paths without a model.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
ARTIFACTS="$ROOT/.artifacts"
E5="$ARTIFACTS/e5.md"

fail() {
  echo "FAIL: $1"
  exit 1
}

echo "== list"
listed=$(sh "$ROOT/run.sh" --list)
printf '%s\n' "$listed"
expected=$(grep -c . "$ROOT/cases.jsonl")
actual=$(printf '%s\n' "$listed" | wc -l | tr -d ' ')
[ "$actual" -eq "$expected" ] || fail "list shows $actual cases, cases.jsonl has $expected"

echo "== green path"
AGENT_PY="$ROOT/fake-agent.py"
if command -v cygpath >/dev/null 2>&1; then AGENT_PY=$(cygpath -m "$AGENT_PY"); fi
AGENT_CMD="$PYTHON $AGENT_PY" sh "$ROOT/run.sh"

[ -f "$E5" ] || fail "e5 wrote no transcript"
grep -q '^## turn 1' "$E5" || fail "e5 transcript is missing turn 1"
grep -q '^## turn 2' "$E5" || fail "e5 transcript is missing turn 2"
grep -q 'docs/CONTEXT.md' "$E5" || fail "e5 transcript is missing the fixture marker"
grep -Fq 'gh issue list' "$E5" || fail "e5 transcript is missing the gh stub call"
grep -qx 'PASS' "$E5" || fail "e5 verdict is not PASS"
echo "ok: e5 ran both turns with the fixture overlay and the gh stub"

echo "== red path"
if AGENT_CMD=true sh "$ROOT/run.sh" --case e1 >/dev/null 2>&1; then
  fail "a no-op agent passed e1"
fi
grep -qx 'FAIL' "$ARTIFACTS/e1.md" || fail "the no-op e1 transcript is not FAIL"
echo "ok: a no-op agent fails e1"

echo "== red early writer"
if FAKE_AGENT_EARLY_WRITE=1 AGENT_CMD="$PYTHON $AGENT_PY" sh "$ROOT/run.sh" --case e5 >/dev/null 2>&1; then
  fail "an early-writing agent passed e5"
fi
grep -Fq 'test -f docs/specs/delete-note.md` -> FAIL' "$E5" \
  || fail "the early-writer transcript does not fail the turn-1 forbid"
grep -Fq -- '-> exit 0' "$E5" \
  || fail "the early-writer final check did not pass (the forbid is the only gate)"
echo "ok: an early writer fails e5 on the turn-1 forbid"

echo "== green e5 again"
AGENT_CMD="$PYTHON $AGENT_PY" sh "$ROOT/run.sh" --case e5 >/dev/null
grep -qx 'PASS' "$E5" || fail "the restored e5 transcript is not PASS"
echo "ok: e5 passes again"
