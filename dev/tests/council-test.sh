#!/bin/sh
# Council skill: persona lenses, evidence bar, debate, output sections and loop end placement.
# usage: sh dev/tests/council-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
COUNCIL="$ROOT/skills/council/SKILL.md"
LOOP="$ROOT/skills/loop/SKILL.md"
ROUTER="$ROOT/skills/router/SKILL.md"
README="$ROOT/README.md"
VERIFY="$ROOT/verify.sh"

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

# council skill exists with source line, budget and name match.
if [ -f "$COUNCIL" ]; then
  ok "council skill exists"
else
  bad "missing skills/council/SKILL.md"
  printf '\n%s passed, %s failed\n' "$pass" "$fail"
  exit 1
fi

truth "council name matches the directory" sh -c "test \"\$(sed -n 's/^name: *//p' '$COUNCIL' | head -n 1)\" = council"
desc=$(sed -n 's/^description: *//p' "$COUNCIL" | head -n 1)
words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
truth "council description is within 35 words ($words)" test "$words" -le 35
body_start=$(awk 'BEGIN { n = 0 } /^---$/ { n++; if (n == 2) { print NR + 1; exit } }' "$COUNCIL")
body_lines=$(awk -v s="$body_start" 'NR >= s' "$COUNCIL" | wc -l | tr -d ' ')
truth "council body is within 150 lines ($body_lines)" test "$body_lines" -le 150
truth "council has the original source line" grep -Fq -- '> Original to this repo.' "$COUNCIL"

# Related line: every named skill carries a fallback, none are hidden in the body.
truth "council Related fallback for code-review" grep -Eq '^Related:.*`code-review` \(fallback: [^)]+\)' "$COUNCIL"
truth "council Related fallback for debate" grep -Eq '^Related:.*`debate` \(fallback: [^)]+\)' "$COUNCIL"
truth "council Related fallback for verify" grep -Eq '^Related:.*`verify` \(fallback: [^)]+\)' "$COUNCIL"
truth "council does not name a marketing skill outside Related" has_none skills/council/SKILL.md '`marketing-council`'

# Two checkpoints and project-scale discipline.
truth "council defines pre-spec and post-implementation modes" has_all skills/council/SKILL.md '`pre-spec`' '`post-implementation`' '## Mode'
truth "council pre-spec runs after the draft spec before approval" has_all skills/council/SKILL.md 'after the draft spec exists' 'before the user approves it'
truth "council post-implementation runs after verification" has_all skills/council/SKILL.md 'after verification passes' 'before the proof report'
truth "council skips single-file or typo changes unless asked" has_all skills/council/SKILL.md 'skip a single-file or typo change' 'unless the user asks'
truth "council keeps critique at project scale" has_all skills/council/SKILL.md 'Project scale sets the bar' 'need resolving now' 'drop speculative hardening' 'never invent problems' 'No findings is valid'
truth "council pre-spec cannot write or approve the spec" has_all skills/council/SKILL.md 'does not write, approve or gate the spec'

# Personas: distinct conflicting lenses and a dissenter.
truth "council seats 3-5 distinct critics" has_all skills/council/SKILL.md 'Seat 3-5' 'distinct lens'
for persona in 'First-time user' 'Maintainer/operator' 'Accessibility critic' 'Security reviewer' 'Cost/performance critic'; do
  truth "council persona: $persona" grep -Fq -- "$persona" "$COUNCIL"
done
truth "council seats at least one dissenter" has_all skills/council/SKILL.md 'Seat at least one dissenter' 'strongest case against' 'never a strawman'
truth "council labels the critique simulated" has_all skills/council/SKILL.md 'simulation' 'label the panel `simulated`'
truth "council forbids fake people and quotes" has_all skills/council/SKILL.md 'never present a persona as a real person' 'never fabricate a quote or an endorsement'

