#!/bin/sh
# slop-audit skill contract: budget, criteria source, evidence, report fields and wiring.
# usage: sh dev/tests/slop-audit-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SKILL="$ROOT/skills/slop-audit/SKILL.md"
CRITERIA="$ROOT/skills/slop-audit/references/criteria.md"
README="$ROOT/README.md"
ROUTER="$ROOT/skills/router/SKILL.md"
NOTICE="$ROOT/NOTICE.md"
VERIFY="$ROOT/verify.sh"
FORBIDDEN='disable-model-invocation|argument-hint|Claude Code|Codex|~/\.|subagent_type|Skill tool|Task tool|TypeScript|React|Next\.js|Tailwind|shadcn|pstack-models|Vue|Angular|Django|Rails|Laravel|Flask|FastAPI|SwiftUI|Jetpack Compose'
pass=0
fail=0

ok()   { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }
has() { label=$1; file=$2; literal=$3; if grep -qF -- "$literal" "$file"; then ok "$label"; else bad "$label"; fi; }

truth "slop-audit skill exists" test -f "$SKILL"
truth "slop-audit criteria reference exists" test -f "$CRITERIA"
truth "slop-audit name matches its directory" grep -qx 'name: slop-audit' "$SKILL"
truth "slop-audit is marked original with a source line" grep -q '^> Original to this repo' "$SKILL"
truth "slop-audit links its criteria reference" grep -qF 'references/criteria.md' "$SKILL"

desc=$(sed -n 's/^description: *//p' "$SKILL" | head -n 1)
words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
if [ "$words" -le 35 ]; then
  ok "description is $words words (<=35)"
else
  bad "description is $words words (>35)"
fi
body_lines=$(awk '/^---$/ { n++; next } n >= 2 { count++ } END { print count + 0 }' "$SKILL")
if [ "$body_lines" -le 150 ]; then
  ok "body is $body_lines lines (<=150)"
else
  bad "body is $body_lines lines (>150)"
fi

has "criteria records the post URL" "$CRITERIA" 'https://www.instagram.com/p/DhWapb7uyuK/'
has "criteria records the post date" "$CRITERIA" '2026-12-24'
has "criteria records the retrieval date" "$CRITERIA" 'retrieved 2026-12-27'
has "criteria records the ask-after-list rule" "$CRITERIA" 'Ask for the list first'
has "criteria requires file:line evidence" "$CRITERIA" 'file:line'
has "criteria labels deletion sizes as estimates" "$CRITERIA" 'labelled estimates'
has "criteria reports missing web access or subagents" "$CRITERIA" 'Missing web access or subagents is reported'

has "skill names web research when access exists" "$SKILL" 'web access exists'
has "skill records source URL and retrieval date" "$SKILL" 'source URL and retrieval date'
has "skill reports missing web research" "$SKILL" 'web research not run'
has "skill requires file:line evidence" "$SKILL" 'file:line'
has "skill fans out read-only subagents" "$SKILL" 'read-only subagents'
has "skill keeps subagents read-only" "$SKILL" 'no edits, no deletes, no mutating commands and no writes'
has "skill has a serial fallback without subagents" "$SKILL" 'serial search when subagents are unavailable'
has "skill reports which subagent path ran" "$SKILL" 'report which path ran'

has "report field: slop type" "$SKILL" 'slop type'
has "report field: locations" "$SKILL" 'locations'
has "report field: estimated deletion size" "$SKILL" 'estimated deletion size'
has "report field: confidence" "$SKILL" 'confidence'
has "skill labels estimates" "$SKILL" 'labelled an estimate'
has "skill forbids fabricated evidence" "$SKILL" 'No fabricated evidence, counts, sources or capabilities'

has "skill asks for the list before deleting" "$SKILL" 'Show the list before asking to delete; ask before deleting'
has "skill never deletes in the audit pass" "$SKILL" 'The audit pass never deletes, rewrites or opens a deletion change'
has "skill keeps deletion as a separate confirmed step" "$SKILL" 'separate pass with its own budget, tests and full project gate'
has "skill requires confirmation before deletion" "$SKILL" 'confirm which items to delete'

truth "Related line names product-ui with a fallback" grep -qF 'Related: `product-ui` (fallback: ' "$SKILL"
truth "Related line names unslop with a fallback" grep -qF '`unslop` (fallback: ' "$SKILL"
truth "skill does not name product-ui or unslop outside Related" awk '/^Related:/ { next } /product-ui|unslop/ { found=1 } END { exit (found ? 1 : 0) }' "$SKILL"
truth "skill has no runtime or stack token" sh -c "! grep -qE '$FORBIDDEN' '$SKILL'"
truth "criteria has no runtime or stack token" sh -c "! grep -qE '$FORBIDDEN' '$CRITERIA'"

truth "README index lists slop-audit" grep -qF '`slop-audit`' "$README"
truth "router maps a slop audit request to slop-audit" grep -qE '^\| .*audit.* \| `slop-audit` \|$' "$ROUTER"
has "NOTICE credits the Instagram post idea" "$NOTICE" 'https://www.instagram.com/p/DhWapb7uyuK/'
has "NOTICE names the post author" "$NOTICE" 'Elite Developer Knowledge'
has "NOTICE lists slop-audit as original" "$NOTICE" '- `slop-audit`'
has "verify.sh runs slop-audit-test.sh" "$VERIFY" 'tests/slop-audit-test.sh'
truth "slop-audit-test.sh is wired into verify.sh" grep -qE 'sh "\$ROOT/dev/tests/slop-audit-test\.sh"' "$VERIFY"

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
