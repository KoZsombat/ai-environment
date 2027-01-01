#!/bin/sh
# Budget, attribution, subset, council and marketing-handoff checks for marketing-council.
# usage: sh dev/tests/marketing-council-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SKILLDIR="$ROOT/skills/marketing-council"
SKILL="$SKILLDIR/SKILL.md"
REFS="$SKILLDIR/references"
LICENSE="$ROOT/licenses/coreyhaines31-marketingskills.txt"
NOTICE="$ROOT/NOTICE.md"
README="$ROOT/README.md"
ROUTER="$ROOT/skills/router/SKILL.md"
CONTEXT="$ROOT/docs/product-marketing.md"
HUMANIZER="$ROOT/skills/humanizer/SKILL.md"
FORBIDDEN='disable-model-invocation|argument-hint|Claude Code|Codex|~/\.|subagent_type|Skill tool|Task tool|TypeScript|React|Next\.js|Tailwind|shadcn|pstack-models|Vue|Angular|Django|Rails|Laravel|Flask|FastAPI|SwiftUI|Jetpack Compose'
PIN=52e78c716af775e50b80f72025413872aa0b09b5

pass=0
fail=0
ok() { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

has() { grep -Fq -- "$2" "$1"; }
has_re() { grep -Eq -- "$2" "$1"; }
has_i() { grep -Fqi -- "$2" "$1"; }

[ -f "$SKILL" ] || { bad "missing skills/marketing-council/SKILL.md"; printf '\n%s passed, %s failed\n' "$pass" "$fail"; exit 1; }

if [ "$(sed -n 's/^name: *//p' "$SKILL" | head -n 1)" = "marketing-council" ]; then
  ok "marketing-council: name matches the directory"
else
  bad "marketing-council: name does not match the directory"
fi

desc=$(sed -n 's/^description: *//p' "$SKILL" | head -n 1)
if [ -n "$desc" ]; then
  words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
  if [ "$words" -le 35 ]; then
    ok "marketing-council: description is $words words"
  else
    bad "marketing-council: description is $words words (max 35)"
  fi
else
  bad "marketing-council: missing description"
fi

body_start=$(awk 'BEGIN { n = 0 } /^---$/ { n++; if (n == 2) { print NR + 1; exit } }' "$SKILL")
if [ -n "$body_start" ]; then
  body_lines=$(awk -v s="$body_start" 'NR >= s' "$SKILL" | wc -l | tr -d ' ')
  if [ "$body_lines" -le 150 ]; then
    ok "marketing-council: body is $body_lines lines"
  else
    bad "marketing-council: body is $body_lines lines (max 150)"
  fi
else
  bad "marketing-council: no closing frontmatter"
fi

if has "$SKILL" '> Adapted from [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/'"$PIN"')' && has "$SKILL" 'MIT, Copyright (c) 2025 Corey Haines' && has_i "$SKILL" 'Changes:'; then
  ok "marketing-council: source line names pinned coreyhaines31/marketingskills with license and changes"
else
  bad "marketing-council: source line missing pinned attribution, license or changes"
fi

if [ -f "$LICENSE" ] && has "$LICENSE" 'MIT License' && has "$LICENSE" 'Copyright (c) 2025 Corey Haines' && has "$LICENSE" 'Permission is hereby granted' && has "$LICENSE" 'THE SOFTWARE IS PROVIDED "AS IS"'; then
  ok "marketing-council: MIT license text kept"
else
  bad "marketing-council: missing or altered licenses/coreyhaines31-marketingskills.txt"
fi

if [ -f "$NOTICE" ] && has "$NOTICE" '## coreyhaines31/marketingskills' && has "$NOTICE" "$PIN" && has "$NOTICE" 'Copyright (c) 2025 Corey Haines' && has "$NOTICE" '`marketing-council` from the 32 app-relevant skills' && has "$NOTICE" '`docs/product-marketing.md`'; then
  ok "marketing-council: NOTICE row names source pin, license and adapted files"
else
  bad "marketing-council: NOTICE missing coreyhaines31 attribution"
fi

# Every reference must be linked from the skill and stay compressed.
for ref in council.md foundation.md copy-conversion.md launch-growth.md seo.md measurement.md; do
  if [ -f "$REFS/$ref" ] && grep -Fq "[$ref](references/$ref)" "$SKILL"; then
    ok "marketing-council: links references/$ref"
  else
    bad "marketing-council: reference $ref missing or not linked"
  fi
done

for f in "$REFS"/*.md; do
  [ -f "$f" ] || continue
  lines=$(wc -l < "$f" | tr -d ' ')
  if [ "$lines" -le 160 ]; then
    ok "marketing-council: $(basename "$f") is compressed ($lines lines)"
  else
    bad "marketing-council: $(basename "$f") is $lines lines (max 160)"
  fi
  if has "$f" 'coreyhaines31/marketingskills'; then
    ok "marketing-council: $(basename "$f") carries source note"
  else
    bad "marketing-council: $(basename "$f") missing source note"
  fi
done

# Every app-relevant subset area must be covered by the compressed references.
missing=""
for area in product-marketing customer-research marketing-psychology offers pricing competitors launch marketing-plan marketing-ideas copywriting copy-editing cro signup onboarding popups paywalls emails social content-strategy referrals lead-magnets free-tools churn-prevention seo-audit ai-seo schema site-architecture programmatic-seo analytics conversion-tracking ab-testing attribution; do
  if ! grep -rFq -- "$area" "$REFS"; then missing="$missing $area"; fi
done
if [ -z "$missing" ]; then
  ok "marketing-council: all 32 app-relevant subset areas are present"
else
  bad "marketing-council: subset areas missing:$missing"
fi

# Master council protocol: simulation, seats, dissenter, grounding, no fabrication, critique not author.
COUNCIL="$REFS/council.md"
if has "$COUNCIL" 'Simulated council' && has "$COUNCIL" '3-5' && has_i "$COUNCIL" 'at least one designated dissenter' && has_i "$COUNCIL" 'disagreement map' && has_re "$COUNCIL" "Chair.s synthesis" && has_i "$COUNCIL" 'not write copy' && has_i "$COUNCIL" 'critiques the plan or copy'; then
  ok "marketing-council: council defines simulation, 3-5 seats, dissenter, disagreement map, chair synthesis and critique-only role"
else
  bad "marketing-council: council protocol missing a required rule"
fi

if has_i "$COUNCIL" 'no fabricated quotes' && has_i "$COUNCIL" 'no invented endorsements' && has_i "$COUNCIL" 'grounded in each advisor' && has_i "$COUNCIL" 'named competitor'; then
  ok "marketing-council: council forbids fabricated quotes and invented endorsements and grounds takes"
else
  bad "marketing-council: council grounding rules incomplete"
fi

missing=""
for advisor in Godin Ogilvy Schwartz Hopkins Halbert Brunson Hormozi Dunford Sutherland Sharp Handley Vaynerchuk; do
  if ! grep -Fq -- "$advisor" "$COUNCIL"; then missing="$missing $advisor"; fi
done
if [ -z "$missing" ]; then
  ok "marketing-council: compressed bench names all 12 advisors"
else
  bad "marketing-council: bench missing advisors:$missing"
fi

# Product marketing context doc and path.
if [ -f "$CONTEXT" ] && has "$CONTEXT" '## Product Overview' && has "$CONTEXT" '## Target Audience' && has "$CONTEXT" '## Positioning' && has "$CONTEXT" '## Customer Language' && has "$CONTEXT" '## Brand Voice' && has "$CONTEXT" '## Proof Points'; then
  ok "marketing-council: docs/product-marketing.md carries product, audience, positioning, customer language, brand voice and proof"
else
  bad "marketing-council: docs/product-marketing.md missing required context sections"
fi

if has "$SKILL" 'docs/product-marketing.md' && has_i "$SKILL" 'create or update' && ! has "$SKILL" '.agents/product-marketing'; then
  ok "marketing-council: reads and can create docs/product-marketing.md without the old .agents path"
else
  bad "marketing-council: product-marketing path or create/update rule missing"
fi

# Humanizer handoff and mutual Related links.
related=$(grep -E '^Related:' "$SKILL" | head -n 1)
if printf '%s\n' "$related" | grep -Fq '`humanizer` (fallback: apply the humanizer rules yourself)'; then
  ok "marketing-council: Related names humanizer with the required fallback"
else
  bad "marketing-council: Related missing humanizer fallback"
fi

if printf '%s\n' "$related" | awk '
  BEGIN { ok = 1 }
  {
    line = $0
    sub(/^Related:[ \t]*/, "", line)
    if (line == "") { exit 1 }
    m = split(line, clauses, ",")
    for (i = 1; i <= m; i++) {
      c = clauses[i]
      sub(/^[ \t]+/, "", c); sub(/[ \t]+$/, "", c)
      if (c !~ /^`[A-Za-z0-9_.-]+` \(fallback: [^)]+\)$/) exit 1
    }
  }
  END { if (!ok) exit 1 }
