#!/bin/sh
# Deterministic checks for T12: the golden starter, bootstrap, exemplars, the context map.
# usage: sh dev/tests/t12-test.sh [--case template|bootstrap|exemplars|context-map]...

set -u

# A pre-commit hook exports GIT_DIR and GIT_INDEX_FILE, and the fixtures below
# create their own repos. Inheriting them would stage into the caller's index.
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR GIT_NAMESPACE GIT_PREFIX

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
TEMPLATE="$ROOT/templates/starter"
INIT="$ROOT/templates/init.sh"
SKILL="$ROOT/skills/bootstrap/SKILL.md"
README="$ROOT/README.md"
NOTICE="$ROOT/NOTICE.md"

pass=0
fail=0

ok()   { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }
falsy() { label=$1; shift; if "$@" >/dev/null 2>&1; then bad "$label"; else ok "$label"; fi; }
gitq() { git -c user.name=eval -c user.email=eval@example.invalid "$@"; }

truth "repo ignores env files but not env example" sh -c "cd '$ROOT' && git check-ignore -q .env && git check-ignore -q .env.local && ! git check-ignore -q .env.example"

case_template() {
  tmp=$(mktemp -d)
  target="$tmp/probe"

  truth "init.sh copies the starter into an empty directory" sh "$INIT" "$target"
  for f in AGENTS.md README.md .gitignore .editorconfig verify.sh \
    docs/CONTEXT.md docs/decisions.md docs/EXEMPLARS.md docs/specs/README.md \
    docs/security.md docs/CONSTRAINTS.md docs/feature-map.md docs/mistakes.md docs/program.md \
    scripts/check-exemplars.sh scripts/check-feature-map.sh scripts/check-mistakes.sh \
    scripts/context-for.sh scripts/manual-steps.sh scripts/program-check.sh \
    tests/exemplars-test.sh tests/workplace-test.sh .github/workflows/verify.yml; do
    truth "starter has $f" test -f "$target/$f"
  done

  truth "the directory name becomes the project name" grep -q '^# probe' "$target/AGENTS.md"
  falsy "no placeholder survives the copy" grep -rq '__PROJECT__' "$target"
  truth "the starter declares an autonomy level" grep -Eq '^autonomy: L[0-4]$' "$target/AGENTS.md"
  truth "the security policy states the ladder" grep -q 'L4 merge' "$target/docs/security.md"

  gi=$(mktemp -d)
  cp "$ROOT/templates/starter/.gitignore" "$gi/.gitignore"
  git -C "$gi" init -q
  touch "$gi/.env" "$gi/.env.example" "$gi/.env.local"
  truth "starter ignores env files but not env example" sh -c "cd '$gi' && git check-ignore -q .env && git check-ignore -q .env.local && ! git check-ignore -q .env.example"
  rm -rf "$gi"

  ( cd "$target" && gitq init -q && gitq add -A && gitq commit -qm "chore: bootstrap probe" ) >/dev/null 2>&1
  if ( cd "$target" && sh verify.sh ) >/dev/null 2>&1; then
    ok "the first commit passes its own gate"
  else
    bad "the first commit passes its own gate"
  fi

  # The autonomy line is read, not prose.
  sed 's/^autonomy: L1$/autonomy: L9/' "$target/AGENTS.md" > "$target/AGENTS.md.tmp"
  mv "$target/AGENTS.md.tmp" "$target/AGENTS.md"
  if ( cd "$target" && sh verify.sh ) >/dev/null 2>&1; then
    bad "the gate rejects an unknown autonomy level"
  else
    ok "the gate rejects an unknown autonomy level"
  fi
  sed 's/^autonomy: L9$/autonomy: L1/' "$target/AGENTS.md" > "$target/AGENTS.md.tmp"
  mv "$target/AGENTS.md.tmp" "$target/AGENTS.md"

  # A gate that cannot fail is decoration.
  rm -f "$target/docs/EXEMPLARS.md"
  if ( cd "$target" && sh verify.sh ) >/dev/null 2>&1; then
    bad "the gate fails when a memory file is removed"
  else
    ok "the gate fails when a memory file is removed"
  fi

  falsy "a second copy into a non-empty directory is refused" sh "$INIT" "$target" again
  rm -rf "$tmp"
}

