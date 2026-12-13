#!/bin/sh
# Install the skill set into a runtime's skills directory.
#
# usage: sh install.sh <skills-dir> [--force] [--rules <file>]
#        sh install.sh --uninstall <skills-dir> [--rules <file>]
#        sh install.sh --list
#
# Copies skills/<name>/ folders and, on request, rules/global.md to the file you
# name. Also copies NOTICE.md and licenses/ into <skills-dir>/_attribution/.
# No symlinks, runtime settings, git config or network.

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SKILLS="$ROOT/skills"
RULES_SRC="$ROOT/rules/global.md"
NOTICE_SRC="$ROOT/NOTICE.md"
LICENSES_SRC="$ROOT/licenses"

usage() {
  echo "usage: sh install.sh <skills-dir> [--force] [--rules <file>]"
  echo "       sh install.sh --uninstall <skills-dir> [--rules <file>]"
  echo "       sh install.sh --list"
}

names() {
  for d in "$SKILLS"/*/; do
    [ -f "$d/SKILL.md" ] && basename "$d"
  done
}

attribution() {
  dest="$TARGET/_attribution"
  rm -rf "$dest" || exit 1
  mkdir -p "$dest/licenses" || exit 1
  cp "$NOTICE_SRC" "$dest/NOTICE.md" || exit 1
  cp "$LICENSES_SRC"/*.txt "$dest/licenses/" || exit 1
}

ACTION=install
FORCE=0
RULES=""
TARGET=""

while [ $# -gt 0 ]; do
  case "$1" in
    --list) ACTION=list; shift ;;
    --uninstall) ACTION=uninstall; shift ;;
    --force|-f) FORCE=1; shift ;;
    --rules)
      RULES="${2:-}"
      if [ -z "$RULES" ]; then echo "--rules needs a file path" >&2; exit 64; fi
      shift 2 ;;
    -h|--help) ACTION=help; shift ;;
    -*) echo "unknown option: $1" >&2; usage >&2; exit 64 ;;
    *) TARGET="$1"; shift ;;
  esac
done

case "$ACTION" in
  help) usage; exit 0 ;;
  list) names; exit 0 ;;
esac

if [ -z "$TARGET" ]; then usage >&2; exit 64; fi
if [ ! -d "$SKILLS" ]; then echo "no skills directory at $SKILLS" >&2; exit 1; fi
if [ ! -f "$NOTICE_SRC" ] || [ ! -d "$LICENSES_SRC" ]; then
  echo "missing attribution files: NOTICE.md or licenses/" >&2
  exit 1
fi

if [ "$ACTION" = uninstall ]; then
  for name in $(names); do
    if [ -d "$TARGET/$name" ]; then
      rm -rf "$TARGET/$name" && echo "removed   $name"
    fi
  done
  if [ -d "$TARGET/_attribution" ]; then
    rm -rf "$TARGET/_attribution" && echo "removed   _attribution"
  fi
  if [ -n "$RULES" ] && [ -f "$RULES" ]; then
    if cmp -s "$RULES" "$RULES_SRC"; then
      rm -f "$RULES" && echo "removed   $RULES"
    else
      echo "kept      $RULES (edited since install)"
    fi
  fi
  echo "done. $TARGET"
  exit 0
fi

mkdir -p "$TARGET" || exit 1
installed=0
skipped=0

for name in $(names); do
  src="$SKILLS/$name"
  dest="$TARGET/$name"
  if [ -e "$dest" ] && [ "$FORCE" -eq 0 ]; then
    echo "exists    $name (--force to overwrite)"
    skipped=$((skipped + 1))
    continue
  fi
  rm -rf "$dest" || exit 1
  mkdir -p "$dest" || exit 1
  cp -R "$src/." "$dest/" || exit 1
  echo "installed $name"
  installed=$((installed + 1))
done

attribution
echo "installed _attribution/NOTICE.md and licenses"

if [ -n "$RULES" ]; then
  mkdir -p "$(dirname "$RULES")" || exit 1
  cp "$RULES_SRC" "$RULES" || exit 1
  echo "installed rules -> $RULES"
fi

echo "done. $installed installed, $skipped skipped, target $TARGET"
