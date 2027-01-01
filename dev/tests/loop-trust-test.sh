#!/bin/sh
# Loop trust fixes: grill ask format and model question, split-build dispatch,
# final Evidence proof, cleanup consent/stages and uncapped context notes.
# usage: sh dev/tests/loop-trust-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
GRILL="$ROOT/skills/grill-me/SKILL.md"
LOOP="$ROOT/skills/loop/SKILL.md"
SPLIT="$ROOT/skills/split-build/SKILL.md"
PR="$ROOT/skills/loop/references/pr.md"
MODELS="$ROOT/models.md"
RULES="$ROOT/rules/global.md"
EXTRAS="$ROOT/extras/README.md"
CONTEXT="$ROOT/docs/CONTEXT.md"
SPECS="$ROOT/docs/specs/README.md"
AGENTS="$ROOT/AGENTS.md"
DECISIONS="$ROOT/docs/decisions.md"
VERIFY="$ROOT/verify.sh"
PROFILE="$ROOT/extras/omp/profiles/context.yml"

pass=0
fail=0

ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

has_all() {
  file=$1
  shift
  for needle in "$@"; do
    grep -Fq -- "$needle" "$ROOT/$file" || return 1
  done
}

has_none() {
  file=$1
  shift
  for needle in "$@"; do
    if grep -Fq -- "$needle" "$ROOT/$file"; then return 1; fi
  done
}

count_is() { file=$1; needle=$2; want=$3; [ "$(grep -cF -- "$needle" "$ROOT/$file")" -eq "$want" ]; }

in_order() {
  file=$1
  shift
  prev=0
  for needle in "$@"; do
    line=$(grep -nF -- "$needle" "$ROOT/$file" | awk -F: -v p="$prev" '$1 > p { print $1; exit }')
    [ -n "$line" ] && [ "$line" -gt "$prev" ] || return 1
    prev=$line
  done
}

truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }

# grill-me: structured form every round, first-grill model question, cleanup consent.
truth "grill-me requires the structured question form every round" has_all skills/grill-me/SKILL.md 'structured question form' 'every round'
truth "grill-me names the omp ask tool for its structured form" has_all skills/grill-me/SKILL.md 'in omp, call the `ask` tool' 'one `<form>` per round'
truth "grill-me forbids mixing the numbered block with a structured form" has_all skills/grill-me/SKILL.md 'Never print the numbered block alongside it'
truth "grill-me first grill asks the model roles" has_all skills/grill-me/SKILL.md "first round of a feature's first grill" 'Q1 for models'
for role in implementer test-author reviewer-a reviewer-b; do
  truth "grill-me asks model for $role" grep -Fq -- "$role" "$GRILL"
done
truth "grill-me records Models in Decided" has_all skills/grill-me/SKILL.md 'Models: implementer -> <model> (<family>)'
truth "grill-me records Cleanup consent in Decided" has_all skills/grill-me/SKILL.md 'Cleanup: preauthorized'
truth "grill-me re-grills reuse the recorded models" has_all skills/grill-me/SKILL.md 'task re-grills reuse'

# split-build: two fresh sessions only; host subagents are concurrent-task only.
truth "split-build forbids sequential host subagents" has_all skills/split-build/SKILL.md 'subagents only for concurrent' 'never for 1-1 tasks' 'two separate fresh sessions'
truth "split-build keeps the one-family refusal fallback" has_all skills/split-build/SKILL.md 'only one model family'

