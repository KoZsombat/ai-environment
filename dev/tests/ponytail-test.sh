#!/bin/sh
# Ponytail least-code mode: budgets, source/license/NOTICE, ladder, never-cut,
# levels, invocation keywords, forbidden tokens, README/router, Related fallbacks.
# usage: sh dev/tests/ponytail-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SKILL="$ROOT/skills/ponytail/SKILL.md"
LICENSE="$ROOT/licenses/dietrichgebert-ponytail.txt"
NOTICE="$ROOT/NOTICE.md"
LOOP="$ROOT/skills/loop/SKILL.md"
TDD="$ROOT/skills/tdd/SKILL.md"
ROUTER="$ROOT/skills/router/SKILL.md"
README="$ROOT/README.md"
INSTALL="$ROOT/install.sh"
SKILLS_TEST="$ROOT/dev/tests/skills-test.sh"
VERIFY="$ROOT/verify.sh"
MAX_DESC_WORDS=35
MAX_BODY_LINES=150
FORBIDDEN='disable-model-invocation|argument-hint|Claude Code|Codex|~/\.|subagent_type|Skill tool|Task tool|TypeScript|React|Next\.js|Tailwind|shadcn|pstack-models|Vue|Angular|Django|Rails|Laravel|Flask|FastAPI|SwiftUI|Jetpack Compose'

pass=0
fail=0
ok() { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }
has() { grep -Fq -- "$2" "$1"; }
has_re() { grep -Eq -- "$2" "$1"; }
has_i() { grep -Fqi -- "$2" "$1"; }
no_slash() { ! grep -Eq '(^|[[:space:]`])/ponytail([[:space:]`]|$)' "$1"; }

truth "skill exists" test -f "$SKILL"
truth "license exists" test -f "$LICENSE"
truth "skill name matches directory" test "$(sed -n 's/^name: *//p' "$SKILL" | head -n 1)" = "ponytail"

desc=$(sed -n 's/^description: *//p' "$SKILL" | head -n 1)
desc_has() { printf '%s\n' "$desc" | grep -Fqi -- "$1"; }
words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
truth "description is $words words (max $MAX_DESC_WORDS)" test "$words" -le "$MAX_DESC_WORDS"
for kw in 'ponytail' 'be lazy' 'simplest solution' 'yagni' 'over-engineering' 'lite' 'full' 'ultra'; do
  truth "description names '$kw'" desc_has "$kw"
done

body_start=$(awk 'BEGIN { n = 0 } /^---$/ { n++; if (n == 2) { print NR + 1; exit } }' "$SKILL")
body_lines=$(awk -v s="$body_start" 'NR >= s' "$SKILL" | wc -l | tr -d ' ')
truth "body is $body_lines lines (max $MAX_BODY_LINES)" test "$body_lines" -le "$MAX_BODY_LINES"

# Pinned upstream attribution, not the runtime-specific frontmatter.
truth "source line marks the adapted skill" has_re "$SKILL" '^> Adapted from'
truth "source line links the pinned upstream" has "$SKILL" 'DietrichGebert/ponytail/blob/ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10/SKILL.md'
truth "source line names the MIT copyright" has "$SKILL" 'MIT, (c) 2026 DietrichGebert'
truth "license is the MIT text" has "$LICENSE" 'MIT License'
truth "license keeps the upstream copyright" has "$LICENSE" 'Copyright (c) 2026 DietrichGebert'
truth "license keeps the permission grant" has "$LICENSE" 'Permission is hereby granted'
truth "license keeps the warranty disclaimer" has "$LICENSE" 'THE SOFTWARE IS PROVIDED "AS IS"'
truth "NOTICE names the upstream repo" has "$NOTICE" 'https://github.com/DietrichGebert/ponytail'
truth "NOTICE pins the commit" has "$NOTICE" 'ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10'
truth "NOTICE keeps the copyright" has "$NOTICE" 'Copyright (c) 2026 DietrichGebert'
truth "NOTICE lists the adapted skill" has "$NOTICE" '- `ponytail` from `SKILL.md`'

# The smallest-complete-change ladder, six ordered options.
steps=$(grep -cE '^[1-6]\. ' "$SKILL")
truth "ladder has six ordered steps" test "$steps" -eq 6
for step in 'Does it need to exist?' 'Already in this codebase' 'Standard library or a platform feature?' 'An installed dependency?' 'Can it be one line a reader gets at a glance?' 'the minimum code that works'; do
  truth "ladder includes '$step'" has "$SKILL" "$step"
