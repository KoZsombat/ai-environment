#!/bin/sh
# Workplace plan-only contract, loop/swarm and starter template checks.
# usage: sh tests/workplace-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
SKILLS="$ROOT/skills"
SKILL="$SKILLS/workplace/SKILL.md"
PLAN="$SKILLS/workplace/references/plan.md"
LOOP="$SKILLS/loop/SKILL.md"
SWARM="$SKILLS/swarm/SKILL.md"
PROGRAM_CHECK="$SKILLS/loop/references/program-check.sh"
STARTER="$ROOT/templates/starter"

unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY \
  GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_COMMON_DIR GIT_NAMESPACE \
  GIT_PREFIX GIT_CEILING_DIRECTORIES GIT_CONFIG GIT_CONFIG_PARAMETERS

pass=0
fail=0

ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }
falsy() { label=$1; shift; if "$@" >/dev/null 2>&1; then bad "$label"; else ok "$label"; fi; }

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

truth "workplace skill exists" test -f "$SKILL"

if [ -f "$SKILL" ]; then
  truth "workplace skill starts with a source line" grep -q '^> Original to this repo' "$SKILL"

  desc_words=$(awk '/^description:/ { sub(/^description:[ \t]*/, ""); print; exit }' "$SKILL" | wc -w | tr -d ' ')
  if [ -n "$desc_words" ] && [ "$desc_words" -le 35 ]; then
    ok "workplace description is $desc_words words (<=35)"
  else
    bad "workplace description is ${desc_words:-missing} words"
  fi

  body_lines=$(awk '/^---$/ { n++; next } n >= 2 { count++ } END { print count + 0 }' "$SKILL")
  if [ "$body_lines" -le 150 ]; then
    ok "workplace body is $body_lines lines (<=150)"
  else
    bad "workplace body is $body_lines lines (>150)"
  fi

  truth "workplace Related line has a fallback" grep -q '^Related:.*fallback:' "$SKILL"

  truth "workplace skill links plan reference" grep -q '](references/plan.md)' "$SKILL"
  truth "workplace skill mentions docs/workplace-plan.md" grep -q 'docs/workplace-plan.md' "$SKILL"
  truth "workplace skill mentions create mode" grep -qi 'create' "$SKILL"
  truth "workplace skill mentions refactor mode" grep -qi 'refactor' "$SKILL"
  truth "workplace skill mentions operate mode" grep -qi 'operate' "$SKILL"
  truth "workplace skill reads project state" grep -qiE 'read.*(project|repo|state|status)|(project|repo).*read|inspect.*(project|repo)|scan.*(project|repo)' "$SKILL"
  truth "workplace skill says only the plan is written" grep -qiE 'only .*docs/workplace-plan\.md|no file other than .*docs/workplace-plan\.md' "$SKILL"
  truth "workplace skill stops and shows the handoff prompt" grep -q 'Grill me about docs/workplace-plan.md. Read that file first and turn it into a spec.' "$SKILL"
  truth "workplace skill hands off to the loop" grep -qiE 'normal loop|hands off' "$SKILL"
  truth "workplace skill hands create to seed spec and re-grill" grep -qiE 'seed spec.*re-grill|re-grill.*seed spec' "$SKILL"
  truth "workplace skill mentions the preview contract" grep -qi 'Preview contract' "$SKILL"
  truth "workplace skill names the preview command or URL" grep -qi 'preview command or URL' "$SKILL"
  truth "workplace skill names the CI preview job" grep -qi 'CI preview job' "$SKILL"
  truth "workplace skill keeps the preview contract host-neutral" grep -qi 'host-neutral' "$SKILL"
  falsy "workplace skill has no creation or orchestration stages" grep -qiE '^## [2-8]\. (Idea|Interview|Plan|Distribute|Build|Lock|Orchestrate)|build the workplace|lock rules, skills|orchestrate single' "$SKILL"
  falsy "workplace skill links no removed references" grep -qE 'pipeline\.md|environment\.md|orchestration\.md|refactor\.md' "$SKILL"
fi