case_bootstrap() {
  truth "skills/bootstrap/SKILL.md exists" test -f "$SKILL"
  [ -f "$SKILL" ] || return 0

  name=$(sed -n 's/^name: *//p' "$SKILL" | head -n 1)
  [ "$name" = bootstrap ] && ok "the skill name matches its directory" || bad "the skill name matches its directory"

  desc=$(sed -n 's/^description: *//p' "$SKILL" | head -n 1)
  words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
  [ "$words" -le 35 ] && ok "the description is $words words" || bad "the description is $words words (max 35)"

  start=$(awk 'BEGIN { n = 0 } /^---$/ { n++; if (n == 2) { print NR + 1; exit } }' "$SKILL")
  lines=$(awk -v s="$start" 'NR >= s' "$SKILL" | wc -l | tr -d ' ')
  [ "$lines" -le 150 ] && ok "the body is $lines lines" || bad "the body is $lines lines (max 150)"

  truth "the skill is marked original" grep -q '^> Original to this repo' "$SKILL"
  truth "the README lists bootstrap" grep -qF '`bootstrap`' "$README"
  truth "NOTICE lists bootstrap as original" grep -q '^- `bootstrap`' "$NOTICE"
  truth "the skill has a Related line with a fallback" grep -Eq '^Related:.*\(fallback: ' "$SKILL"
  truth "the skill says the manual steps are never run" grep -qi 'never run' "$SKILL"
  truth "the skill names the autonomy declaration" grep -q 'autonomy' "$SKILL"

  tmp=$(mktemp -d)
  target="$tmp/app"
  sh "$INIT" "$target" app >/dev/null 2>&1
  steps="$target/scripts/manual-steps.sh"

  truth "the manual steps script is executable" test -x "$steps"
  [ "$(sed -n 2p "$steps")" = "set -eu" ] && ok "the manual steps script sets -eu" || bad "the manual steps script sets -eu"
  falsy "the manual steps script assigns no secret" grep -Eq '(^|[[:space:]])(export[[:space:]]+)?[A-Z_]*(TOKEN|SECRET|PASSWORD|PASSWD|API_KEY|ACCESS_KEY)[A-Z_]*=' "$steps"
  falsy "the manual steps script carries no private key" grep -q 'BEGIN .*PRIVATE KEY' "$steps"

  rm -rf "$tmp"
}

case_exemplars() {
  truth "the starter ships the exemplar gate" test -f "$TEMPLATE/scripts/check-exemplars.sh"
  truth "the starter instantiates its own exemplar gate" sh "$TEMPLATE/tests/exemplars-test.sh"
  truth "the header is pattern | golden file | why | verified-at" grep -q '^| pattern | golden file | why | verified-at |$' "$TEMPLATE/docs/EXEMPLARS.md"
  truth "the table carries synced-at" grep -q '^synced-at: ' "$TEMPLATE/docs/EXEMPLARS.md"
  truth "the format names promotion" grep -qi 'promote' "$TEMPLATE/docs/EXEMPLARS.md"
  truth "the format names pruning" grep -qi 'prune' "$TEMPLATE/docs/EXEMPLARS.md"

  tmp=$(mktemp -d)
  mkdir -p "$tmp/repo"
  cp -R "$TEMPLATE/." "$tmp/repo"
  map="$tmp/repo/docs/EXEMPLARS.md"

  out=$(sh "$tmp/repo/scripts/check-exemplars.sh" "$map" 2>&1)
  [ -z "$out" ] && ok "an empty table is silent" || bad "an empty table is silent: $out"

  printf '| arithmetic | golden.py | the only module that does math | - |\n' >> "$map"
  if sh "$tmp/repo/scripts/check-exemplars.sh" "$map" >/dev/null 2>&1; then
    bad "a row without a verify sha is rejected"
  else
    ok "a row without a verify sha is rejected"
  fi

  # A row against history: fresh is silent, a changed golden file warns and still exits 0.
  mkdir -p "$tmp/git/docs"
  printf 'def add(a, b):\n    return a + b\n' > "$tmp/git/golden.py"
  printf '# Exemplars\n\nsynced-at: -\n\n| pattern | golden file | why | verified-at |\n| --- | --- | --- | --- |\n| arithmetic | golden.py | the only module that does math | abcdef1 |\n' > "$tmp/git/docs/EXEMPLARS.md"
  ( cd "$tmp/git" && gitq init -q && gitq add -A && gitq commit -qm fixture ) >/dev/null 2>&1
  sha=$(git -C "$tmp/git" rev-parse --short HEAD)
  sed "s/^synced-at: .*/synced-at: $sha/" "$tmp/git/docs/EXEMPLARS.md" > "$tmp/map"
  mv "$tmp/map" "$tmp/git/docs/EXEMPLARS.md"
  ( cd "$tmp/git" && gitq commit -qam "record the sync point" ) >/dev/null 2>&1

  out=$(cd "$tmp/git" && sh "$TEMPLATE/scripts/check-exemplars.sh" docs/EXEMPLARS.md)
  [ -z "$out" ] && ok "a fresh row passes silently" || bad "a fresh row passes silently: $out"

  printf '\ndef sub(a, b):\n    return a - b\n' >> "$tmp/git/golden.py"
  ( cd "$tmp/git" && gitq commit -qam "change the golden file" ) >/dev/null 2>&1
  if out=$(cd "$tmp/git" && sh "$TEMPLATE/scripts/check-exemplars.sh" docs/EXEMPLARS.md); then
    printf '%s\n' "$out" | grep -q '^stale: golden.py' && ok "a changed golden file warns" || bad "a changed golden file warns (got '$out')"
  else
    bad "a changed golden file warns with exit 0"
  fi

  rm -rf "$tmp"
}

