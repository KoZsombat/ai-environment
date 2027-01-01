#!/bin/sh
# Context-notes contract: 50% auto-compactor, omp notes-backed overlay,
# launchers, prompt/result rule and install.
# usage: sh dev/tests/context-notes-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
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
  grep -Eq '^[[:space:]]+thresholdPercent:[[:space:]]*50[[:space:]]*$' "$f" || return 1
  if grep -Eq 'thresholdTokens' "$f"; then return 1; fi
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

truth "context profile enables notes-backed mode with 50% threshold" check_profile "$PROFILE"

# The check itself must catch a disabled mode, a wrong cap and token override.
printf 'compaction:\n  experimentalContextManagement: true\n  thresholdPercent: 20\n' > "$tmp/capped.yml"
falsy "the profile check rejects the old 20% cap" check_profile "$tmp/capped.yml"
printf 'compaction:\n  experimentalContextManagement: true\n  thresholdPercent: 50\n  thresholdTokens: 80000\n' > "$tmp/tokens.yml"
falsy "the profile check rejects a token override" check_profile "$tmp/tokens.yml"
printf 'compaction:\n  experimentalContextManagement: false\n  thresholdPercent: 50\n' > "$tmp/off.yml"
falsy "the profile check rejects disabled notes mode" check_profile "$tmp/off.yml"
printf 'compaction:\n  experimentalContextManagement: true\n' > "$tmp/no-cap.yml"
falsy "the profile check rejects a missing threshold" check_profile "$tmp/no-cap.yml"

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
  truth "rules/global.md refreshes after each prompt" grep -qi 'after each prompt' "$RULES"
  truth "rules/global.md includes the final result" grep -qi 'final result' "$RULES"
  truth "rules/global.md rejects per-tool-result refreshes" grep -qi 'never per tool result' "$RULES"
  truth "rules/global.md rejects the whole transcript" grep -qi 'transcript' "$RULES"
else
  bad "missing $RULES"
fi

truth "extras README documents context.yml" grep -qF 'context.yml' "$EXTRAS_README"
truth "extras README describes notes-backed context" grep -Eqi 'notes-backed|experimentalContextManagement' "$EXTRAS_README"
truth "extras README documents the 50% threshold" grep -qF 'thresholdPercent: 50' "$EXTRAS_README"
truth "extras README documents prompt+result note refresh" grep -Fqi 'prompt+result' "$EXTRAS_README"
truth "extras README keeps the raw transcript searchable" grep -Fqi 'raw transcript stays searchable' "$EXTRAS_README"

# A real install copies context.yml and uninstall removes it.
HOME="$tmp/home" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" "$tmp/skills" >/dev/null 2>&1
truth "install copies context.yml" test -f "$tmp/home/.omp/profiles/context.yml"
truth "installed context profile keeps the 50% threshold" check_profile "$tmp/home/.omp/profiles/context.yml"
HOME="$tmp/home" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" --uninstall "$tmp/skills" >/dev/null 2>&1
falsy "uninstall removes context.yml" test -e "$tmp/home/.omp/profiles/context.yml"

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
