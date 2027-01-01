#!/bin/sh
# Always-loaded context budget: AGENTS.md, rules/global.md and skill descriptions.
# Ratchet: total words must stay at or below CAP, and no 7+-word line duplicates
# across those sources. Change CAP only with the user's approval.
# usage: sh dev/tests/context-budget-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
CAP=1700
AGENTS="$ROOT/AGENTS.md"
RULES="$ROOT/rules/global.md"
SKILLS="$ROOT/skills"

pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM

if [ ! -f "$AGENTS" ]; then
  bad "missing AGENTS.md"
fi
if [ ! -f "$RULES" ]; then
  bad "missing rules/global.md"
fi

# Collect every skill description line, one per skill.
: > "$tmp/descriptions.txt"
for dir in "$SKILLS"/*/; do
  [ -f "$dir/SKILL.md" ] || continue
  desc=$(sed -n 's/^description: *//p' "$dir/SKILL.md" | head -n 1)
  if [ -z "$desc" ]; then
    bad "$(basename "$dir"): missing description"
  else
    printf '%s\n' "$desc" >> "$tmp/descriptions.txt"
  fi
done

agents_words=$(wc -w < "$AGENTS" 2>/dev/null | tr -d ' ')
rules_words=$(wc -w < "$RULES" 2>/dev/null | tr -d ' ')
skills_words=$(wc -w < "$tmp/descriptions.txt" 2>/dev/null | tr -d ' ')
agents_words=${agents_words:-0}
rules_words=${rules_words:-0}
skills_words=${skills_words:-0}
total=$((agents_words + rules_words + skills_words))

printf 'context words: AGENTS.md=%s rules/global.md=%s skill descriptions=%s total=%s cap=%s\n' \
  "$agents_words" "$rules_words" "$skills_words" "$total" "$CAP"

if [ "$total" -le "$CAP" ]; then
  ok "always-loaded context is $total words (cap $CAP)"
else
  bad "always-loaded context is $total words, over the $CAP cap by $((total - CAP)); trim duplication or filler (CAP changes need user approval)"
fi

# Normalize lines and collect only lines with at least 7 words.
# A line duplicated across always-loaded sources is repeated context; fail.
for src in "$AGENTS" "$RULES" "$tmp/descriptions.txt"; do
  [ -f "$src" ] || continue
  awk -v src="$src" '
    {
      line = $0
      sub(/\r$/, "", line)
      sub(/^[ \t]+/, "", line)
      sub(/[ \t]+$/, "", line)
      sub(/^-[ \t]+/, "", line)
      n = split(line, w, /[ \t]+/)
      if (n >= 7 && line != "") print line "\t" src
    }
  ' "$src" >> "$tmp/lines.tsv"
done

dups=$(awk -F'\t' '
  { count[$1]++; srcs[$1] = srcs[$1] " " $2 }
  END {
    for (line in count) if (count[line] > 1) print count[line] "x " line
  }
' "$tmp/lines.tsv" | sort)
if [ -z "$dups" ]; then
  ok "no 7+-word line is duplicated across always-loaded sources"
else
  bad "duplicated 7+-word line across always-loaded sources: $(printf '%s' "$dups" | head -n 1)"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
