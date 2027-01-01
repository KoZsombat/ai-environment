#!/bin/sh
# Review-panel policy: two families, reviewer dispatch, fallback and cost lines.
# usage: sh dev/tests/review-panel-test.sh

set -u

ROOT=${ROOT:-$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)}
MODELS="$ROOT/models.md"
CASES="$ROOT/dev/eval/cases.jsonl"
VERIFY="$ROOT/verify.sh"
CODE_REVIEW="$ROOT/skills/code-review/SKILL.md"
QUALITY_BAR="$ROOT/skills/code-review/references/quality-bar.md"
INTERROGATE="$ROOT/skills/interrogate/SKILL.md"
LOOP="$ROOT/skills/loop/SKILL.md"
SINGLE="$ROOT/dev/eval/fixture/models-single-family.md"

pass=0
fail=0

ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

row() { grep -E "^\| *$1 " "$MODELS" 2>/dev/null; }
family_of() { row "$1" | head -n 1 | awk -F'|' '{ gsub(/^ +| +$/, "", $4); print $4 }'; }

# --- models.md: one row per reviewer, explicit Family, effort, panel size 2.
if [ -f "$MODELS" ]; then
  ok "models.md exists"
else
  bad "missing models.md"
fi

for role in reviewer-a reviewer-b; do
  count=$(row "$role" | wc -l | tr -d ' ')
  if [ "$count" -eq 1 ]; then
    ok "models.md has one $role row"
  else
    bad "models.md has $count $role rows, expected 1"
  fi
done

if row reviewer-a | grep -q 'code/deepseek'; then
  ok "reviewer-a is code/deepseek"
else
  bad "reviewer-a does not name code/deepseek"
fi

if row reviewer-b | grep -q 'review/haiku'; then
  ok "reviewer-b is review/haiku"
else
  bad "reviewer-b does not name review/haiku"
fi

if grep -Eq '^\|[[:space:]]*Role[[:space:]]*\|[[:space:]]*Model[[:space:]]*\|[[:space:]]*Family[[:space:]]*\|' "$MODELS" 2>/dev/null; then
  ok "models.md panel table has a Family column"
else
  bad "models.md panel table has no Family column"
fi

for role in reviewer-a reviewer-b; do
  if row "$role" | grep -Eq '\|[[:space:]]*(high|medium|low)[[:space:]]*\|'; then
    ok "$role has an effort"
  else
    bad "$role has no effort"
  fi
done

if grep -Eqi 'default panel size[^0-9]*2' "$MODELS" 2>/dev/null; then
  ok "default panel size is 2"
else
  bad "models.md does not state a default panel size of 2"
fi

fam_a=$(family_of reviewer-a)
fam_b=$(family_of reviewer-b)
if [ -n "$fam_a" ] && [ -n "$fam_b" ] && [ "$fam_a" != "$fam_b" ]; then
  ok "reviewer families differ ($fam_a, $fam_b)"
else
  bad "reviewer families do not differ ('$fam_a', '$fam_b')"
fi

if [ -f "$SINGLE" ]; then
  single_a=$(grep -E '^\| *reviewer-a ' "$SINGLE" | head -n 1 | awk -F'|' '{ gsub(/^ +| +$/, "", $4); print $4 }')
  single_b=$(grep -E '^\| *reviewer-b ' "$SINGLE" | head -n 1 | awk -F'|' '{ gsub(/^ +| +$/, "", $4); print $4 }')
  if [ -n "$single_a" ] && [ "$single_a" = "$single_b" ]; then
    ok "one-family fixture puts both reviewers in one family"
  else
    bad "one-family fixture does not share a family ('$single_a', '$single_b')"
  fi
else
  bad "missing eval/fixture/models-single-family.md"
fi

# --- eval cases: both panel cases exist, fallback case uses the one-family fixture.
if grep -q '"id": *"t4-panel"' "$CASES" 2>/dev/null; then
  ok "eval/cases.jsonl has t4-panel"
else
  bad "eval/cases.jsonl has no t4-panel"
fi

if grep -q '"id": *"t4-fallback"' "$CASES" 2>/dev/null; then
  ok "eval/cases.jsonl has t4-fallback"
else
  bad "eval/cases.jsonl has no t4-fallback"
fi

if grep '"id": *"t4-fallback"' "$CASES" 2>/dev/null | grep -q 'models-single-family'; then
  ok "t4-fallback uses the one-family fixture"
else
  bad "t4-fallback does not use models-single-family.md"
fi

# --- each review skill dispatches the panel, discloses fallbacks and reports cost.
for file in "$CODE_REVIEW" "$INTERROGATE"; do
  name=$(basename "$(dirname "$file")")
  while IFS= read -r needle; do
    if grep -qF "$needle" "$file" 2>/dev/null; then
      ok "$name names: $needle"
    else
      bad "$name does not name: $needle"
    fi
  done <<'NEEDLES'
