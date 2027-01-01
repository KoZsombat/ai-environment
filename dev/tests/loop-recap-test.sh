#!/bin/sh
# Loop recap: the short in-your-own-words summary is mandatory immediately before
# the spec approval gate, while the full spec and its one ACCEPT line stay.
# usage: sh dev/tests/loop-recap-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
GRILL="$ROOT/skills/grill-me/SKILL.md"

pass=0
fail=0

ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }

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

# Every needle must appear on the same line as the anchor.
line_has_all() {
  file=$1
  anchor=$2
  shift 2
  line=$(grep -F -- "$anchor" "$ROOT/$file" | head -n 1)
  [ -n "$line" ] || return 1
  for needle in "$@"; do
    case "$line" in *"$needle"*) ;; *) return 1 ;; esac
  done
}

# First occurrence byte offsets must strictly increase through the file.
file_order() {
  file=$1
  shift
  prev=-1
  for needle in "$@"; do
    off=$(grep -boF -- "$needle" "$ROOT/$file" | head -n 1 | cut -d: -f1)
    [ -n "$off" ] && [ "$off" -gt "$prev" ] || return 1
    prev=$off
  done
}

count_is() { file=$1; needle=$2; want=$3; [ "$(grep -cF -- "$needle" "$ROOT/$file")" -eq "$want" ]; }

# loop: mandatory summary immediately before the spec approval gate.
truth "loop requires the short summary immediately before the spec" line_has_all skills/loop/SKILL.md 'short summary' 'Immediately before showing the spec for approval'
truth "loop summary is at most eight lines with the four facts" line_has_all skills/loop/SKILL.md 'short summary' 'at most eight lines' 'who it is for' 'what changes' 'what stays the same' 'what done looks like'
truth "loop links the summary step to the in-your-own-words fallback" line_has_all skills/loop/SKILL.md 'short summary' 'in-your-own-words' 'fallback: write the summary yourself'
truth "loop shows summary, spec path, ACCEPT then full spec" file_order skills/loop/SKILL.md 'short summary' 'spec path' 'its one `ACCEPT:` command' 'full spec'
truth "loop summary never replaces the spec" line_has_all skills/loop/SKILL.md 'short summary' 'never replaces the spec'
truth "loop keeps the required full-spec sections and one ACCEPT" has_all skills/loop/SKILL.md '## 2. Spec' 'Required: one-sentence problem, observable outcome, non-goals, constraints, tasks, and one `ACCEPT:` command' 'No acceptance check, no build.'
truth "loop keeps one explicit spec approval gate before ready" line_has_all skills/loop/SKILL.md 'Wait for explicit approval' 'Set `Status: ready` only then'
truth "loop has one explicit approval gate" count_is skills/loop/SKILL.md 'Wait for explicit approval' 1
truth "loop keeps the step 1 restatement before grilling" has_all skills/loop/SKILL.md '## 1. Restate and clarify' 'run `in-your-own-words`' 'one short paragraph'

# grill-me: same summary immediately before the spec, draft-to-ready approval kept.
truth "grill-me requires the short summary immediately before the spec" line_has_all skills/grill-me/SKILL.md 'short summary' 'Immediately before showing the spec for approval'
truth "grill-me summary is at most eight lines with the four facts" line_has_all skills/grill-me/SKILL.md 'short summary' 'at most eight lines' 'who it is for' 'what changes' 'what stays the same' 'what done looks like'
truth "grill-me shows summary, spec path, ACCEPT then full spec" file_order skills/grill-me/SKILL.md 'short summary' 'spec path' 'its one `ACCEPT:` command' 'full spec'
truth "grill-me summary never replaces the spec" line_has_all skills/grill-me/SKILL.md 'short summary' 'never replaces the spec'
truth "grill-me summary step points at the Related helper" line_has_all skills/grill-me/SKILL.md 'short summary' 'the Related helper'
truth "grill-me links the in-your-own-words fallback" grep -Fq -- 'Related: `in-your-own-words` (fallback: write the short summary yourself)' "$GRILL"
truth "grill-me keeps the full spec template and ACCEPT rule" has_all skills/grill-me/SKILL.md '## Change brief' '## Problem' '## Outcome' '## Non-goals' '## Constraints' '## Tasks' '## Verify' 'ACCEPT: <one shell command that exits 0 when the outcome is true>' 'One `ACCEPT:` line at column 0.'
truth "grill-me keeps draft-to-ready approval for the spec itself" has_all skills/grill-me/SKILL.md 'start every spec as `Status: draft` and set `Status: ready` only after I approve the spec itself, not the brief'
truth "grill-me waits for explicit spec approval before ready" line_has_all skills/grill-me/SKILL.md 'explicit approval of the spec' 'then set `Status: ready`'
truth "grill-me has one spec approval gate" count_is skills/grill-me/SKILL.md 'approve the spec itself' 1
truth "grill-me has no summary instead of the spec" has_none skills/grill-me/SKILL.md 'summary instead of' 'instead of the spec'
truth "loop has no summary instead of the spec" has_none skills/loop/SKILL.md 'summary instead of' 'instead of the spec'

# verify.sh wires the feature test into the gate.
truth "verify.sh runs the loop recap test" grep -Fq -- 'tests/loop-recap-test.sh' "$ROOT/verify.sh"
truth "verify.sh runs the loop recap test once" count_is verify.sh 'tests/loop-recap-test.sh' 1

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
