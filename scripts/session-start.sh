#!/bin/sh
# Session-start helper: print the project context note and skill count.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
count=0
for d in "$ROOT"/skills/*/; do
  [ -f "$d/SKILL.md" ] && count=$((count + 1))
done
printf 'context: %s/skills\n' "$count"
if [ -f "$ROOT/docs/CONTEXT.md" ]; then
  sed -n '1,12p' "$ROOT/docs/CONTEXT.md"
else
  printf 'rules: %s/rules/global.md\n' "$ROOT"
fi
