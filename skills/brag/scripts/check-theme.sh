#!/bin/sh
# Check a /brag output's visual-world contract in brag-plan.md and composition-brief.md.
# usage: sh scripts/check-theme.sh <output-dir>
# Exits 0 only when both files carry a complete, grounded Visual world section.

set -u

dir=${1:-}
if [ -z "$dir" ]; then
  printf 'usage: sh scripts/check-theme.sh <output-dir>\n' >&2
  exit 2
fi

fail=0
check_file() {
  file=$1
  label=$2

  if [ ! -f "$file" ]; then
    printf 'theme check: missing %s\n' "$label" >&2
    fail=1
    return
  fi

  section=$(awk '
    /^## Visual world[[:space:]]*$/ { on = 1; next }
    /^## / { on = 0 }
    on { print }
  ' "$file")

  if [ -z "$section" ]; then
    printf 'theme check: %s has no ## Visual world section\n' "$label" >&2
    fail=1
  fi

  for key in 'World' 'Theme sources' 'Palette' 'Type' 'Texture/motion' 'Continuity' 'New assets' 'Pre-build confirmation' 'Assumptions'; do
    if ! printf '%s\n' "$section" | grep -Eq "^- ${key}:[[:space:]]+[^[:space:]]"; then
      printf 'theme check: %s missing "^- %s: ..."\n' "$label" "$key" >&2
      fail=1
      continue
    fi
    value=$(printf '%s\n' "$section" | sed -n "s|^- ${key}:[[:space:]]*||p" | head -n 1)
    case "$value" in
      \[*) printf 'theme check: %s has an unfilled placeholder for %s\n' "$label" "$key" >&2; fail=1 ;;
    esac
  done

  if ! printf '%s\n' "$section" | grep -Eq '^- Pre-build confirmation:[[:space:]]+(confirmed|assumptions recorded|skipped per invocation)[[:space:]]*$'; then
    printf 'theme check: %s needs Pre-build confirmation: confirmed | assumptions recorded | skipped per invocation\n' "$label" >&2
    fail=1
  fi

  confirmation=$(printf '%s\n' "$section" | sed -n 's/^- Pre-build confirmation:[[:space:]]*//p' | head -n 1)
  assumptions=$(printf '%s\n' "$section" | sed -n 's/^- Assumptions:[[:space:]]*//p' | head -n 1)
  if [ "$confirmation" = "assumptions recorded" ] && printf '%s\n' "$assumptions" | grep -Eiq '^none([[:space:].—-]|$)'; then
    printf 'theme check: %s says assumptions recorded but Assumptions is none\n' "$label" >&2
    fail=1
  fi

  new_assets=$(printf '%s\n' "$section" | sed -n 's/^- New assets:[[:space:]]*//p' | head -n 1)
  case "$new_assets" in
    none|none[[:space:]]*) ;;
    *from*|*cue*|*'->'*) ;;
    *) printf 'theme check: %s New assets needs a theme cue (for example "from README.md")\n' "$label" >&2; fail=1 ;;
  esac
}

check_file "$dir/brag-plan.md" brag-plan.md
check_file "$dir/composition-brief.md" composition-brief.md

if [ "$fail" -eq 0 ]; then
  printf 'theme check: ok (plan, composition-brief)\n'
  exit 0
fi

printf 'theme check: fix the visual-world contract above before building. Nothing was rendered.\n' >&2
exit 1
