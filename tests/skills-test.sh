#!/bin/sh
# Budget, frontmatter, attribution and portability checks for the skill set.
# usage: sh tests/skills-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
SKILLS="$ROOT/skills"
RULES="$ROOT/rules/global.md"
MAX_DESC_WORDS=35
MAX_BODY_LINES=150
MAX_RULE_LINES=20
FORBIDDEN='disable-model-invocation|argument-hint|Claude Code|Codex|~/\\.|subagent_type|Skill tool|Task tool|TypeScript|React|Next\\.js|Tailwind|shadcn|pstack-models|Vue|Angular|Django|Rails|Laravel|Flask|FastAPI|SwiftUI|Jetpack Compose'

pass=0
fail=0

ok()   { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

skill_list=""
for dir in "$SKILLS"/*/; do
  [ -f "$dir/SKILL.md" ] || continue
  skill_list="$skill_list $(basename "$dir")"
done

# A backticked other-skill name in the body is a hidden prerequisite. The only
# sanctioned places are a Related: line (with a fallback), loop's composition
# steps and router's table, which are the contract. The source line is exempt.
check_mentions() {
  awk -v self="$2" -v names="$skill_list" '
    BEGIN {
      n = split(names, a, " ")
      for (i = 1; i <= n; i++) if (a[i] != "") known[a[i]] = 1
    }
    /^Related:/ { next }
    /^>/ { next }
    {
      s = $0
      while (match(s, /`[A-Za-z0-9_.-]+`/)) {
        token = substr(s, RSTART + 1, RLENGTH - 2)
        if (token in known && token != self) {
          print NR ": names " token " outside a Related line"
          exit
        }
        s = substr(s, RSTART + RLENGTH)
      }
    }
  ' "$1"
}

# A Related: clause is <skill> (fallback: <text>), comma-separated. The fallback
# states what to do when that skill is not installed.
check_related() {
  awk -v names="$skill_list" '
    BEGIN {
      n = split(names, a, " ")
      for (i = 1; i <= n; i++) if (a[i] != "") known[a[i]] = 1
    }
    /^Related:/ {
      line = $0
      sub(/^Related:[ \t]*/, "", line)
      if (line == "") { print NR ": empty Related line"; next }
      m = split(line, clauses, ",")
      for (i = 1; i <= m; i++) {
        clause = clauses[i]
        sub(/^[ \t]+/, "", clause)
        sub(/[ \t]+$/, "", clause)
        if (clause !~ /^`[A-Za-z0-9_.-]+` \(fallback: [^)]+\)$/) {
          print NR ": clause is not <skill> (fallback: <text>): " clause
          continue
        }
        token = clause
        sub(/^`/, "", token)
        sub(/`.*$/, "", token)
        if (!(token in known)) print NR ": Related names an unknown skill: " token
      }
    }
  ' "$1"
}

for dir in "$SKILLS"/*/; do
  [ -f "$dir/SKILL.md" ] || continue
  name=$(basename "$dir")
  file="$dir/SKILL.md"

  fm_name=$(sed -n 's/^name: *//p' "$file" | head -n 1)
  if [ "$fm_name" = "$name" ]; then
    ok "$name: name matches the directory"
  else
    bad "$name: name is '$fm_name', expected '$name'"
  fi

  desc=$(sed -n 's/^description: *//p' "$file" | head -n 1)
  if [ -n "$desc" ]; then
    words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
    if [ "$words" -le "$MAX_DESC_WORDS" ]; then
      ok "$name: description is $words words"
    else
      bad "$name: description is $words words (max $MAX_DESC_WORDS)"
    fi
  else
    bad "$name: missing description"
  fi

  body_start=$(awk 'BEGIN { n = 0 } /^---$/ { n++; if (n == 2) { print NR + 1; exit } }' "$file")
  if [ -n "$body_start" ]; then
    body_lines=$(awk -v s="$body_start" 'NR >= s' "$file" | wc -l | tr -d ' ')
    if [ "$body_lines" -le "$MAX_BODY_LINES" ]; then
      ok "$name: body is $body_lines lines"
    else
      bad "$name: body is $body_lines lines (max $MAX_BODY_LINES)"
    fi
  else
    bad "$name: no closing frontmatter"
  fi

  if grep -q '^> Adapted from' "$file"; then
    if grep -qE 'mattpocock|addyosmani|pstack|janestreet|blader|DietrichGebert|latent-spaces|coreyhaines31' "$file"; then
      ok "$name: adapted source is named"
    else
      bad "$name: adapted source does not name the upstream"
    fi
  elif grep -q '^> Original to this repo' "$file"; then
    ok "$name: marked original"
  else
    bad "$name: missing source line"
  fi

  hit=$(grep -nE "$FORBIDDEN" "$file" | head -n 1)
  if [ -z "$hit" ]; then
    ok "$name: no runtime or stack token"
  else
    bad "$name: forbidden token at $hit"
  fi

  if [ "$name" = "loop" ] || [ "$name" = "router" ]; then
    ok "$name: composes other skills by design"
  else
    mentions=$(check_mentions "$file" "$name")
    if [ -z "$mentions" ]; then
      ok "$name: no skill named outside Related lines"
    else
      bad "$name: $(printf '%s' "$mentions" | head -n 1)"
    fi
  fi

  related=$(check_related "$file")
  if [ -z "$related" ]; then
    ok "$name: every Related clause carries a fallback"
  else
    bad "$name: $(printf '%s' "$related" | head -n 1)"
  fi