truth "workplace plan reference exists" test -f "$PLAN"
if [ -f "$PLAN" ]; then
  falsy "workplace plan links no removed references" grep -qE 'pipeline\.md|environment\.md|orchestration\.md|refactor\.md' "$PLAN"

  for heading in '## Mode' '## Audit' '## Steps' '## Start the loop'; do
    truth "workplace plan has heading $heading" grep -q "^$heading\$" "$PLAN"
  done

  truth "workplace plan says create mode covers an empty repo" grep -qiE 'create.*empty|empty.*create' "$PLAN"
  truth "workplace plan says refactor mode covers an existing repo" grep -qiE 'refactor.*existing|existing.*refactor' "$PLAN"

  for needle in 'Product surface' 'Chosen stack' 'run' 'build' 'test' 'lint' 'AGENTS.md' 'docs/security.md' 'docs/CONSTRAINTS.md' 'verify.sh' 'CI' 'browser screenshots' 'Core Web Vitals' 'check-evidence.sh'; do
    truth "workplace plan steps mention $needle" grep -q "$needle" "$PLAN"
  done
  falsy "workplace plan create track does not scaffold or init" grep -qiE 'copy the starter|templates/init\.sh.*<dir>|sh templates/init' "$PLAN"
  truth "workplace plan create track is plan-only" grep -qi 'do not scaffold or initialise' "$PLAN"
  falsy "workplace plan create track has no web-only heading" grep -q 'new web product' "$PLAN"
  truth "workplace plan create track hands off to seed spec and re-grill" grep -qiE 'seed spec.*re-grill|re-grill.*seed spec' "$PLAN"
  for needle in 'audit' 'oracle' 'baseline'; do
    truth "workplace plan steps mention refactor term $needle" grep -qi "$needle" "$PLAN"
  done

  truth "start loop prompt includes grill-me" grep -qiE 'grill(-| )me' "$PLAN"
  truth "start loop prompt includes docs/workplace-plan.md" grep -q 'docs/workplace-plan.md' "$PLAN"
  truth "start loop says no edits before approval" grep -qiE 'before .*approv|without .*approv|until .*approv|not (edit|create|write)|never (edit|create|write)|no (app|workplace|files|edits)|only .*plan|stop.*plan|stops.*plan' "$PLAN"
  truth "workplace plan has heading ## Preview" grep -q '^## Preview$' "$PLAN"
  truth "workplace plan names preview command or URL" grep -qi 'preview command or URL' "$PLAN"
  truth "workplace plan names CI preview job" grep -qi 'CI preview job' "$PLAN"
  truth "workplace plan names preview evidence path" grep -q 'docs/evidence/<slug>/' "$PLAN"
  truth "workplace plan records none with a reason" grep -qiE 'none[^.]*reason|reason[^.]*none' "$PLAN"
  truth "workplace plan create track carries the preview contract" sed -n '/## Create track/,/## Refactor track/p' "$PLAN" | grep -qi 'Preview contract'
  truth "workplace plan refactor track carries the preview contract" sed -n '/## Refactor track/,/## Operate track/p' "$PLAN" | grep -qi 'preview contract'
  truth "workplace plan operate track carries the preview contract" sed -n '/## Operate track/,/## Start the loop/p' "$PLAN" | grep -qi 'preview contract'
fi

truth "README lists workplace" grep -q '`workplace`' "$ROOT/README.md"
truth "NOTICE has a workplace bullet" grep -q '^- `workplace`' "$ROOT/NOTICE.md"
truth "workplace spec exists" test -f "$ROOT/docs/specs/workplace.md"
if [ -f "$ROOT/docs/specs/workplace.md" ]; then
  truth "workplace spec is ready" grep -q '^Status: ready$' "$ROOT/docs/specs/workplace.md"
  truth "workplace spec has ACCEPT" grep -q '^ACCEPT:' "$ROOT/docs/specs/workplace.md"
fi

falsy "no ShipLARP remains under skills" grep -Rq 'ShipLARP' "$SKILLS"
falsy "skills-test has no MAX_SKILLS" grep -q 'MAX_SKILLS' "$ROOT/tests/skills-test.sh"
falsy "CONSTRAINTS has no Skill count row" grep -qi 'Skill count' "$ROOT/docs/CONSTRAINTS.md"
truth "README says no skill count cap" grep -q 'No skill count cap' "$ROOT/README.md"

if [ -f "$LOOP" ]; then
  for needle in 'docs/program.md' 'references/program.md' 'main thread is the orchestrator' 'heavy build/test lease'; do
    truth "loop skill mentions $needle" grep -q "$needle" "$LOOP"
  done
  truth "loop re-grills before a deferred task" grep -qE 'Re-grill.*grill-me|grill-me.*Re-grill' "$LOOP"
  truth "loop mandates swarm for 2+ independent ready tasks" sh -c "grep -Fq '2+ independent ready tasks' '$LOOP' && grep -Fq 'is mandatory' '$LOOP' && grep -Fq 'concurrently' '$LOOP' && grep -Fq 'one worker per ready task' '$LOOP'"
  truth "program.md carries one standalone brief per ready task" sh -c "grep -Fq 'one standalone brief per ready task' '$SKILLS/loop/references/program.md' && grep -Fq 'concurrently' '$SKILLS/loop/references/program.md'"
fi

