#!/bin/sh
# Auto-route skill contract: installed catalog selection, minimal loading, index.
# usage: sh dev/tests/auto-route-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SKILL="$ROOT/skills/auto-route/SKILL.md"
RULES="$ROOT/rules/global.md"
ROUTER="$ROOT/skills/router/SKILL.md"
README="$ROOT/README.md"
NOTICE="$ROOT/NOTICE.md"
AGENTS="$ROOT/AGENTS.md"
FUTURE="$ROOT/TODO.md"

pass=0
fail=0

ok()   { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }
falsy() { label=$1; shift; if "$@" >/dev/null 2>&1; then bad "$label"; else ok "$label"; fi; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM

truth "auto-route skill exists" test -f "$SKILL"

if [ -f "$SKILL" ]; then
  truth "the skill name matches its directory" grep -q '^name: auto-route$' "$SKILL"
  truth "the skill is original" grep -q '^> Original to this repo' "$SKILL"

  desc=$(awk '/^description:/ { sub(/^description:[ \t]*/, ""); print; exit }' "$SKILL")
  words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
  if [ "$words" -le 35 ]; then
    ok "description is $words words (<=35)"
  else
    bad "description is $words words (>35)"
  fi
  falsy "description does not trigger on every request" sh -c 'printf "%s" "$1" | grep -qi "every request"' -- "$desc"
  truth "description matches installed skill descriptions" sh -c 'printf "%s" "$1" | grep -qi "installed skill descriptions"' -- "$desc"
  truth "description loads only needed skill bodies" sh -c 'printf "%s" "$1" | grep -qi "only needed skill bodies"' -- "$desc"
  truth "description asks only when ambiguous" sh -c 'printf "%s" "$1" | grep -qi "ambiguous"' -- "$desc"

  body_lines=$(awk '/^---$/ { n++; next } n >= 2 { count++ } END { print count + 0 }' "$SKILL")
  if [ "$body_lines" -le 150 ]; then
    ok "body is $body_lines lines (<=150)"
  else
    bad "body is $body_lines lines (>150)"
  fi

  truth "uses the installed skill catalog" grep -qi 'installed' "$SKILL"
  truth "names the skill catalog as the source" grep -qi 'catalog' "$SKILL"
  truth "loads only selected skill bodies" grep -q 'Load only the `SKILL.md` bodies' "$SKILL"
  truth "keeps unmatched bodies unread" grep -q 'do not read unmatched skills' "$SKILL"
  truth "asks only for ambiguous matches" grep -q 'two or more plausible matches' "$SKILL"
  truth "continues without a skill when none match" grep -q 'no skill fits' "$SKILL"
  truth "reports a missing catalog" grep -q 'no skill catalog' "$SKILL"
  truth "loads each selected SKILL.md" grep -q 'SKILL\.md' "$SKILL"
  truth "surfaces conflicts before acting" grep -qi 'conflict' "$SKILL"
  truth "never preloads every matching skill" grep -q 'never preload every matching skill' "$SKILL"
  truth "has a Rules section" grep -q '^## Rules$' "$SKILL"
  truth "places Related before the numbered steps" awk '/^Related:/ { r = NR } /^## 1\./ { s = NR } END { exit !(r && s && r < s) }' "$SKILL"
  truth "Related line points to router with a fallback" grep -q '^Related: `router` (fallback: ' "$SKILL"

  if sh "$ROOT/dev/tests/skills-test.sh" >"$tmp/skills.out" 2>&1; then
    ok "skills-test passes with auto-route"
  else
    bad "skills-test fails with auto-route: $(tail -n 1 "$tmp/skills.out")"
  fi
fi

truth "README lists auto-route" grep -qF '`auto-route`' "$README"
truth "README intro counts 41 SKILL.md skills" grep -qF '41 plain `SKILL.md` skills' "$README"
truth "README counts 41 skills with 19 original" grep -qF '41 skills: 22 adapted from eight MIT-licensed packs, 19 original' "$README"
truth "NOTICE lists auto-route as original" grep -q '^- `auto-route`' "$NOTICE"
truth "AGENTS layout says 41 skills" grep -q '41 skills' "$AGENTS"
truth "TODO says forty-one skills" grep -qi 'forty-one skills' "$FUTURE"
truth "TODO says nineteen original" grep -qi 'nineteen original' "$FUTURE"

if [ -f "$RULES" ]; then
  rule_lines=$(wc -l < "$RULES" | tr -d ' ')
  if [ "$rule_lines" -le 20 ]; then
    ok "rules/global.md is $rule_lines lines (<=20)"
  else
    bad "rules/global.md is $rule_lines lines (>20)"
  fi
  truth "rules/global.md routes from installed skill descriptions" grep -qi 'route from installed skill descriptions' "$RULES"
  truth "rules/global.md loads only needed skill bodies" grep -qi 'load only the skill bodies' "$RULES"
  truth "rules/global.md asks only when ambiguous" grep -qi 'ambiguous' "$RULES"
else
  bad "missing $RULES"
fi

truth "router still never routes on its own" grep -q 'Never route a turn on your own initiative' "$ROUTER"
truth "router still never invokes the chosen skill" grep -q 'never invoke the chosen skill' "$ROUTER"

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