# loop: subagents only for concurrent independent tasks; single task stays in the main thread.
truth "loop uses subagents only for concurrent independent tasks" has_all skills/loop/SKILL.md 'subagents only for concurrent' 'never for 1-1 tasks'
truth "loop does not default split-build per task" has_none skills/loop/SKILL.md 'every behavior-changing task' 'run `split-build` through the host'
truth "loop builds a single task test-first in the main thread" has_all skills/loop/SKILL.md 'single task' 'main thread' 'test-first'
truth "loop drops the non-trivial split gate" has_none skills/loop/SKILL.md 'When the task is non-trivial, run'
truth "loop prints resolution and fallback reason" has_all skills/loop/SKILL.md 'Print' 'reason' 'serial'
truth "loop keeps swarm only for independent tasks" has_all skills/loop/SKILL.md 'independent tasks'
truth "loop output has full Evidence block" has_all skills/loop/SKILL.md '## Evidence' 'raw output' 'artifact path' 'review panel'
truth "loop does not gate every commit on Evidence" has_none skills/loop/SKILL.md 'before every commit' 'per-task commit included'
truth "loop closeout: evidence, then PR body from spec, then cleanup before final commit" in_order skills/loop/SKILL.md '## Evidence' 'PR body' 'local spec' 'before the final commit'
truth "loop deletes spec after PR creation only when the body needs spec content" has_all skills/loop/SKILL.md 'after PR creation' 'needs spec content'
truth "loop has one explicit good gate" count_is skills/loop/SKILL.md 'explicit `good`' 1
truth "loop final report carries every task's evidence inline" has_all skills/loop/SKILL.md 'every task' 'inline' 'not only in commits' 'raw output'
truth "loop waits for explicit good before PR" has_all skills/loop/SKILL.md 'explicit `good`'
truth "loop defaults low budget for single-file/typo tasks" has_all skills/loop/SKILL.md 'Default `low` for a single-file/typo'
truth "loop records cleanup consent and local-only docs" has_all skills/loop/SKILL.md 'Cleanup: preauthorized' 'local-only' 'untracked'
truth "loop keeps evidence as the PR-proof exception" has_all skills/loop/SKILL.md 'docs/evidence/<slug>/' 'PR-proof exception'
truth "loop removes worktrees, merged branches and evidence post-merge" has_all skills/loop/SKILL.md 'post-merge' 'merged branches'
truth "loop keeps context lean via note and subagents" has_all skills/loop/SKILL.md 'context note' 'few-line' 'raw output in the worker'
truth "loop reads references on demand" has_all skills/loop/SKILL.md 'on demand'
truth "loop points at the interactive session transcript and child-agent logs" has_all skills/loop/SKILL.md 'interactive omp session' '~/.omp/agent/sessions/<project>/' 'child-agent logs'
truth "loop sends every ready wave task to a worker" has_all skills/loop/SKILL.md 'every ready task' 'worker'
truth "loop batches review fixes with one ACCEPT" has_all skills/loop/SKILL.md 'one batch' 'one `ACCEPT:`'
truth "loop refreshes the context note at task boundaries" has_all skills/loop/SKILL.md 'task boundary' 'context note'
truth "loop records the reviewer count from the panel" has_all skills/loop/SKILL.md 'reviewer count is the `panel` size'
truth "dispatch documents interactive transcripts and the refresh rule" has_all docs/dispatch.md 'interactive sessions write `message`' 'stale copy is not authority' 'One-family split-build cause'

# pr.md: cleanup consent persisted in the PR body and evidence exception rule.
truth "pr.md records cleanup consent" has_all skills/loop/references/pr.md 'Cleanup: preauthorized'
truth "pr.md keeps evidence committed until post-merge" has_all skills/loop/references/pr.md 'committed exception' 'post-merge cleanup'
truth "pr.md does not gate every commit on Evidence" has_none skills/loop/references/pr.md 'before every commit'
truth "pr.md composes the PR body and says when spec deletion waits" has_all skills/loop/references/pr.md 'PR body' 'needs spec content' 'after PR creation'

# Docs and contracts.
truth "docs/specs README describes local-only loop docs and evidence exception" has_all docs/specs/README.md 'untracked' 'docs/evidence/<slug>/' 'local'
truth "docs/specs README does not gate every commit on Evidence" has_none docs/specs/README.md 'before every commit'
truth "CONTEXT defines first grill, local workflow docs and evidence exception" has_all docs/CONTEXT.md 'first grill' 'local workflow docs' 'evidence exception'
truth "CONTEXT does not gate every commit on Evidence" has_none docs/CONTEXT.md 'before every commit'
truth "AGENTS carries local workflow state and evidence exception" has_all AGENTS.md 'local' 'docs/evidence/<slug>/'
truth "AGENTS does not gate every commit on Evidence" has_none AGENTS.md 'before every commit'
truth "rules does not gate every commit on Evidence" has_none rules/global.md 'before every commit'
truth "rules restrict subagents to concurrent tasks" has_all rules/global.md 'subagents only for concurrent'
truth "decisions record the cleanup, model and context choices" has_all docs/decisions.md 'first-grill consent' 'first-grill model-role question' 'notes-backed context'
truth "decisions record the subagent concurrency rule" grep -Fq 'subagents only for concurrent' "$DECISIONS"
truth "extras README says global config enables notes for plain omp" has_all extras/README.md 'experimentalContextManagement' 'global config'
truth "models.md snapshot lists live roles" has_all models.md '| review |' '| learn |' '| commit |'
truth "models.md mentions host aliases" has_all models.md 'cheap' 'tiny' 'judge'
truth "models.md sets budget defaults: low single-file/typo, standard multi-file, high one-way" has_all models.md 'single-file/typo' 'low' 'multi-file' 'one-way'
truth "context overlay compacts at 50%" has_all extras/omp/profiles/context.yml 'experimentalContextManagement: true' 'thresholdPercent: 50'
truth "rules stay at 20 lines or fewer and name context note" sh -c "test \$(wc -l < '$RULES') -le 20 && grep -Fq 'context note' '$RULES'"
truth "verify.sh runs the loop trust test" has_all verify.sh 'tests/loop-trust-test.sh'

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
