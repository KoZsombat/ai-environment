#!/bin/sh
# Proves landing loop start/evaluate/sample behavior offline.
# usage: sh dev/tests/landing-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
TOOL="$ROOT/scripts/landing.py"
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
TMP=$(mktemp -d)
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_COMMON_DIR
trap 'rm -rf "$TMP"' EXIT INT TERM
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

repo="$TMP/repo"
mkdir -p "$repo/scripts" "$repo/docs"
git -C "$repo" init -q
git -C "$repo" config user.email test@example.com
git -C "$repo" config user.name test
git -C "$repo" commit --allow-empty -qm base
cp "$ROOT/scripts/landing.py" "$repo/scripts/landing.py"
chmod +x "$repo/scripts/landing.py"

if "$PYTHON" "$TOOL" --root "$repo" start 7 >"$TMP/land-start.out" 2>&1 && \
   git -C "$repo" show-ref --verify --quiet refs/heads/spec/issue-7 && \
   [ -d "$repo/.worktrees/issue-7" ]; then
  ok "start creates the issue branch and worktree"
else
  bad "start failed: $(cat "$TMP/land-start.out" 2>/dev/null)"
fi
if "$PYTHON" "$TOOL" --root "$repo" start 7 >/dev/null 2>&1; then
  bad "start allowed a duplicate worktree"
else
  ok "start refuses an existing worktree"
fi
if "$PYTHON" "$TOOL" --root "$repo" start nope >/dev/null 2>&1; then
  bad "start accepted a non-numeric issue"
else
  ok "start refuses a non-numeric issue"
fi

printf 'evidence\n' > "$TMP/ev.txt"
printf 'verify=pass\n' > "$TMP/green.txt"
printf 'verify=fail\n' > "$TMP/red.txt"
printf 'enhancement\n' > "$TMP/labels.txt"
printf 'one-way\n' > "$TMP/oneway.txt"
if "$PYTHON" "$TOOL" --root "$repo" evaluate --checks "$TMP/green.txt" --evidence "$TMP/ev.txt" --labels "$TMP/labels.txt" >"$TMP/land-eval.out" 2>&1; then
  ok "green checks plus evidence lands"
else
  bad "green gates did not land: $(cat "$TMP/land-eval.out")"
fi
if "$PYTHON" "$TOOL" evaluate --checks "$TMP/red.txt" --evidence "$TMP/ev.txt" --labels "$TMP/labels.txt" >/dev/null 2>&1; then
  bad "failing check landed"
else
  ok "failing required check cannot land"
fi
if "$PYTHON" "$TOOL" evaluate --checks "$TMP/green.txt" --evidence "$TMP/missing.txt" --labels "$TMP/labels.txt" >/dev/null 2>&1; then
  bad "missing evidence landed"
else
  ok "missing evidence cannot land"
fi
if "$PYTHON" "$TOOL" evaluate --checks "$TMP/green.txt" --evidence "$TMP/ev.txt" --labels "$TMP/oneway.txt" >/dev/null 2>&1; then
  bad "one-way issue landed"
else
  ok "one-way issue cannot land without human approval"
fi

# tracker.sh start delegates to the landing helper.
printf 'tracker: none\nrepo: none\nmaintainers: none\nready_label: spec:ready\ntask_label: spec:task\nspecs: docs/specs\nevidence: docs/evidence\ndecisions: docs/decisions.md\ncontext: docs/CONTEXT.md\nstarter: README.md\n' > "$repo/docs/tracker.md"
cp "$ROOT/scripts/tracker.sh" "$repo/scripts/tracker.sh"
(cd "$repo" && sh scripts/tracker.sh start 8 >"$TMP/land-tracker.out" 2>&1)
if git -C "$repo" show-ref --verify --quiet refs/heads/spec/issue-8 && [ -d "$repo/.worktrees/issue-8" ]; then
  ok "tracker.sh start creates branch and worktree"
else
  bad "tracker.sh start failed: $(cat "$TMP/land-tracker.out" 2>/dev/null)"
fi

printf 'pr1\npr2\npr3\n' > "$TMP/merged.txt"
out=$("$PYTHON" "$TOOL" --root "$repo" sample --merged "$TMP/merged.txt" --every 2 2>&1)
if printf '%s\n' "$out" | grep -q 'sampled 2 of 3 merged PRs' && printf '%s\n' "$out" | grep -q 'pr2'; then
  ok "merged PR sampling report picks a deterministic sample"
else
  bad "sample report: $out"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
