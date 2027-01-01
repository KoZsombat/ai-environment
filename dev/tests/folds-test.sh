#!/bin/sh
# Pin the eight folded capabilities: design sketch, ticket edges, decision
# trail, resume block, verify drift, comment checklist, docs reference, retro routing.
# usage: sh dev/tests/folds-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
pass=0
fail=0
ok() { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

has() { grep -Fq -- "$2" "$ROOT/$1"; }
has_re() { grep -Eq -- "$2" "$ROOT/$1"; }

has skills/planning-and-task-breakdown/SKILL.md 'Design sketch' &&
  ok "planning names the design sketch" || bad "planning lost the design sketch"
has skills/planning-and-task-breakdown/SKILL.md 'docs/specs/<slug>.plan.md' &&
  ok "planning names the plan file" || bad "planning lost the plan file"
has skills/planning-and-task-breakdown/SKILL.md 'Depends on: task:' &&
  ok "planning documents task dependency edges" || bad "planning lost task dependency edges"
has scripts/tracker.sh 'Depends on: #' &&
  ok "tracker resolves dependency edges" || bad "tracker lost dependency resolution"

has skills/loop/SKILL.md 'decision | evidence | reversible?' &&
  ok "loop names the decision trail" || bad "loop lost the decision trail"
has skills/loop/SKILL.md '## Resume' &&
  ok "loop names the resume block" || bad "loop lost the resume block"

has_re skills/verify/SKILL.md 'map +check-feature-map' &&
  ok "verify has the feature-map report row" || bad "verify lost the feature-map row"
has skills/verify/SKILL.md 'STALE' &&
  ok "verify reports a stale map" || bad "verify lost the stale verdict"

has skills/code-review/SKILL.md 'references/comments.md' &&
  ok "code-review links the comment checklist" || bad "code-review lost the comment link"
test -f "$ROOT/skills/code-review/references/comments.md" &&
  ok "comment checklist exists" || bad "missing comment checklist"

has skills/unslop/SKILL.md 'references/technical-writing.md' &&
  ok "unslop links the docs standard" || bad "unslop lost the docs link"
test -f "$ROOT/skills/unslop/references/technical-writing.md" &&
  ok "docs standard exists" || bad "missing docs standard"

has skills/retro/SKILL.md 'Route the lesson' &&
  ok "retro routes the lesson" || bad "retro lost the routing step"

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