'; then
  ok "marketing-council: every Related clause carries a fallback"
else
  bad "marketing-council: a Related clause lacks a fallback"
fi

if has_i "$SKILL" 'humanizer pass in embedded mode' && has "$SKILL" 'brand voice and customer language' && has "$SKILL" 'Preserve every fact, name, number' && has_i "$SKILL" 'stated fallback' && has_i "$SKILL" 'Do not skip'; then
  ok "marketing-council: copy path runs the humanizer embedded pass with brand voice, customer language and claim preservation"
else
  bad "marketing-council: humanizer copy path or fallback rule is incomplete"
fi

if [ -z "$(grep -nE '`(humanizer|unslop|verify)`' "$SKILL" | grep -v '^[0-9]*:Related:')" ]; then
  ok "marketing-council: other skills are named only on the Related line"
else
  bad "marketing-council: another skill is named outside the Related line"
fi

hrelated=$(grep -E '^Related:' "$HUMANIZER" | head -n 1)
if [ -f "$HUMANIZER" ] && printf '%s\n' "$hrelated" | grep -Fq '`marketing-council` (fallback: ' && printf '%s\n' "$hrelated" | grep -Fq '`unslop` (fallback: '; then
  ok "humanizer: Related names marketing-council and unslop with fallbacks"
