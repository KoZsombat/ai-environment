#!/bin/sh
# Smoke-test install.sh in a throwaway HOME.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

HOME="$TMP" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" "$TMP/skills" >/dev/null
[ -f "$TMP/skills/split-build/SKILL.md" ]
[ -f "$TMP/skills/_attribution/NOTICE.md" ]
[ -f "$TMP/.omp/profiles/auto.yml" ]
[ -f "$TMP/.omp/agent/hooks/pre/guard.js" ]
[ -f "$TMP/.omp/guard/policy.js" ]
[ -f "$TMP/.claude/agent/hooks/pre/guard.js" ]
[ -f "$TMP/.claude/guard/policy.js" ]
[ -x "$TMP/.local/bin/omp-auto" ]
[ -f "$TMP/.local/bin/omp-auto.cmd" ]

HOME="$TMP/nomp" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" "$TMP/nomp/skills" --no-omp >/dev/null
[ -f "$TMP/nomp/skills/split-build/SKILL.md" ]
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
[ ! -e "$TMP/.omp/agent/hooks/pre/guard.js" ]
[ ! -e "$TMP/.omp/guard/policy.js" ]
[ ! -e "$TMP/.claude/agent/hooks/pre/guard.js" ]
[ ! -e "$TMP/.claude/guard/policy.js" ]
[ ! -e "$TMP/.local/bin/omp-auto" ]
[ ! -e "$TMP/skills/split-build" ]

echo "install-test: ok"
