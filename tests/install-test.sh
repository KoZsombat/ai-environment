#!/bin/sh
# Smoke-test install.sh in a throwaway HOME.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

SRC_COUNT=$(find "$ROOT/skills" -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')
START=$(date +%s)

HOME="$TMP" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" "$TMP/skills" >/dev/null
[ -f "$TMP/skills/split-build/SKILL.md" ]
[ -f "$TMP/skills/brag/SKILL.md" ]
[ -f "$TMP/skills/brag/slim.md" ]
[ -f "$TMP/skills/brag/assets/MANIFEST.md" ]
[ -f "$TMP/skills/brag/assets/music/README.md" ]
[ -s "$TMP/skills/brag/assets/music/happy-beats-business-moves-vol-1-by-ende-dot-app.mp3" ]
[ -f "$TMP/skills/brag/assets/sfx/sfx-analysis.md" ]
[ -x "$TMP/skills/brag/scripts/check-tools.sh" ]
[ -f "$TMP/skills/_attribution/licenses/latent-spaces-brag.txt" ]
[ -f "$TMP/skills/loop/models.md" ]
[ -f "$TMP/skills/loop/references/dispatch.md" ]
[ -f "$TMP/skills/_attribution/NOTICE.md" ]
[ -f "$TMP/skills/_attribution/licenses/blader-humanizer.txt" ]
grep -q 'blader/humanizer' "$TMP/skills/_attribution/NOTICE.md"
[ -f "$TMP/.omp/profiles/auto.yml" ]
[ -f "$TMP/.omp/profiles/context.yml" ]
[ -f "$TMP/.omp/agent/hooks/pre/guard.js" ]
[ -f "$TMP/.omp/guard/policy.js" ]
[ -f "$TMP/.claude/agent/hooks/pre/guard.js" ]
[ -f "$TMP/.claude/guard/policy.js" ]
[ -x "$TMP/.local/bin/omp-auto" ]
[ -f "$TMP/.local/bin/omp-auto.cmd" ]

# Every source skill lands, and --list reports the same count it installs.
INSTALLED_COUNT=$(find "$TMP/skills" -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l | tr -d ' ')
[ "$INSTALLED_COUNT" -eq "$SRC_COUNT" ]
for d in "$ROOT"/skills/*/; do
  [ -f "$d/SKILL.md" ] || continue
  name=$(basename "$d")
  [ -f "$TMP/skills/$name/SKILL.md" ]
done

LIST=$(sh "$ROOT/install.sh" --list)
[ "$(printf '%s\n' "$LIST" | head -1)" = "skills $SRC_COUNT" ]
for d in "$ROOT"/skills/*/; do
  [ -f "$d/SKILL.md" ] || continue
  printf '%s\n' "$LIST" | grep -qx "  $(basename "$d")"
done
printf '%s\n' "$LIST" | grep -q '^hooks 3$'
printf '%s\n' "$LIST" | grep -q 'omp .*guard\.js'
printf '%s\n' "$LIST" | grep -q 'claude-code .*guard\.js'
printf '%s\n' "$LIST" | grep -q 'pre-commit'
echo "install-test: $INSTALLED_COUNT skills in $(( $(date +%s) - START ))s"

HOME="$TMP/nomp" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" "$TMP/nomp/skills" --no-omp >/dev/null
[ -f "$TMP/nomp/skills/split-build/SKILL.md" ]
[ -f "$TMP/nomp/skills/brag/SKILL.md" ]
[ ! -e "$TMP/nomp/.omp/profiles" ]
[ ! -e "$TMP/nomp/.local/bin/omp-auto" ]

# --no-skills needs no target and installs only the extras.
HOME="$TMP/noskills" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" --no-skills >"$TMP/noskills.out"
[ ! -e "$TMP/noskills/skills" ]
[ ! -e "$TMP/noskills/.omp/agent/skills" ]
[ ! -e "$TMP/noskills/skills/_attribution" ]
[ -f "$TMP/noskills/.omp/agent/hooks/pre/guard.js" ]
[ -f "$TMP/noskills/.omp/guard/policy.js" ]
[ -f "$TMP/noskills/.claude/agent/hooks/pre/guard.js" ]
[ -f "$TMP/noskills/.claude/guard/policy.js" ]
[ -x "$TMP/noskills/.local/bin/omp-auto" ]
grep -q 'PreToolUse' "$TMP/noskills.out"
grep -q "$TMP/noskills/.claude/agent/hooks/pre/guard.js" "$TMP/noskills.out"

HOME="$TMP" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" --uninstall "$TMP/skills" >/dev/null
[ ! -e "$TMP/.omp/profiles/auto.yml" ]
[ ! -e "$TMP/.omp/profiles/context.yml" ]
[ ! -e "$TMP/.omp/agent/hooks/pre/guard.js" ]
[ ! -e "$TMP/.omp/guard/policy.js" ]
[ ! -e "$TMP/.claude/agent/hooks/pre/guard.js" ]
[ ! -e "$TMP/.claude/guard/policy.js" ]
[ ! -e "$TMP/.local/bin/omp-auto" ]
[ ! -e "$TMP/skills/split-build" ]
[ ! -e "$TMP/skills/loop/models.md" ]
[ ! -e "$TMP/skills/loop/references/dispatch.md" ]

# A fresh HOME ends empty after install --uninstall: nothing left behind.
CLEAN="$TMP/clean"
HOME="$CLEAN" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" "$CLEAN/.omp/agent/skills" --rules "$CLEAN/.omp/agent/RULES.md" >/dev/null
[ -f "$CLEAN/.omp/agent/skills/tdd/SKILL.md" ]
[ -f "$CLEAN/.omp/agent/skills/loop/models.md" ]
[ -f "$CLEAN/.omp/agent/skills/loop/references/dispatch.md" ]
[ -f "$CLEAN/.omp/agent/hooks/pre/guard.js" ]
[ -f "$CLEAN/.omp/agent/RULES.md" ]
HOME="$CLEAN" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" --uninstall "$CLEAN/.omp/agent/skills" --rules "$CLEAN/.omp/agent/RULES.md" >/dev/null
[ -z "$(find "$CLEAN" -mindepth 1 -print -quit)" ]

echo "install-test: ok"
