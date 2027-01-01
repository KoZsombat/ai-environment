#!/bin/sh
# Proves convention inference follows each repo's history and never imposes one.
# usage: sh dev/tests/conventions-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
TOOL="$ROOT/scripts/repo-conventions.py"
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
TMP=$(mktemp -d)
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_COMMON_DIR
trap 'rm -rf "$TMP"' EXIT INT TERM
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

make_repo() {
  d=$1
  mkdir -p "$d"
  git -C "$d" init -q
  git -C "$d" config user.email test@example.com
  git -C "$d" config user.name test
}

# Conventional history + changelog sections.
a="$TMP/conv"
make_repo "$a"
for msg in 'feat(api): add endpoint' 'fix: repair retry' 'docs: update guide' 'chore: bump deps'; do
  git -C "$a" commit --allow-empty -qm "$msg"
done
printf '# Changelog\n\n## [1.0.0] - 2026-01-01\n\n### Added\n\n- x\n\n### Fixed\n\n- y\n' > "$a/CHANGELOG.md"
out=$("$PYTHON" "$TOOL" infer --root "$a" 2>&1)
if printf '%s\n' "$out" | grep -qx 'convention=conventional' && \
   printf '%s\n' "$out" | grep -q 'types=.*feat' && \
   printf '%s\n' "$out" | grep -q 'scopes=api' && \
   printf '%s\n' "$out" | grep -q 'changelog_sections=Added,Fixed'; then
  ok "conventional history and changelog sections inferred"
else
  bad "conventional infer: $out"
fi
printf 'feat(core): add parser\n' > "$TMP/good"
printf 'PROJ-1: wrong shape\n' > "$TMP/bad"
if "$PYTHON" "$TOOL" check --root "$a" "$TMP/good" >/dev/null 2>&1; then
  ok "conventional repo accepts its own style"
else
  bad "conventional repo rejected its own style"
fi
if "$PYTHON" "$TOOL" check --root "$a" "$TMP/bad" >/dev/null 2>&1; then
  bad "conventional repo accepted foreign style"
else
  ok "conventional repo rejects foreign style"
fi
"$PYTHON" "$TOOL" install-hook --root "$a" >/dev/null
if [ -x "$a/.git/hooks/commit-msg" ] && ! (cd "$a" && sh .git/hooks/commit-msg "$TMP/bad" >/dev/null 2>&1) && (cd "$a" && sh .git/hooks/commit-msg "$TMP/good" >/dev/null 2>&1); then
  ok "commit-msg hook follows the conventional repo style"
else
  bad "conventional hook behavior wrong"
fi

# Foreign ticket-prefix history keeps its own convention.
b="$TMP/ticket"
make_repo "$b"
for msg in 'PROJ-42: fix retry' 'PROJ-43: add cache' 'PROJ-44: docs update'; do
  git -C "$b" commit --allow-empty -qm "$msg"
done
out=$("$PYTHON" "$TOOL" infer --root "$b" 2>&1)
if printf '%s\n' "$out" | grep -qx 'convention=ticket'; then
  ok "ticket-prefix history inferred"
else
  bad "ticket infer: $out"
fi
printf 'PROJ-99: adjust timeout\n' > "$TMP/tgood"
printf 'feat(core): foreign style\n' > "$TMP/tbad"
if "$PYTHON" "$TOOL" check --root "$b" "$TMP/tgood" >/dev/null 2>&1; then
  ok "ticket repo accepts its own style"
else
  bad "ticket repo rejected its own style"
fi
if "$PYTHON" "$TOOL" check --root "$b" "$TMP/tbad" >/dev/null 2>&1; then
  bad "ticket repo accepted foreign style"
else
  ok "ticket repo rejects foreign style"
fi
"$PYTHON" "$TOOL" install-hook --root "$b" >/dev/null
if [ -x "$b/.git/hooks/commit-msg" ] && (cd "$b" && sh .git/hooks/commit-msg "$TMP/tgood" >/dev/null 2>&1) && ! (cd "$b" && sh .git/hooks/commit-msg "$TMP/tbad" >/dev/null 2>&1); then
  ok "foreign-style fixture keeps its own hook convention"
else
  bad "foreign-style hook behavior wrong"
fi

# Mixed history gets no gate and no hook.
c="$TMP/mixed"
make_repo "$c"
git -C "$c" commit --allow-empty -qm 'feat: one'
git -C "$c" commit --allow-empty -qm 'PROJ-1: two'
git -C "$c" commit --allow-empty -qm 'plain change'
out=$("$PYTHON" "$TOOL" infer --root "$c" 2>&1)
if printf '%s\n' "$out" | grep -qx 'convention=none'; then
  ok "mixed history reports no dominant convention"
else
  bad "mixed infer: $out"
fi
if "$PYTHON" "$TOOL" check --root "$c" "$TMP/good" >/dev/null 2>&1; then
  ok "mixed repo does not gate any message"
else
  bad "mixed repo gated a message"
fi
out=$("$PYTHON" "$TOOL" install-hook --root "$c" 2>&1)
if [ ! -e "$c/.git/hooks/commit-msg" ] && printf '%s\n' "$out" | grep -q 'not installed'; then
  ok "mixed repo gets no commit-msg hook"
else
  bad "mixed repo installed a hook: $out"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
