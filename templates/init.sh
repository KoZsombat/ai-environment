#!/bin/sh
# Instantiate templates/starter into an empty directory.
# usage: sh templates/init.sh <target-dir> [project-name]
#
# Refuses a non-empty target, copies the vendored starter, substitutes the
# project name, and stops. The caller makes the first commit and runs the gate.

set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
STARTER="$HERE/starter"

TARGET=${1:-}
NAME=${2:-}

if [ -z "$TARGET" ]; then
  echo "usage: sh templates/init.sh <target-dir> [project-name]" >&2
  exit 64
fi
if [ ! -d "$STARTER" ]; then
  echo "missing starter: $STARTER" >&2
  exit 1
fi

if [ -d "$TARGET" ]; then
  found=$(find "$TARGET" -mindepth 1 -maxdepth 1 ! -name .git | head -n 1)
  if [ -n "$found" ]; then
    echo "refused: $TARGET is not empty (found $(basename "$found")); pick an empty directory" >&2
    exit 73
  fi
fi

[ -n "$NAME" ] || NAME=$(basename "$TARGET")
mkdir -p "$TARGET"
cp -R "$STARTER/." "$TARGET/"

escaped=$(printf '%s' "$NAME" | sed 's/[\\&|]/\\&/g')
for f in AGENTS.md README.md scripts/manual-steps.sh; do
  [ -f "$TARGET/$f" ] || continue
  sed "s/__PROJECT__/$escaped/g" "$TARGET/$f" > "$TARGET/$f.name.tmp"
  mv "$TARGET/$f.name.tmp" "$TARGET/$f"
done

chmod +x "$TARGET/verify.sh" "$TARGET"/scripts/*.sh "$TARGET"/tests/*.sh

echo "created $TARGET from templates/starter as '$NAME'"
echo "next:"
echo "  git -C $TARGET init"
echo "  git -C $TARGET add -A && git -C $TARGET commit -m 'chore: bootstrap $NAME'"
echo "  sh $TARGET/verify.sh"
echo "  read $TARGET/scripts/manual-steps.sh: the user runs it, the agent never does"