done
truth "laziness is about the solution, not the change" has "$SKILL" 'Be lazy about the solution, never about the change itself'
truth "ladder finishes callers, tests and fixtures" has "$SKILL" 'including the callers, tests and fixtures your change breaks'
truth "lazy code still gets a check" has "$SKILL" 'Lazy code without its check is unfinished'
truth "shortcut comments name the limit and upgrade" has "$SKILL" 'shortcut: <the limit>, <when to upgrade>'

# The never-cut list.
never=$(grep -F 'Never cut:' "$SKILL")
never_has() { printf '%s\n' "$never" | grep -Fq -- "$1"; }
for kw in 'validation at trust boundaries' 'error handling that prevents data loss' 'security' 'accessibility' 'the calibration real hardware needs' 'anything the user asked for'; do
  truth "never-cut list includes '$kw'" never_has "$kw"
done
truth "the never-cut list exists" test -n "$never"

# Levels and invocation language.
for level in '**lite**' '**full**' '**ultra**'; do
  truth "levels table has $level" has "$SKILL" "$level"
done
truth "full is the default level" has_re "$SKILL" '^\| \*\*full\*\* \|.*Default\.'
truth "lite names the smaller option" has "$SKILL" 'Name the smaller option in one line'
truth "ultra questions the request" has "$SKILL" 'question the request'
truth "session runs until stop ponytail or normal mode" has "$SKILL" 'stop ponytail'
truth "session resets to normal mode" has "$SKILL" 'normal mode'
truth "level switch is not a runtime slash command" has_re "$SKILL" 'Switch level:'
truth "reply ends with the skipped or risk line" has "$SKILL" 'End your reply with one or two lines'
truth "reply line names what was skipped" has "$SKILL" 'what you skipped'
truth "reply line names the risk" has "$SKILL" 'risk the user must know'

# Runtime-specific frontmatter and slash commands must stay out.
hit=$(grep -nE "$FORBIDDEN" "$SKILL" | head -n 1)
truth "no forbidden runtime or stack token${hit:+ at $hit}" test -z "$hit"
truth "no argument-hint field" sh -c '! grep -qF -- "argument-hint" "$1"' _ "$SKILL"
truth "no runtime slash command" no_slash "$SKILL"

# Related clauses on ponytail and its two consumers carry fallbacks.
related_ok() {
  awk '
    /^Related:/ {
      found = 1
      line = $0
      sub(/^Related:[ \t]*/, "", line)
      m = split(line, clauses, ",")
      for (i = 1; i <= m; i++) {
        c = clauses[i]
        sub(/^[ \t]+/, "", c)
        sub(/[ \t]+$/, "", c)
        if (c !~ /^`[A-Za-z0-9_.-]+` \(fallback: [^)]+\)$/) bad = 1
      }
    }
    END { exit (!found || bad) }
  ' "$1"
}
truth "ponytail Related clauses carry fallbacks" related_ok "$SKILL"
truth "loop Related points at ponytail with a fallback" has_re "$LOOP" '^Related:.*`ponytail` \(fallback: [^)]+\)'
truth "tdd Related points at ponytail with a fallback" has_re "$TDD" '^Related:.*`ponytail` \(fallback: [^)]+\)'

# README index, router row, attribution copy and the gate.
truth "README index lists ponytail" has_re "$README" '^- \*\*Spec and build:\*\*.*`ponytail`'
truth "router maps the least-code phrases to ponytail" has "$ROUTER" '| `ponytail` |'
truth "router row names be lazy" has "$ROUTER" 'be lazy'
truth "router row names yagni" has "$ROUTER" 'yagni'
truth "router row names over-engineering" has "$ROUTER" 'over-engineering'
truth "install copies the license texts" has "$INSTALL" 'cp "$LICENSES_SRC"/*.txt'
truth "skills-test checks the ponytail license" has "$SKILLS_TEST" 'licenses/dietrichgebert-ponytail.txt'
truth "skills-test accepts the ponytail source" has "$SKILLS_TEST" '|DietrichGebert'
truth "verify.sh runs the ponytail test" has "$VERIFY" 'tests/ponytail-test.sh'

for extra in ponytail-review ponytail-audit ponytail-gain ponytail-debt ponytail-help; do
  truth "no extra suite skill: $extra" test ! -e "$ROOT/skills/$extra"
done

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
