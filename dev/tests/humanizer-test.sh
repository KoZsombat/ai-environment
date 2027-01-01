#!/bin/sh
# Budget, attribution, pattern catalog and marketing-handoff checks for humanizer.
# usage: sh dev/tests/humanizer-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SKILL="$ROOT/skills/humanizer/SKILL.md"
PATTERNS="$ROOT/skills/humanizer/references/patterns.md"
LICENSE="$ROOT/licenses/blader-humanizer.txt"
NOTICE="$ROOT/NOTICE.md"
README="$ROOT/README.md"
ROUTER="$ROOT/skills/router/SKILL.md"
FORBIDDEN='disable-model-invocation|argument-hint|Claude Code|Codex|~/\.|subagent_type|Skill tool|Task tool|TypeScript|React|Next\.js|Tailwind|shadcn|pstack-models|Vue|Angular|Django|Rails|Laravel|Flask|FastAPI|SwiftUI|Jetpack Compose'
PIN=a32f24407364c74c812b43c15926d638bee1e072

pass=0
fail=0
ok() { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

has() { grep -Fq -- "$2" "$1"; }
has_re() { grep -Eq -- "$2" "$1"; }
has_i() { grep -Fqi -- "$2" "$1"; }

[ -f "$SKILL" ] || { bad "missing skills/humanizer/SKILL.md"; printf '\n%s passed, %s failed\n' "$pass" "$fail"; exit 1; }
[ -f "$PATTERNS" ] || { bad "missing skills/humanizer/references/patterns.md"; printf '\n%s passed, %s failed\n' "$pass" "$fail"; exit 1; }

if [ "$(sed -n 's/^name: *//p' "$SKILL" | head -n 1)" = "humanizer" ]; then
  ok "humanizer: name matches the directory"
else
  bad "humanizer: name does not match the directory"
fi

desc=$(sed -n 's/^description: *//p' "$SKILL" | head -n 1)
if [ -n "$desc" ]; then
  words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
  if [ "$words" -le 35 ]; then
    ok "humanizer: description is $words words"
  else
    bad "humanizer: description is $words words (max 35)"
  fi
else
  bad "humanizer: missing description"
fi

body_start=$(awk 'BEGIN { n = 0 } /^---$/ { n++; if (n == 2) { print NR + 1; exit } }' "$SKILL")
if [ -n "$body_start" ]; then
  body_lines=$(awk -v s="$body_start" 'NR >= s' "$SKILL" | wc -l | tr -d ' ')
  if [ "$body_lines" -le 150 ]; then
    ok "humanizer: body is $body_lines lines"
  else
    bad "humanizer: body is $body_lines lines (max 150)"
  fi
else
  bad "humanizer: no closing frontmatter"
fi

if has "$SKILL" '> Adapted from [blader/humanizer](https://github.com/blader/humanizer/blob/'"$PIN"'/SKILL.md), MIT, (c) 2025 Siqi Chen.'; then
  ok "humanizer: source line names pinned blader/humanizer"
else
  bad "humanizer: source line missing pinned blader/humanizer attribution"
fi

if [ -f "$LICENSE" ] && has "$LICENSE" 'MIT License' && has "$LICENSE" 'Copyright (c) 2025 Siqi Chen' && has "$LICENSE" 'Permission is hereby granted' && has "$LICENSE" 'THE SOFTWARE IS PROVIDED "AS IS"'; then
  ok "humanizer: MIT license text kept"
else
  bad "humanizer: missing or altered licenses/blader-humanizer.txt"
fi

if [ -f "$NOTICE" ] && has "$NOTICE" '## blader/humanizer' && has "$NOTICE" "$PIN" && has "$NOTICE" 'Copyright (c) 2025 Siqi Chen' && has "$NOTICE" '`humanizer` from `SKILL.md`' && has "$NOTICE" 'references/patterns.md'; then
  ok "humanizer: NOTICE row names source pin and adapted files"
else
  bad "humanizer: NOTICE missing blader/humanizer attribution"
fi

if has "$SKILL" '[patterns.md](references/patterns.md)' && [ -f "$PATTERNS" ]; then
  ok "humanizer: links references/patterns.md"
else
  bad "humanizer: patterns reference is not linked"
fi

missing=""
n=1
while [ "$n" -le 26 ]; do
  if ! grep -Eq "^### $n\. " "$PATTERNS"; then missing="$missing $n"; fi
  n=$((n + 1))
done
if [ -z "$missing" ]; then
  ok "humanizer: pattern reference has all 26 numbered patterns"
else
  bad "humanizer: pattern reference missing numbered patterns:$missing"
fi

if has_re "$PATTERNS" '^## A\. .+' && has_re "$PATTERNS" '^## F\. .+' && has "$PATTERNS" 'Before:' && has "$PATTERNS" 'After:'; then
  ok "humanizer: pattern reference keeps grouped before/after catalog"
else
  bad "humanizer: pattern reference lost groups or before/after examples"
fi

if has "$SKILL" '**Mark the tells.**' && has "$SKILL" '**Draft the rewrite.**' && has "$SKILL" '**Verify claims survived.**' && has "$SKILL" '**Final check.**'; then
  ok "humanizer: defines mark, rewrite, claim check and final check"
else
  bad "humanizer: missing a required method step"
fi

if has "$SKILL" 'writing sample or brand voice' && has "$SKILL" 'The sample overrides the patterns'; then
  ok "humanizer: rewrite uses a voice sample or brand voice that overrides patterns"
else
  bad "humanizer: missing voice sample override"
fi

if has "$SKILL" 'fact, name, number, date, quote, citation, ranking' && has "$SKILL" 'lost or changed claim as an error'; then
  ok "humanizer: claim preservation covers facts, names, numbers and claims"
else
  bad "humanizer: claim preservation check is incomplete"
fi

if has "$SKILL" '`pasted text`, `file mode`, `embedded mode`' && has_i "$SKILL" '### Pasted text' && has_i "$SKILL" '### File mode' && has_i "$SKILL" '### Embedded mode'; then
  ok "humanizer: defines pasted text, file mode and embedded mode"
else
  bad "humanizer: missing an output mode"
fi

if has "$SKILL" 'read the whole current file from disk' && has "$SKILL" 'keep code blocks, inline code, commands, paths' && has "$SKILL" 'sections you reviewed'; then
  ok "humanizer: file mode reads the whole file and preserves non-prose"
else
  bad "humanizer: file mode contract is incomplete"
fi

if has "$SKILL" 'docs/product-marketing.md' && has "$SKILL" 'brand voice' && has "$SKILL" 'customer language' && has "$SKILL" 'words to avoid'; then
  ok "humanizer: embedded mode reads marketing voice inputs"
else
  bad "humanizer: embedded mode missing marketing voice inputs"
fi

if has "$SKILL" 'When a voice sample conflicts with a pattern, the sample wins.'; then
  ok "humanizer: voice sample wins over a pattern"
else
  bad "humanizer: missing voice-sample precedence rule"
fi

if has "$SKILL" 'return only the final text' && has "$SKILL" 'name any tells that survived' && has "$SKILL" 'Preserve every fact, name, number, claim, quote and citation'; then
  ok "humanizer: embedded mode returns only final text, reports surviving tells and preserves claims"
else
  bad "humanizer: embedded mode output contract is incomplete"
fi

if has "$SKILL" 'Claim preservation belongs here' && has "$SKILL" 'general docs and technical AI-tell cleanup is a separate job'; then
  ok "humanizer: boundary with general AI-tell cleanup is explicit"
else
  bad "humanizer: missing boundary with general AI-tell cleanup"
fi

related=$(grep -E '^Related:' "$SKILL" | head -n 1)
if printf '%s\n' "$related" | grep -Fq '`unslop` (fallback: '; then
  ok "humanizer: Related names unslop with a fallback"
else
  bad "humanizer: Related missing unslop fallback"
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
  ok "humanizer: every Related clause carries a fallback"
else
  bad "humanizer: a Related clause lacks a fallback"
fi

if [ -z "$(grep -n '`unslop`' "$SKILL" | grep -v '^[0-9]*:Related:')" ]; then
  ok "humanizer: unslop is named only on the Related line"
else
  bad "humanizer: unslop is named outside the Related line"
fi

hit=$(grep -nE "$FORBIDDEN" "$SKILL" | head -n 1)
if [ -z "$hit" ]; then
  ok "humanizer: no forbidden token in SKILL.md"
else
  bad "humanizer: forbidden token at $hit"
fi

hit=$(grep -nE "$FORBIDDEN" "$PATTERNS" | head -n 1)
if [ -z "$hit" ]; then
  ok "humanizer: no forbidden token in patterns reference"
else
  bad "humanizer: forbidden token in patterns reference at $hit"
fi

if [ -f "$README" ] && has "$README" '`humanizer`'; then
  ok "humanizer: README lists the skill"
else
  bad "humanizer: README does not list humanizer"
fi

if [ -f "$ROUTER" ] && grep -Eq '^\|.*\| `humanizer` \|$' "$ROUTER"; then
  ok "humanizer: router maps a matching request"
else
  bad "humanizer: router missing humanizer row"
fi

if grep -Fq 'tests/humanizer-test.sh' "$ROOT/verify.sh"; then
  ok "humanizer: verify.sh runs the test"
else
  bad "humanizer: verify.sh does not run the test"
fi

if has "$ROOT/dev/tests/skills-test.sh" 'blader' && has "$ROOT/dev/tests/skills-test.sh" 'licenses/blader-humanizer.txt'; then
  ok "humanizer: skills-test allows the pinned MIT source and license"
else
  bad "humanizer: skills-test missing blader source allowance"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
