#!/bin/sh
# Context-notes contract: omp notes-backed overlay, launchers, rule, install.
# usage: sh tests/context-notes-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
PROFILE="$ROOT/extras/omp/profiles/context.yml"
RULES="$ROOT/rules/global.md"
EXTRAS_README="$ROOT/extras/README.md"
LAUNCHERS="$ROOT/extras/omp/bin"

pass=0
fail=0

ok()   { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }
falsy() { label=$1; shift; if "$@" >/dev/null 2>&1; then bad "$label"; else ok "$label"; fi; }

check_profile() {
  f=$1
  [ -f "$f" ] || return 1
  grep -Eq '^compaction:' "$f" || return 1
  grep -Eq '^[[:space:]]+experimentalContextManagement:[[:space:]]*true[[:space:]]*$' "$f" || return 1
  if grep -Eq 'thresholdPercent|thresholdTokens' "$f"; then return 1; fi
  return 0
}

launcher_context() {
  awk '
    /^[[:space:]]*(#|rem([[:space:]]|$))/ { next }
    /^exec omp / || /^omp / {
      if ($0 ~ /--config "[^"]*profiles\/context\.yml"/ || $0 ~ /--config "[^"]*profiles\\context\.yml"/) found = 1
    }
    END { exit !found }
  ' "$1"
}

launcher_auto() {
  awk '
    /^[[:space:]]*(#|rem([[:space:]]|$))/ { next }
    /^exec omp / || /^omp / {
      if ($0 ~ /--config "[^"]*profiles\/auto\.yml"/ || $0 ~ /--config "[^"]*profiles\\auto\.yml"/) found = 1
    }
    END { exit !found }
  ' "$1"
}

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM

truth "context profile enables notes-backed mode without a cap" check_profile "$PROFILE"

# The check itself must catch a cap and a disabled mode.
printf 'compaction:\n  experimentalContextManagement: true\n  thresholdPercent: 20\n' > "$tmp/capped.yml"
falsy "the profile check rejects a threshold cap" check_profile "$tmp/capped.yml"
printf 'compaction:\n  experimentalContextManagement: false\n' > "$tmp/off.yml"
falsy "the profile check rejects disabled notes mode" check_profile "$tmp/off.yml"

for launcher in omp-normal omp-auto omp-normal.cmd omp-auto.cmd; do
  truth "$launcher command line loads context.yml via --config" launcher_context "$LAUNCHERS/$launcher"
done
falsy "omp-normal does not load the auto overlay" launcher_auto "$LAUNCHERS/omp-normal"
falsy "omp-normal.cmd does not load the auto overlay" launcher_auto "$LAUNCHERS/omp-normal.cmd"
truth "omp-auto command line loads its approval overlay" launcher_auto "$LAUNCHERS/omp-auto"
truth "omp-auto.cmd command line loads its approval overlay" launcher_auto "$LAUNCHERS/omp-auto.cmd"
truth "omp-auto exports OMP_GUARD_PROFILE=auto" grep -qx 'export OMP_GUARD_PROFILE=auto' "$LAUNCHERS/omp-auto"
truth "omp-auto.cmd sets OMP_GUARD_PROFILE=auto" grep -qx 'set OMP_GUARD_PROFILE=auto' "$LAUNCHERS/omp-auto.cmd"
printf '# omp --config "$HOME/.omp/profiles/context.yml"\nexec omp "$@"\n' > "$tmp/commented-launcher"
falsy "launcher check rejects a comment-only context overlay" launcher_context "$tmp/commented-launcher"

if [ -f "$RULES" ]; then
  rule_lines=$(wc -l < "$RULES" | tr -d ' ')
  if [ "$rule_lines" -le 20 ]; then
    ok "rules/global.md is $rule_lines lines (<=20)"
  else
    bad "rules/global.md is $rule_lines lines (>20)"
  fi
  truth "rules/global.md refreshes the context note" grep -qi 'context note' "$RULES"
  truth "rules/global.md refreshes after each result" grep -qi 'after each' "$RULES"
  truth "rules/global.md rejects the whole transcript" grep -qi 'transcript' "$RULES"
else
  bad "missing $RULES"
fi

truth "extras README documents context.yml" grep -qF 'context.yml' "$EXTRAS_README"
truth "extras README describes notes-backed context" grep -Eqi 'notes-backed|experimentalContextManagement' "$EXTRAS_README"

# A real install copies context.yml and uninstall removes it.
HOME="$tmp/home" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" "$tmp/skills" --no-claude >/dev/null 2>&1
truth "install copies context.yml" test -f "$tmp/home/.omp/profiles/context.yml"
HOME="$tmp/home" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" --uninstall "$tmp/skills" --no-claude >/dev/null 2>&1
falsy "uninstall removes context.yml" test -e "$tmp/home/.omp/profiles/context.yml"

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
