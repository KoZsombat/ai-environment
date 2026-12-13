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
[ -x "$TMP/.local/bin/omp-auto" ]
[ -f "$TMP/.local/bin/omp-auto.cmd" ]

HOME="$TMP/nomp" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" "$TMP/nomp/skills" --no-omp >/dev/null
[ -f "$TMP/nomp/skills/split-build/SKILL.md" ]
[ ! -e "$TMP/nomp/.omp/profiles" ]
[ ! -e "$TMP/nomp/.local/bin/omp-auto" ]

HOME="$TMP" OMP_HOME="" OMP_BIN="" sh "$ROOT/install.sh" --uninstall "$TMP/skills" >/dev/null
[ ! -e "$TMP/.omp/profiles/auto.yml" ]
[ ! -e "$TMP/.omp/agent/hooks/pre/guard.js" ]
[ ! -e "$TMP/.local/bin/omp-auto" ]
[ ! -e "$TMP/skills/split-build" ]

echo "install-test: ok"