reviewer-a
reviewer-b
reviewer -> model (family)
panel 2 reviewers, 1 family
prints `unknown`
is not a family
no spec available
input tokens
wall time
panel total
NEEDLES
done

# --- loop owns the spec log and appends the panel block there.
if grep -qF '## Review panel' "$LOOP" 2>/dev/null; then
  ok "loop names the ## Review panel block"
else
  bad "loop does not name the ## Review panel block"
fi

if grep -qF 'docs/specs/<slug>.log.md' "$LOOP" 2>/dev/null; then
  ok "loop names the spec log path"
else
  bad "loop does not name docs/specs/<slug>.log.md"
fi

# --- code-review carries the senior finding bar on both surfaces.
for term in 'failure path' 'severity' 'file:line' 'proving check'; do
  if grep -qiF "$term" "$CODE_REVIEW" 2>/dev/null && grep -qiF "$term" "$QUALITY_BAR" 2>/dev/null; then
    ok "code-review finding bar names: $term"
  else
    bad "code-review finding bar missing: $term"
  fi
done
if grep -qF 'without a failure path' "$CODE_REVIEW" 2>/dev/null && grep -qiE 'downgrad|dropped' "$CODE_REVIEW" 2>/dev/null; then
  ok "code-review downgrades or drops findings without a failure path"
else
  bad "code-review does not downgrade or drop findings without a failure path"
fi

# --- code-review links the bounded review loop after fixes.
REVIEW_LOOP="$ROOT/skills/code-review/references/review-loop.md"
if [ -f "$REVIEW_LOOP" ] && grep -qF 'review-loop.md' "$CODE_REVIEW" 2>/dev/null; then
  ok "code-review links the review loop reference"
else
  bad "code-review does not link review-loop.md"
fi
for needle in 'Default: 2 rounds' 'VERDICT: APPROVE or CHANGES' 'Round 2+' 'scope'; do
  if grep -qF "$needle" "$REVIEW_LOOP" 2>/dev/null; then
    ok "review-loop names: $needle"
  else
    bad "review-loop missing: $needle"
  fi
done

# --- verify.sh runs this check.
if grep -qF 'tests/review-panel-test.sh' "$VERIFY" 2>/dev/null; then
  ok "verify.sh runs tests/review-panel-test.sh"
else
  bad "verify.sh does not run tests/review-panel-test.sh"
fi

# --- this check must fail on a mutated copy.
# REVIEW_PANEL_MUTATE=0 stops the child run from mutating again.
if [ "${REVIEW_PANEL_MUTATE:-1}" = 1 ]; then
  tmp=$(mktemp -d "${TMPDIR:-/tmp}/review-panel.XXXXXX")
  trap 'rm -rf "$tmp"' EXIT INT TERM

  copy() {
    rm -rf "$tmp/skills" "$tmp/dev"
    mkdir -p "$tmp/skills" "$tmp/dev/eval"
    cp "$ROOT/models.md" "$tmp/models.md"
    cp "$ROOT/verify.sh" "$tmp/verify.sh"
    cp "$ROOT/dev/eval/cases.jsonl" "$tmp/dev/eval/cases.jsonl"
    cp -R "$ROOT/skills/code-review" "$tmp/skills/code-review"
    cp -R "$ROOT/skills/interrogate" "$tmp/skills/interrogate"
    cp -R "$ROOT/skills/loop" "$tmp/skills/loop"
  }

  run_mutant() {
    ROOT="$tmp" REVIEW_PANEL_MUTATE=0 sh "$0" >/dev/null 2>&1
  }

  copy
  grep -v 'panel 2 reviewers, 1 family' "$tmp/skills/code-review/SKILL.md" >"$tmp/mutant" &&
    mv "$tmp/mutant" "$tmp/skills/code-review/SKILL.md"
  if run_mutant; then
    bad "check passes with the fallback sentence removed"
  else
    ok "check fails with the fallback sentence removed"
  fi

  copy
  sed 's/^| reviewer-b | `review\/haiku` | Anthropic |/| reviewer-b | `review\/haiku` | DeepSeek |/' "$tmp/models.md" >"$tmp/mutant" &&
    mv "$tmp/mutant" "$tmp/models.md"
  if run_mutant; then
    bad "check passes with both families set to one value"
  else
    ok "check fails with both families set to one value"
  fi

  copy
  grep -vi 'Finding bar' "$tmp/skills/code-review/SKILL.md" >"$tmp/mutant" &&
    mv "$tmp/mutant" "$tmp/skills/code-review/SKILL.md"
  grep -vi 'proving check' "$tmp/skills/code-review/SKILL.md" >"$tmp/mutant" &&
    mv "$tmp/mutant" "$tmp/skills/code-review/SKILL.md"
  if run_mutant; then
    bad "check passes with the finding bar removed"
  else
    ok "check fails with the finding bar removed"
  fi
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
