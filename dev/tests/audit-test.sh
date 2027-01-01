#!/bin/sh
# Proves the audit skill: budgets, source line, four linked audits, finding bar and wiring.
# usage: sh dev/tests/audit-test.sh
set -u

ROOT=${ROOT:-$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)}
SKILL="$ROOT/skills/audit/SKILL.md"
REFS="$ROOT/skills/audit/references"
ROUTER="$ROOT/skills/router/SKILL.md"
README="$ROOT/README.md"
VERIFY="$ROOT/verify.sh"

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

if [ -f "$SKILL" ] && [ "$(sed -n 's/^name: *//p' "$SKILL" | head -n 1)" = "audit" ]; then
  ok "audit skill exists with matching name"
else
  bad "missing skills/audit/SKILL.md or name mismatch"
fi

if [ -f "$SKILL" ] && grep -q '^> Original to this repo' "$SKILL"; then
  ok "audit skill has source line"
else
  bad "audit skill missing source line"
fi

if [ -f "$SKILL" ]; then
  desc=$(sed -n 's/^description: *//p' "$SKILL" | head -n 1)
  words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
  if [ -n "$desc" ] && [ "$words" -le 35 ]; then
    ok "audit description is $words words"
  else
    bad "audit description is $words words (max 35)"
  fi

  body_start=$(awk 'BEGIN { n = 0 } /^---$/ { n++; if (n == 2) { print NR + 1; exit } }' "$SKILL")
  if [ -n "$body_start" ]; then
    body_lines=$(awk -v s="$body_start" 'NR >= s' "$SKILL" | wc -l | tr -d ' ')
    if [ "$body_lines" -le 150 ]; then
      ok "audit body is $body_lines lines"
    else
      bad "audit body is $body_lines lines (max 150)"
    fi
  else
    bad "audit skill has no closing frontmatter"
  fi
fi

# Scale calibration and general unnamed mode.
truth "audit calibrates to the project's actual scale" has_all skills/audit/SKILL.md "project's actual scale" 'Scale calibration' 'needed now'
truth "audit drops speculative and future-scale items" has_all skills/audit/SKILL.md 'Do not invent problems' 'Drop speculative hardening' 'future-scale' 'style preferences'
truth "audit accepts zero findings" has_all skills/audit/SKILL.md 'Zero findings is valid' 'Findings: none'
truth "audit names general unnamed mode and four named audits" has_all skills/audit/SKILL.md 'With no name' 'general project-scale readiness audit'
truth "audit report carries scale and needed-now fields" has_all skills/audit/SKILL.md 'needed now:' 'stage, size, risk level, constraints'

# Related clauses carry a fallback.
related_ok=1
line=$(sed -n '/^Related:/p' "$SKILL" 2>/dev/null | head -n 1)
if [ -z "$line" ]; then
  related_ok=0
else
  printf '%s\n' "$line" | sed 's/^Related:[[:space:]]*//' | awk -F',' '{
    for (i = 1; i <= NF; i++) {
      c = $i
      sub(/^[ \t]+/, "", c)
      sub(/[ \t]+$/, "", c)
      if (c !~ /^`[A-Za-z0-9_.-]+` \(fallback: [^)]+\)$/) exit 1
    }
  }' || related_ok=0
fi
if [ "$related_ok" -eq 1 ]; then
  ok "audit Related line carries fallbacks"
else
  bad "audit Related line is missing or lacks a fallback"
fi

# Every named audit reference exists, is linked and is a checklist with the bar fields.
for ref in security.md performance.md accessibility.md data-dependencies.md; do
  if [ -f "$REFS/$ref" ] && grep -qF "$ref" "$SKILL" 2>/dev/null; then
    ok "audit links reference: $ref"
  else
    bad "audit reference missing or unlinked: $ref"
  fi
  if [ -f "$REFS/$ref" ] && grep -qiE '^#{1,2} .*checklist' "$REFS/$ref"; then
    ok "$ref is a checklist"
  else
    bad "$ref has no checklist heading"
  fi
  for term in 'failure path' 'severity' 'file:line' 'proving'; do
    if grep -qiF "$term" "$REFS/$ref" 2>/dev/null; then
      ok "$ref carries: $term"
    else
      bad "$ref missing: $term"
    fi
  done
done

# The skill names all four audits and the finding bar fields.
for term in security performance accessibility data-dependencies; do
  if grep -qF "$term" "$SKILL" 2>/dev/null; then
    ok "audit names dimension: $term"
  else
    bad "audit missing dimension: $term"
  fi
done
for term in 'failure path' 'severity' 'file:line' 'proving'; do
  if grep -qiF "$term" "$SKILL" 2>/dev/null; then
    ok "audit finding bar names: $term"
  else
    bad "audit finding bar missing: $term"
  fi
done
for term in 'ranked' 'unproven' 'whole-repo'; do
  if grep -qiF "$term" "$SKILL" 2>/dev/null; then
    ok "audit report names: $term"
  else
    bad "audit report missing: $term"
  fi
done

# Router and README index the skill; verify runs this test.
if grep -Fq -- '| A repo or artifact needs an audit at its project scale, or a named security, performance, accessibility or data audit | `audit` |' "$ROUTER" 2>/dev/null; then
  ok "router maps a project-scale or named audit request to audit"
else
  bad "router does not map a project-scale or named audit request to audit"
fi
if grep -qF '`audit`' "$README" 2>/dev/null; then
  ok "README lists audit"
else
  bad "README does not list audit"
fi
if grep -qF 'tests/audit-test.sh' "$VERIFY" 2>/dev/null; then
  ok "verify.sh runs tests/audit-test.sh"
else
  bad "verify.sh does not run tests/audit-test.sh"
fi

# --- this check must fail on a mutated copy.
# AUDIT_MUTATE=0 stops the child run from mutating again.
if [ "${AUDIT_MUTATE:-1}" = 1 ]; then
  tmp=$(mktemp -d "${TMPDIR:-/tmp}/audit.XXXXXX")
  trap 'rm -rf "$tmp"' EXIT INT TERM

  copy() {
    rm -rf "$tmp/skills"
    mkdir -p "$tmp/skills"
    cp -R "$ROOT/skills/audit" "$tmp/skills/audit"
    cp -R "$ROOT/skills/router" "$tmp/skills/router"
    cp "$ROOT/README.md" "$tmp/README.md"
    cp "$ROOT/verify.sh" "$tmp/verify.sh"
  }

  run_mutant() {
    ROOT="$tmp" AUDIT_MUTATE=0 sh "$0" >/dev/null 2>&1
  }

  copy
  grep -v 'references/accessibility.md' "$tmp/skills/audit/SKILL.md" >"$tmp/mutant" &&
    mv "$tmp/mutant" "$tmp/skills/audit/SKILL.md"
  if run_mutant; then
    bad "check passes with an audit reference unlinked"
  else
    ok "check fails with an audit reference unlinked"
  fi

  copy
  grep -v 'failure path' "$tmp/skills/audit/SKILL.md" >"$tmp/mutant" &&
    mv "$tmp/mutant" "$tmp/skills/audit/SKILL.md"
  if run_mutant; then
    bad "check passes with the finding bar removed"
  else
    ok "check fails with the finding bar removed"
  fi

  copy
  grep -v 'Scale calibration' "$tmp/skills/audit/SKILL.md" >"$tmp/mutant" &&
    mv "$tmp/mutant" "$tmp/skills/audit/SKILL.md"
  if run_mutant; then
    bad "check passes with scale calibration removed"
  else
    ok "check fails with scale calibration removed"
  fi
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