GRILL="$SKILLS/grill-me/SKILL.md"
PLAN_SKILL="$SKILLS/planning-and-task-breakdown/SKILL.md"
if [ -f "$GRILL" ]; then
  truth "grill-me defines seed spec scope" grep -Fq '**Seed spec**' "$GRILL"
  truth "grill-me defines task re-grill scope" grep -Fq '**Task re-grill**' "$GRILL"
  truth "grill-me template has Deferred section" grep -q '^## Deferred$' "$GRILL"
  truth "grill-me keeps Deferred out of open questions" grep -q 'Never put a required task decision in `## Open questions`' "$GRILL"
fi
truth "planning marks Re-grill tasks" grep -q 'Re-grill: task N' "$PLAN_SKILL"
truth "loop program reference exists" test -f "$SKILLS/loop/references/program.md"
truth "loop program check exists" test -f "$PROGRAM_CHECK"

if [ -f "$SWARM" ]; then
  for needle in 'orchestrator' 'explicit out-of-scope' 'build/test lease'; do
    truth "swarm skill mentions $needle" grep -q "$needle" "$SWARM"
  done
  truth "swarm confines subagents to concurrent tasks" sh -c "grep -Fq 'subagents only for concurrent' '$SWARM' && grep -Fq 'never for 1-1 tasks' '$SWARM'"
fi

# Exercise the program check on overlapping, separate-wave and draft fixtures.
if [ -f "$PROGRAM_CHECK" ]; then
  mkdir -p "$TMP/prog/docs/specs"
  printf '# A\n\nStatus: ready\n\nACCEPT: sh verify.sh\n' > "$TMP/prog/docs/specs/a.md"
  printf '# B\n\nStatus: ready\n\nACCEPT: sh verify.sh\n' > "$TMP/prog/docs/specs/b.md"
  printf '# Draft\n\nStatus: draft\n\nACCEPT: sh verify.sh\n' > "$TMP/prog/docs/specs/draft.md"

  cat > "$TMP/prog/overlap.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| a | docs/specs/a.md | 1 | src/a.py | queued |
| b | docs/specs/b.md | 1 | src/a.py/x.py | queued |
EOF
  if (cd "$TMP/prog" && sh "$PROGRAM_CHECK" overlap.md) > "$TMP/out" 2> "$TMP/err"; then
    bad "program check accepted same-wave overlapping paths"
  elif grep -q 'overlap wave 1' "$TMP/err"; then
    ok "program check rejects same-wave overlapping paths"
  else
    bad "program check failed without overlap wave 1: $(cat "$TMP/err")"
  fi

  cat > "$TMP/prog/waves.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| a | docs/specs/a.md | 1 | src/a.py | queued |
| b | docs/specs/b.md | 2 | src/a.py/x.py | queued |
EOF
  if (cd "$TMP/prog" && sh "$PROGRAM_CHECK" waves.md) > "$TMP/out" 2> "$TMP/err"; then
    ok "program check accepts overlapping paths in different waves"
  else
    bad "program check rejected different-wave paths: $(cat "$TMP/err")"
  fi

  cat > "$TMP/prog/draft.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| draft | docs/specs/draft.md | 1 | src/draft.py | queued |
EOF
  if (cd "$TMP/prog" && sh "$PROGRAM_CHECK" draft.md) > "$TMP/out" 2> "$TMP/err"; then
    bad "program check accepted a draft spec"
  else
    ok "program check rejects a draft spec"
  fi

  cat > "$TMP/prog/two.md" <<'EOF'
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| a | docs/specs/a.md | 1 | src/a.py | queued |
| b | docs/specs/b.md | 1 | src/b.py | queued |
EOF
  if (cd "$TMP/prog" && sh "$PROGRAM_CHECK" two.md) > "$TMP/out" 2> "$TMP/err"; then
    ok "program check accepts two independent same-wave tasks"
  else
    bad "program check rejected two independent same-wave tasks: $(cat "$TMP/err")"
  fi
fi

for f in docs/feature-map.md docs/mistakes.md docs/program.md \
  scripts/check-feature-map.sh scripts/check-mistakes.sh \
  scripts/program-check.sh tests/workplace-test.sh; do
  truth "starter template has $f" test -f "$STARTER/$f"
done
if [ -f "$STARTER/verify.sh" ]; then
  truth "starter verify runs check-mistakes.sh" grep -q 'check-mistakes.sh' "$STARTER/verify.sh"
  truth "starter verify runs program-check.sh" grep -q 'program-check.sh' "$STARTER/verify.sh"
fi
if [ -f "$STARTER/tests/workplace-test.sh" ]; then
  if out=$(sh "$STARTER/tests/workplace-test.sh" 2>&1); then
    ok "starter workplace test passes"
  else
    bad "starter workplace test failed: $out"
  fi
fi

truth "README has plain-chat heading" grep -q '^### Use it without installing$' "$ROOT/README.md"
truth "README says no download or loader needed" grep -qi 'No download or skill loader' "$ROOT/README.md"
truth "README says working psychology" grep -qi 'working psychology' "$ROOT/README.md"

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