# Evidence bar: observable proof, claim tags and falsifiers.
truth "council requires observable evidence per finding" has_all skills/council/SKILL.md 'Every finding needs observable evidence' 'draft spec line' 'existing repo fact' 'file:line' 'exit code' 'measured number'
truth "council uses the three claim tags" has_all skills/council/SKILL.md '[FACT]' '[INFERENCE]' '[OPINION]'
truth "council requires a bottom line and falsifier" has_all skills/council/SKILL.md 'End every take with a bottom line and a falsifier' 'wrong if ___'
truth "council refuses invented evidence and marks unchecked gaps" has_all skills/council/SKILL.md 'No evidence, no finding' 'I did not check' 'invented output'

# Output: artifact and question, critics, takes, disagreement map, challenge round, synthesis.
truth "council output has every required section" has_all skills/council/SKILL.md '## Mode' '## Artifact and question' '## Seated critics' '## Takes' '## Disagreement map' '## Challenge round' '## Chair synthesis' '## Unverified'
truth "council synthesis carries next steps" has_all skills/council/SKILL.md 'ordered next steps' 'owner and check'
truth "council invites the user to challenge and debates" has_all skills/council/SKILL.md 'Challenge and debate' 'invite the user to challenge' 'Concede only when new evidence' 'Never fake agreement' 'Update the disagreement map'

# Boundaries: separate from copy review and cannot bypass gates.
truth "council stays out of marketing copy review" has_all skills/council/SKILL.md 'Marketing copy review is a different job' 'does not rewrite or endorse copy'
truth "council cannot bypass review, verification or one-way changes" has_all skills/council/SKILL.md 'does not edit code' 'bypass review or verification' 'one-way change' 'new approval gate'
truth "council forbids network and fabricated endorsements" has_all skills/council/SKILL.md 'No network calls' 'no external profiles' 'no fabricated endorsements'

# Loop: council runs after verify and before the proof report and the single good gate.
truth "loop places council after verify" in_order skills/loop/SKILL.md '## 6. Verify' '## 7. Council' 'Show the full proof report'
truth "loop runs council after verify passes before the proof report" has_all skills/loop/SKILL.md 'After `verify` passes' 'before the proof report' 'run `council`' 'post-implementation'
truth "loop runs council on the draft spec before approval" in_order skills/loop/SKILL.md '## 2. Spec' 'run `council` in `pre-spec` mode' 'Immediately before showing the spec for approval'
truth "loop limits council to non-trivial or multi-file changes" has_all skills/loop/SKILL.md 'non-trivial or multi-file' 'skip a single-file or typo change'
truth "loop council keeps dissenter, challenge round and chair synthesis" has_all skills/loop/SKILL.md 'at least one dissenter' 'disagreement map and challenge round' 'chair synthesis'
truth "loop council cannot override review or verification" has_all skills/loop/SKILL.md 'cannot override review or verification' 'approve a one-way change'
truth "loop keeps one explicit good gate" count_is skills/loop/SKILL.md 'explicit `good`' 1
truth "loop keeps the existing loop-trust assertions" sh "$ROOT/dev/tests/loop-trust-test.sh"

# README and router rows.
truth "README lists council in the skills index" grep -Fq '`council`' "$README"
truth "README flow places council after draft spec and after verify" in_order README.md 'C[docs/specs/slug.md]' 'D[council pre-spec]' 'E{you approve?}' 'F[planning-and-task-breakdown]' 'I[verify]' 'J[council post]' 'K[done + PR]'
truth "README names council in the review group" grep -Fq -- '`interrogate`, `debate`, `council`, `verify`' "$README"
truth "router maps a multi-persona critique of draft or artifact to council" grep -Fq -- '| A draft spec or finished artifact needs a multi-persona critique and debate with the user | `council` |' "$ROUTER"

# Gate wiring.
truth "verify.sh runs the council test" grep -Fq -- 'tests/council-test.sh' "$VERIFY"

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
