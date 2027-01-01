#!/bin/sh
# Change-safety gates: the tdd characterization reference, the code-review
# blast radius and code-slop checks, the deslop decision, and the
# t7-characterize eval case end to end with a scripted agent.
# usage: sh dev/tests/change-safety-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
TDD="$ROOT/skills/tdd"
REVIEW="$ROOT/skills/code-review"
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}

pass=0
fail=0

ok()   { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

has() { # file, literal string, label
  if grep -qF -- "$2" "$1"; then
    ok "$3"
  else
    bad "$3 (missing '$2' in ${1#"$ROOT"/})"
  fi
}

hasnt() { # file, literal string, label
  if grep -qF -- "$2" "$1"; then
    bad "$3 (found '$2' in ${1#"$ROOT"/})"
  else
    ok "$3"
  fi
}

CHAR="$TDD/references/characterize.md"
if [ -f "$CHAR" ]; then
  ok "tdd reference exists: references/characterize.md"
  has "$CHAR" "in its own commit" "characterize: test lands in its own commit"
  has "$CHAR" "before the behavior" "characterize: commit order is stated"
  has "$CHAR" "Mock at a system boundary only" "characterize: boundary-only mocking"
  has "$CHAR" "Never mock the module under test" "characterize: no mock of the subject"
  has "$CHAR" "mocking.md" "characterize: links the mocking reference"
  has "$CHAR" "signature" "characterize: settles the type signature"
  has "$CHAR" "module shape" "characterize: settles the module shape"
  has "$CHAR" "before writing the implementation" "characterize: shape precedes code"
else
  bad "tdd reference exists: references/characterize.md"
fi

for name in tests.md mocking.md; do
  if [ -f "$TDD/references/$name" ]; then
    ok "tdd reference moved: references/$name"
  else
    bad "tdd reference moved: references/$name"
  fi
  if [ -f "$TDD/$name" ]; then
    bad "tdd reference moved out of the root: $name"
  else
    ok "tdd reference moved out of the root: $name"
  fi
  has "$TDD/SKILL.md" "references/$name" "tdd SKILL links references/$name"
done

has "$TDD/SKILL.md" "references/characterize.md" "tdd SKILL links characterize.md"

CR="$REVIEW/SKILL.md"
if [ -f "$ROOT/skills/interrogate/references/blast-radius.md" ]; then
  ok "blast-radius reference is present to link"
else
  bad "blast-radius reference is present to link"
fi
has "$CR" "../interrogate/references/blast-radius.md" "code-review links the blast-radius reference"
has "$CR" "If that file is absent" "code-review states the inline fallback"
has "$CR" "outside the diff" "code-review asks what breaks outside the diff"
has "$CR" "one fact that makes the change safe" "code-review asks for the safety fact"

QB="$REVIEW/references/quality-bar.md"
has "$QB" "## Code slop" "quality bar has a code-slop check"
for item in "Dead or unused code" "Commented-out blocks" "Duplicated helpers" "Speculative abstraction" "Narrating comments"; do
  has "$QB" "$item" "code slop covers: $item"
done

has "$ROOT/docs/decisions.md" "deslop" "decisions records the deslop evaluation"
has "$ROOT/docs/decisions.md" "no deslop directory" "decisions records why no skill was added"

if "$PYTHON" - "$ROOT/dev/eval/cases.jsonl" <<'PY'
import json
import sys

path = sys.argv[1]
with open(path, encoding="utf-8") as handle:
    cases = [json.loads(line) for line in handle if line.strip()]
case = next((item for item in cases if item.get("id") == "t7-characterize"), None)
assert case is not None, "no t7-characterize case"
assert case.get("skill") == "tdd", "skill must be tdd"
task = (case.get("prompt") or case["task"]).lower()
assert "characterization test" in task, "task must ask for a characterization test"
assert "review.md" in task, "task must ask for REVIEW.md"
assert "git log" in case["check"], "check must pin the commit order"
assert case.get("pass_if") == "exit 0", "pass_if must be exit 0"
PY
then
  ok "eval case t7-characterize is wired"
else
  bad "eval case t7-characterize is wired"
fi

AGENT_PY="$ROOT/dev/eval/fake-agent.py"
if command -v cygpath >/dev/null 2>&1; then AGENT_PY=$(cygpath -m "$AGENT_PY"); fi
if AGENT_CMD="$PYTHON $AGENT_PY" sh "$ROOT/dev/eval/run.sh" --case t7-characterize >/dev/null 2>&1; then
  ok "t7-characterize passes with the scripted agent"
else
  bad "t7-characterize fails with the scripted agent"
fi
if AGENT_CMD=true sh "$ROOT/dev/eval/run.sh" --case t7-characterize >/dev/null 2>&1; then
  bad "t7-characterize passes with a no-op agent"
else
  ok "t7-characterize fails with a no-op agent"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
