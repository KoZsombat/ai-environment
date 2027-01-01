#!/bin/sh
# Cross-family split-build: roles, families and the one-family fallback.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
MODELS="$ROOT/models.md"
SKILL="$ROOT/skills/split-build/SKILL.md"

model_ok() {
  grep -q '| test-author | `review/haiku` | Anthropic' "$MODELS" &&
    grep -q '| implementer | `code/deepseek` | DeepSeek' "$MODELS"
}

skill_ok() {
  file=$1
  grep -q 'different model families' "$file" &&
    grep -q 'test-author' "$file" &&
    grep -q 'implementer' "$file" &&
    grep -qi 'only one model family' "$file"
}

model_ok || {
  echo "FAIL: models.md has no cross-family build panel"
  exit 1
}
skill_ok "$SKILL" || {
  echo "FAIL: split-build does not require two model families"
  exit 1
}

tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT HUP INT TERM
sed 's/different model families/two agents/' "$SKILL" >"$tmp"
if skill_ok "$tmp" >/dev/null 2>&1; then
  echo "FAIL: the family check passes after the requirement is removed"
  exit 1
fi

echo "split-build-test: ok"
