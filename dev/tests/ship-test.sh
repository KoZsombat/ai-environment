#!/bin/sh
# Proves ship skill, pr_state.py offline parsing, review loop, PR and comment rules.
# usage: sh dev/tests/ship-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
SKILL="$ROOT/skills/ship/SKILL.md"
SCRIPT="$ROOT/skills/ship/scripts/pr_state.py"
PR="$ROOT/skills/loop/references/pr.md"
CONTRIBUTE="$ROOT/skills/contribute/SKILL.md"
LOOP="$ROOT/skills/loop/SKILL.md"
REVIEW_LOOP="$ROOT/skills/code-review/references/review-loop.md"
CODE_REVIEW="$ROOT/skills/code-review/SKILL.md"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

if [ -f "$SKILL" ] && grep -q 'name: ship' "$SKILL" && grep -q '^> Original to this repo' "$SKILL"; then
  ok "ship skill exists with source line"
else
  bad "ship skill missing"
fi
for token in 'grants no permissions' 'ready' 'merge' 'pr_state.py' '--force-with-lease' '## Merge gate' 'CodeRabbit' '--admin' 'Stop conditions' 'WIP:'; do
  if grep -qF -- "$token" "$SKILL"; then
    ok "ship names: $token"
  else
    bad "ship missing: $token"
  fi
done
for token in 'preview URL' 'CI preview job' 'screenshots and logs' 'latest head' 'docs/evidence/<slug>/' 'do not pretend' '## Preview'; do
  if grep -qF -- "$token" "$SKILL"; then
    ok "ship names: $token"
  else
    bad "ship missing: $token"
  fi
done
if grep -qF "Never merge without the user's explicit request" "$SKILL" && grep -qF 'ready mode never merges' "$SKILL"; then
  ok "ship keeps the explicit-only merge rule"
else
  bad "ship dropped the explicit-only merge rule"
fi

if [ -f "$SCRIPT" ]; then
  ok "pr_state.py exists"
else
  bad "pr_state.py missing"
fi

cat > "$TMP/ready.json" <<'EOF'
{"number":16,"state":"OPEN","isDraft":false,"mergeable":"MERGEABLE","mergeStateStatus":"CLEAN","reviewDecision":"APPROVED","headRefOid":"abc123","baseRefName":"main","statusCheckRollup":[{"__typename":"CheckRun","name":"build","status":"COMPLETED","conclusion":"SUCCESS"},{"context":"lint","state":"SUCCESS"}],"comments":[],"reviews":[{"author":{"login":"alice"},"state":"APPROVED","submittedAt":"2026-12-19T10:00:00Z"}]}
EOF
cat > "$TMP/pending.json" <<'EOF'
{"number":16,"state":"OPEN","isDraft":false,"mergeable":"UNKNOWN","mergeStateStatus":"UNKNOWN","reviewDecision":"APPROVED","headRefOid":"abc123","baseRefName":"main","statusCheckRollup":[{"name":"build","status":"IN_PROGRESS","conclusion":""}],"comments":[],"reviews":[{"author":{"login":"alice"},"state":"APPROVED","submittedAt":"2026-12-19T10:00:00Z"}]}
EOF
cat > "$TMP/hold.json" <<'EOF'
{"number":16,"state":"OPEN","isDraft":false,"mergeable":"CONFLICTING","mergeStateStatus":"DIRTY","reviewDecision":"CHANGES_REQUESTED","headRefOid":"abc123","baseRefName":"main","statusCheckRollup":[{"name":"build","status":"COMPLETED","conclusion":"FAILURE"}],"comments":[{"author":{"login":"reporter"},"createdAt":"2026-12-19T09:00:00Z","body":"old comment"},{"author":{"login":"alice"},"createdAt":"2026-12-19T11:00:00Z","body":"new comment\nmore detail"}],"reviews":[{"author":{"login":"alice"},"state":"CHANGES_REQUESTED","submittedAt":"2026-12-19T11:05:00Z"}]}
EOF

"$PYTHON" "$SCRIPT" --json-file "$TMP/ready.json" > "$TMP/ready.out" 2>&1
code=$?
if [ "$code" -eq 0 ] && grep -q 'gate: ready' "$TMP/ready.out" && grep -q 'checks: 2 pass, 0 fail, 0 pending' "$TMP/ready.out"; then
  ok "pr_state reports a ready gate (exit 0)"
else
  bad "ready fixture: exit $code $(cat "$TMP/ready.out")"
fi

"$PYTHON" "$SCRIPT" --json-file "$TMP/pending.json" > "$TMP/pending.out" 2>&1
code=$?
if [ "$code" -eq 3 ] && grep -q 'gate: pending' "$TMP/pending.out" && grep -q '1 pending check' "$TMP/pending.out"; then
  ok "pr_state reports pending checks (exit 3)"
else
  bad "pending fixture: exit $code $(cat "$TMP/pending.out")"
fi

"$PYTHON" "$SCRIPT" --json-file "$TMP/hold.json" --since "2026-12-19T10:00:00Z" > "$TMP/hold.out" 2>&1
code=$?
if [ "$code" -eq 2 ] && grep -q 'gate: hold' "$TMP/hold.out" && grep -q 'new comments: 1' "$TMP/hold.out" && grep -q 'new comment' "$TMP/hold.out" && grep -q 'changes requested by alice' "$TMP/hold.out"; then
  ok "pr_state reports hold blockers and only newer comments (exit 2)"
else
  bad "hold fixture: exit $code $(cat "$TMP/hold.out")"
fi

"$PYTHON" "$SCRIPT" > "$TMP/empty.out" 2>&1
if [ "$?" -eq 1 ] && grep -q 'pass a PR number or --json-file' "$TMP/empty.out"; then
  ok "pr_state refuses missing input"
else
  bad "pr_state missing-input check: $(cat "$TMP/empty.out")"
fi

for token in 'Title and attribution' 'Agent:' 'existing open PR' 'REST' 'Tests kept: none' 'gh pr list --state open'; do
  if grep -qF -- "$token" "$PR"; then
    ok "pr.md names: $token"
  else
    bad "pr.md missing: $token"
  fi
done
if grep -qi 'stop at' "$PR"; then
  ok "pr.md keeps the stop-at-opening rule"
else
  bad "pr.md dropped the stop-at rule"
fi

for token in 'existing open PR' 'attribution' 'resolve a thread' 'REST'; do
  if grep -qF -- "$token" "$CONTRIBUTE"; then
    ok "contribute names: $token"
  else
    bad "contribute missing: $token"
  fi
done

if [ -f "$REVIEW_LOOP" ] && grep -qF 'review-loop.md' "$CODE_REVIEW" && \
   grep -qF 'Default: 2 rounds' "$REVIEW_LOOP" && \
   grep -qF 'VERDICT: APPROVE or CHANGES' "$REVIEW_LOOP"; then
  ok "code-review links the bounded review loop"
else
  bad "review loop reference missing or unlinked"
fi
if grep -qF 'Stop at opening the PR unless' "$LOOP" && grep -qF '`ship`' "$LOOP"; then
  ok "loop routes post-PR work to ship"
else
  bad "loop does not route post-PR work to ship"
fi
if grep -qF 'tests/ship-test.sh' "$ROOT/verify.sh" && grep -qF 'tests/handoff-test.sh' "$ROOT/verify.sh"; then
  ok "verify.sh runs both delivery tests"
else
  bad "verify.sh does not run both delivery tests"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
