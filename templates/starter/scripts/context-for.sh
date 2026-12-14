#!/bin/sh
# Print the context file that governs a path.
# usage: sh scripts/context-for.sh <path>
#
# Rows in docs/CONTEXT-MAP.md are | path | context file | why |. The longest
# matching path wins. Without a map, docs/CONTEXT.md is the context.

set -eu

MAP=${CONTEXT_MAP:-docs/CONTEXT-MAP.md}
FALLBACK=$(dirname "$MAP")/CONTEXT.md
TARGET=${1:-}

if [ -z "$TARGET" ]; then
  echo "usage: sh scripts/context-for.sh <path>" >&2
  exit 64
fi

best=
best_len=0

if [ -f "$MAP" ]; then
  while IFS='|' read -r _ path ctx _; do
    path=$(printf '%s' "$path" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')
    ctx=$(printf '%s' "$ctx" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')
    [ -n "$path" ] || continue
    [ "$path" = path ] && continue
    if printf '%s' "$path" | grep -Eq '^-+$'; then continue; fi
    [ -n "$ctx" ] || continue
    case "$path" in
      .|'*'|/)
        match=1
        len=0
        ;;
      *)
        case "$TARGET" in
          "$path"|"$path"/*)
            match=1
            len=${#path}
            ;;
          *)
            match=0
            len=0
            ;;
        esac
        ;;
    esac
    [ "$match" -eq 1 ] || continue
    if [ "$len" -ge "$best_len" ]; then
      best=$ctx
      best_len=$len
    fi
  done < "$MAP"
fi

if [ -n "$best" ]; then
  printf '%s\n' "$best"
elif [ -f "$FALLBACK" ]; then
  printf '%s\n' "$FALLBACK"
fi

exit 0