done

# The README is the index; a skill missing from it is invisible.
for dir in "$SKILLS"/*/; do
  [ -f "$dir/SKILL.md" ] || continue
  name=$(basename "$dir")
  if grep -qF "\`$name\`" "$ROOT/README.md"; then
    ok "README lists $name"
  else
    bad "README does not list $name"
  fi
done

# Every reference must be reachable from its skill; an unlinked file is dead weight.
for f in $(find "$SKILLS" -type f ! -name SKILL.md); do
  case "$f" in
    *__pycache__*|*.pyc) continue ;;
  esac
  rel=${f#"$SKILLS"/}
  skill=${rel%%/*}
  name=$(basename "$f")
  linked=0
  if grep -qF "$name" "$SKILLS/$skill/SKILL.md"; then
    linked=1
  else
    for other in $(find "$SKILLS/$skill" -type f ! -path "$f"); do
      if grep -qF "$name" "$other"; then linked=1; break; fi
    done
  fi
  if [ "$linked" -eq 1 ]; then
    ok "reference is linked: $rel"
  else
    bad "unlinked reference: $rel"
  fi
done

# The PR body is the human proof gate; a missing section is a silent regression.
PR="$SKILLS/loop/references/pr.md"
if [ -f "$PR" ]; then
  for heading in What Why 'Could break' ACCEPT Evidence; do
    if grep -qx "## $heading" "$PR"; then
      ok "pr.md has the $heading section"
    else
      bad "pr.md is missing the $heading section"
    fi
  done
  for token in '| Artifact | Path | Shows |' 'docs/evidence/' '2 MB' 'raw.githubusercontent.com' 'Issue: #'; do
    if grep -qF -- "$token" "$PR"; then
      ok "pr.md mentions $token"
    else
      bad "pr.md does not mention $token"
    fi
  done
  if grep -qi 'stop at' "$PR"; then
    ok "pr.md stops at the PR"
  else
    bad "pr.md does not stop at the PR"
  fi
else
  bad "missing loop/references/pr.md"
fi

if [ -f "$RULES" ]; then
  rule_lines=$(wc -l < "$RULES" | tr -d ' ')
  if [ "$rule_lines" -le "$MAX_RULE_LINES" ]; then
    ok "rules/global.md is $rule_lines lines"
  else
    bad "rules/global.md is $rule_lines lines (max $MAX_RULE_LINES)"
  fi
else
  bad "missing rules/global.md"
fi

for f in NOTICE.md licenses/mattpocock-skills.txt licenses/addyosmani-agent-skills.txt licenses/pstack.txt licenses/janestreet-agent-skills.txt licenses/blader-humanizer.txt licenses/dietrichgebert-ponytail.txt licenses/latent-spaces-brag.txt licenses/coreyhaines31-marketingskills.txt; do
  if [ -f "$ROOT/$f" ]; then
    ok "attribution: $f"
  else
    bad "missing $f"
  fi
done

if [ -f "$ROOT/install.sh" ] && ! grep -q -- '--bin' "$ROOT/install.sh"; then
  ok "install.sh has no binary install"
else
  bad "install.sh still mentions --bin"
fi

for f in verify.sh eval/run.sh hooks/pre-commit rules/repo-AGENTS.md models.md docs/CONTEXT.md docs/decisions.md docs/mistakes.md docs/CONSTRAINTS.md docs/security.md docs/tracker.md scripts/prune-specs.sh scripts/tracker.sh tests/tracker-test.sh scripts/check-upstream.sh .github/workflows/verify.yml extras/omp/hooks/pre/guard.js skills/agent-lab/references/selftest.py; do
  if [ -f "$ROOT/$f" ]; then
    ok "kit: $f"
  else
    bad "missing $f"
  fi
done

# Self-test: the reference checks must catch a real violation in a copied skill,
# so a green run means the checks work rather than that they never fired.
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM

mkdir -p "$tmp/mention/verify"
cp "$SKILLS/verify/SKILL.md" "$tmp/mention/verify/SKILL.md"
printf '\nRun `tdd` first.\n' >> "$tmp/mention/verify/SKILL.md"
if [ -n "$(check_mentions "$tmp/mention/verify/SKILL.md" verify)" ]; then
  ok "self-test: a bare skill mention is caught"
else
  bad "self-test: a bare skill mention was not caught"
fi

mkdir -p "$tmp/fallback"
cp "$SKILLS/verify/SKILL.md" "$tmp/fallback/SKILL.md"
printf '\nRelated: `tdd`\n' >> "$tmp/fallback/SKILL.md"
if [ -n "$(check_related "$tmp/fallback/SKILL.md")" ]; then
  ok "self-test: a Related clause without a fallback is caught"
else
  bad "self-test: a Related clause without a fallback was not caught"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