case_context_map() {
  truth "the starter ships the context resolver" test -f "$TEMPLATE/scripts/context-for.sh"

  tmp=$(mktemp -d)
  mkdir -p "$tmp/repo"
  cp -R "$TEMPLATE/." "$tmp/repo"
  mkdir -p "$tmp/repo/services/api/billing"
  printf '# API\n' > "$tmp/repo/services/api/CONTEXT.md"
  printf '# Billing\n' > "$tmp/repo/services/api/billing/CONTEXT.md"
  cat > "$tmp/repo/docs/CONTEXT-MAP.md" <<'MAP'
| path | context file | why |
| --- | --- | --- |
| . | docs/CONTEXT.md | repo-wide terms |
| services/api | services/api/CONTEXT.md | the API owns request shapes |
| services/api/billing | services/api/billing/CONTEXT.md | billing terms differ |
MAP

  got=$(cd "$tmp/repo" && sh scripts/context-for.sh services/api/billing/charge.py)
  [ "$got" = "services/api/billing/CONTEXT.md" ] && ok "the longest matching path wins" || bad "the longest matching path wins (got '$got')"

  got=$(cd "$tmp/repo" && sh scripts/context-for.sh services/api/routes.py)
  [ "$got" = "services/api/CONTEXT.md" ] && ok "a shorter path still matches" || bad "a shorter path still matches (got '$got')"

  got=$(cd "$tmp/repo" && sh scripts/context-for.sh README.md)
  [ "$got" = "docs/CONTEXT.md" ] && ok "an unmatched path falls back to docs/CONTEXT.md" || bad "an unmatched path falls back (got '$got')"

  rm "$tmp/repo/docs/CONTEXT-MAP.md"
  got=$(cd "$tmp/repo" && sh scripts/context-for.sh services/api/routes.py)
  [ "$got" = "docs/CONTEXT.md" ] && ok "no map means one context" || bad "no map means one context (got '$got')"

  for f in skills/grill-me/SKILL.md skills/tdd/SKILL.md skills/loop/SKILL.md; do
    truth "$f resolves the context map" grep -q 'CONTEXT-MAP' "$ROOT/$f"
    truth "$f names the exemplar it follows" grep -q 'EXEMPLARS' "$ROOT/$f"
  done

  truth "code-review reads the exemplar table" grep -q 'EXEMPLARS' "$ROOT/skills/code-review/SKILL.md"
  truth "code-review reports the deviation as a Standards finding" grep -qi 'deviation' "$ROOT/skills/code-review/SKILL.md"

  rm -rf "$tmp"
}

usage() {
  echo "usage: sh dev/tests/t12-test.sh [--case template|bootstrap|exemplars|context-map]"
}

cases=""
while [ $# -gt 0 ]; do
  case "$1" in
    --case)
      cases="$cases ${2:-}"
      shift 2
      ;;
    --case=*)
      cases="$cases ${1#--case=}"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "unknown option: $1" >&2
      usage >&2
      exit 64
      ;;
  esac
done

[ -n "$cases" ] || cases="template bootstrap exemplars context-map"

for c in $cases; do
  case "$c" in
    template) case_template ;;
    bootstrap) case_bootstrap ;;
    exemplars) case_exemplars ;;
    context-map) case_context_map ;;
    *)
      echo "unknown case: $c" >&2
      exit 64
      ;;
  esac
done

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