else
  bad "humanizer: Related missing marketing-council fallback link"
fi

if has_i "$HUMANIZER" 'If the calling skill is unavailable'; then
  ok "humanizer: states the fallback in the body"
else
  bad "humanizer: fallback not stated in the body"
fi

# README, router, verify and skills-test integration.
if has "$README" '`marketing-council`'; then
  ok "marketing-council: README lists the skill"
else
  bad "marketing-council: README does not list marketing-council"
fi

if has_re "$ROUTER" '^\|.*\| `marketing-council` \|$'; then
  ok "marketing-council: router maps a matching request"
else
  bad "marketing-council: router missing marketing-council row"
fi

if has "$ROOT/verify.sh" 'tests/marketing-council-test.sh'; then
  ok "marketing-council: verify.sh runs the test"
else
  bad "marketing-council: verify.sh does not run the test"
fi

if has "$ROOT/dev/tests/skills-test.sh" 'coreyhaines' && has "$ROOT/dev/tests/skills-test.sh" 'licenses/coreyhaines31-marketingskills.txt'; then
  ok "marketing-council: skills-test allows the pinned MIT source and license"
else
  bad "marketing-council: skills-test missing coreyhaines source allowance"
fi

# Forbidden runtime/stack tokens in the skill and its references.
hit=$(grep -nE "$FORBIDDEN" "$SKILL" | head -n 1)
if [ -z "$hit" ]; then
  ok "marketing-council: no forbidden token in SKILL.md"
else
  bad "marketing-council: forbidden token in SKILL.md at $hit"
fi

hit=$(grep -rnE "$FORBIDDEN" "$REFS" | head -n 1)
if [ -z "$hit" ]; then
  ok "marketing-council: no forbidden token in references"
else
  bad "marketing-council: forbidden token in references at $hit"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
