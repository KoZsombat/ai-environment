#!/bin/sh
# Install the skill set into a runtime's skills directory.
#
# usage: sh install.sh <skills-dir> [--force] [--rules <file>] [--no-omp] [--no-claude]
#        sh install.sh --no-skills [--force] [--no-omp] [--no-claude]
#        sh install.sh --uninstall <skills-dir> [--rules <file>] [--no-omp] [--no-claude]
#        sh install.sh --list
#
# --list prints the number of skills and their names, then every hook the kit
# registers. Copies skills/<name>/ folders and, on request, rules/global.md to the file you
# name. Also copies NOTICE.md and licenses/ into <skills-dir>/_attribution/.
# By default it also installs the omp extras: profiles into $OMP_HOME/profiles,
# the guard and policy into $OMP_HOME/agent, and the launchers into $OMP_BIN;
# and the Claude Code guard and policy into $CLAUDE_HOME, printing the settings
# snippet instead of editing settings. --no-omp and --no-claude skip either.
# --no-skills skips the skills, attribution and rules and installs only the
# extras, with no <skills-dir> needed.
# Defaults: OMP_HOME=$HOME/.omp, OMP_BIN=$HOME/.local/bin, CLAUDE_HOME=$HOME/.claude.
# No symlinks, runtime settings, git config or network.

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SKILLS="$ROOT/skills"
RULES_SRC="$ROOT/rules/global.md"
NOTICE_SRC="$ROOT/NOTICE.md"
LICENSES_SRC="$ROOT/licenses"
OMP_SRC="$ROOT/extras/omp"
GUARD_SRC="$ROOT/extras/guard"
CLAUDE_SRC="$ROOT/extras/claude-code"

SKILLS_INSTALL=1
CLAUDE=1
CLAUDE_HOME=${CLAUDE_HOME:-}
if [ -z "$CLAUDE_HOME" ] && [ -n "${HOME:-}" ]; then CLAUDE_HOME="$HOME/.claude"; fi

OMP=1
OMP_HOME=${OMP_HOME:-}
OMP_BIN=${OMP_BIN:-}
if [ -z "$OMP_HOME" ] && [ -n "${HOME:-}" ]; then OMP_HOME="$HOME/.omp"; fi
if [ -z "$OMP_BIN" ] && [ -n "${HOME:-}" ]; then OMP_BIN="$HOME/.local/bin"; fi

usage() {
  echo "usage: sh install.sh <skills-dir> [--force] [--rules <file>] [--no-omp] [--no-claude]"
  echo "       sh install.sh --no-skills [--force] [--no-omp] [--no-claude]"
  echo "       sh install.sh --uninstall <skills-dir> [--rules <file>] [--no-omp] [--no-claude]"
  echo "       sh install.sh --list   (skill count, names and registered hooks)"
}

names() {
  for d in "$SKILLS"/*/; do
    [ -f "$d/SKILL.md" ] && basename "$d"
  done
}

list_all() {
  count=0
  for d in "$SKILLS"/*/; do
    [ -f "$d/SKILL.md" ] && count=$((count + 1))
  done
  echo "skills $count"
  for name in $(names); do
    echo "  $name"
  done
  echo "hooks 3"
  echo "  omp          PreToolUse  \$OMP_HOME/agent/hooks/pre/guard.js"
  echo "  claude-code  PreToolUse  \$CLAUDE_HOME/agent/hooks/pre/guard.js"
  echo "  git          pre-commit  hooks/pre-commit (copy to .git/hooks by hand)"
}

attribution() {
  dest="$TARGET/_attribution"
  rm -rf "$dest" || exit 1
  mkdir -p "$dest/licenses" || exit 1
  cp "$NOTICE_SRC" "$dest/NOTICE.md" || exit 1
  cp "$LICENSES_SRC"/*.txt "$dest/licenses/" || exit 1
}

put() {
  src=$1
  dest=$2
  if [ -e "$dest" ]; then
    if cmp -s "$src" "$dest"; then return 0; fi
    if [ "$FORCE" -eq 0 ]; then
      echo "exists    $dest (--force to overwrite)"
      skipped=$((skipped + 1))
      return 0
    fi
  fi
  mkdir -p "$(dirname "$dest")" || exit 1
  cp "$src" "$dest" || exit 1
  echo "installed $dest"
  installed=$((installed + 1))
}

remove_if_same() {
  src=$1
  dest=$2
  [ -f "$dest" ] || return 0
  if cmp -s "$src" "$dest"; then
    rm -f "$dest" && echo "removed   $dest"
  else
    echo "kept      $dest (edited since install)"
  fi
}

# Remove the directories install created once they are empty. Stop at HOME so
# uninstall never deletes the user's home or a directory outside it.
prune_empty() {
  d=$1
  stop=${HOME:-}
  case "$stop" in
    "") stop=$(dirname "$d") ;;
    *)
      case "$d/" in
        "$stop"/*) ;;
        *) stop=$(dirname "$d") ;;
      esac ;;
  esac
  while [ "$d" != "$stop" ] && [ "$d" != "/" ] && [ "$d" != "." ]; do
    rmdir "$d" 2>/dev/null || return 0
    d=$(dirname "$d")
  done
}

install_omp() {
  [ "$OMP" -eq 1 ] || return 0
  mkdir -p "$OMP_HOME/profiles" "$OMP_HOME/agent/hooks/pre" "$OMP_HOME/guard" "$OMP_BIN" || exit 1
  for src in "$OMP_SRC"/profiles/*.yml; do
    [ -f "$src" ] || continue
    put "$src" "$OMP_HOME/profiles/$(basename "$src")"
  done
  put "$OMP_SRC/hooks/pre/guard.js" "$OMP_HOME/agent/hooks/pre/guard.js"
  put "$GUARD_SRC/policy.js" "$OMP_HOME/guard/policy.js"
  for name in omp-normal omp-normal.cmd omp-auto omp-auto.cmd; do
    src="$OMP_SRC/bin/$name"
    [ -f "$src" ] || continue
    put "$src" "$OMP_BIN/$name"
    case "$name" in *.cmd) ;; *) chmod +x "$OMP_BIN/$name" ;; esac
  done
}

uninstall_omp() {
  [ "$OMP" -eq 1 ] || return 0
  for src in "$OMP_SRC"/profiles/*.yml; do
    [ -f "$src" ] || continue
    remove_if_same "$src" "$OMP_HOME/profiles/$(basename "$src")"
  done
  remove_if_same "$OMP_SRC/hooks/pre/guard.js" "$OMP_HOME/agent/hooks/pre/guard.js"
  remove_if_same "$GUARD_SRC/policy.js" "$OMP_HOME/guard/policy.js"
  for name in omp-normal omp-normal.cmd omp-auto omp-auto.cmd; do
    remove_if_same "$OMP_SRC/bin/$name" "$OMP_BIN/$name"
  done
  prune_empty "$OMP_HOME/agent/hooks/pre"
  prune_empty "$OMP_HOME/profiles"
  prune_empty "$OMP_HOME/guard"
  prune_empty "$OMP_BIN"
}

install_claude() {
  [ "$CLAUDE" -eq 1 ] || return 0
  mkdir -p "$CLAUDE_HOME/agent/hooks/pre" "$CLAUDE_HOME/guard" || exit 1
  put "$CLAUDE_SRC/hooks/pre/guard.js" "$CLAUDE_HOME/agent/hooks/pre/guard.js"
  put "$GUARD_SRC/policy.js" "$CLAUDE_HOME/guard/policy.js"
  cat <<EOF
Claude Code guard installed. Add this to $CLAUDE_HOME/settings.json:
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash|Read|Write|Edit|Glob|Grep",
        "hooks": [
          { "type": "command", "command": "node $CLAUDE_HOME/agent/hooks/pre/guard.js" }
        ]
      }
    ]
  }
}
EOF
}

uninstall_claude() {
  [ "$CLAUDE" -eq 1 ] || return 0
  remove_if_same "$CLAUDE_SRC/hooks/pre/guard.js" "$CLAUDE_HOME/agent/hooks/pre/guard.js"
  remove_if_same "$GUARD_SRC/policy.js" "$CLAUDE_HOME/guard/policy.js"
  prune_empty "$CLAUDE_HOME/agent/hooks/pre"
  prune_empty "$CLAUDE_HOME/guard"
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
    --omp) OMP=1; shift ;;
    --no-omp) OMP=0; shift ;;
    --claude) CLAUDE=1; shift ;;
    --no-claude) CLAUDE=0; shift ;;
    --no-skills) SKILLS_INSTALL=0; shift ;;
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
  list) list_all; exit 0 ;;
esac

if [ "$SKILLS_INSTALL" -eq 1 ] && [ -z "$TARGET" ]; then usage >&2; exit 64; fi
if [ "$SKILLS_INSTALL" -eq 1 ] && [ ! -d "$SKILLS" ]; then
  echo "no skills directory at $SKILLS" >&2
  exit 1
fi
if [ "$SKILLS_INSTALL" -eq 1 ] && { [ ! -f "$NOTICE_SRC" ] || [ ! -d "$LICENSES_SRC" ]; }; then
  echo "missing attribution files: NOTICE.md or licenses/" >&2
  exit 1
fi
if [ "$OMP" -eq 1 ] && { [ -z "$OMP_HOME" ] || [ -z "$OMP_BIN" ]; }; then
  echo "set HOME, or OMP_HOME and OMP_BIN, to install the omp extras" >&2
  exit 64
fi
if [ "$CLAUDE" -eq 1 ] && [ -z "$CLAUDE_HOME" ]; then
  echo "set HOME, or CLAUDE_HOME, to install the Claude Code extras" >&2
  exit 64
fi

if [ "$ACTION" = uninstall ]; then
  if [ "$SKILLS_INSTALL" -eq 1 ]; then
    for name in $(names); do
      if [ -d "$TARGET/$name" ]; then
        rm -rf "$TARGET/$name" && echo "removed   $name"
      fi
    done
    if [ -d "$TARGET/_attribution" ]; then
      rm -rf "$TARGET/_attribution" && echo "removed   _attribution"
    fi
    prune_empty "$TARGET"
  fi
  uninstall_omp
  uninstall_claude
  if [ -n "$RULES" ] && [ -f "$RULES" ]; then
    if cmp -s "$RULES" "$RULES_SRC"; then
      rm -f "$RULES" && echo "removed   $RULES"
      prune_empty "$(dirname "$RULES")"
    else
      echo "kept      $RULES (edited since install)"
    fi
  fi
  echo "done. ${TARGET:-extras only}"
  exit 0
fi

installed=0
skipped=0

if [ "$SKILLS_INSTALL" -eq 1 ]; then
  mkdir -p "$TARGET" || exit 1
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

  put "$ROOT/models.md" "$TARGET/loop/models.md"
  put "$ROOT/docs/dispatch.md" "$TARGET/loop/references/dispatch.md"
  attribution
  echo "installed _attribution/NOTICE.md and licenses"
else
  echo "skipped skills and attribution (--no-skills)"
fi

if [ -n "$RULES" ]; then
  mkdir -p "$(dirname "$RULES")" || exit 1
  cp "$RULES_SRC" "$RULES" || exit 1
  echo "installed rules -> $RULES"
fi

install_omp
install_claude

if [ -n "$TARGET" ]; then
  echo "done. $installed installed, $skipped skipped, target $TARGET"
else
  echo "done. $installed installed, $skipped skipped, extras only"
fi
