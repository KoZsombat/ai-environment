#!/bin/sh
# PR-size gate for code-review: 1,000 passes, 1,001 fails, exclusions,
# breakdown/split hints, exception and no false block below the limit.
# usage: sh dev/tests/pr-size-test.sh

set -u

ROOT=${ROOT:-$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)}
SCRIPT="$ROOT/skills/code-review/scripts/pr_size.py"

pass=0
fail=0

ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; [ "${PR_SIZE_FAIL_FAST:-0}" = 1 ] && exit 1; return 0; }

if [ ! -f "$SCRIPT" ]; then
  bad "skills/code-review/scripts/pr_size.py exists"
  printf '\n%s passed, %s failed\n' "$pass" "$fail"
  exit 1
fi

tmp=$(mktemp -d "${TMPDIR:-/tmp}/pr-size.XXXXXX")
trap 'rm -rf "$tmp"' EXIT INT TERM

# Pre-commit verify invokes this test while GIT_DIR points at the parent repo;
# strip inherited git context so temp repos and their commits stay isolated.
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR GIT_NAMESPACE GIT_PREFIX GIT_CEILING_DIRECTORIES

export GIT_CONFIG_GLOBAL=/dev/null
export GIT_CONFIG_SYSTEM=/dev/null
export GIT_CONFIG_NOSYSTEM=1

gitq() { gitq_dir=$1; shift; git -C "$gitq_dir" -c user.name=Test -c user.email=test@example.com "$@" >/dev/null 2>&1; }

# Make a repo on main, then a feature branch with one commit adding files.
# usage: new_repo NAME; caller then writes files into $tmp/NAME, commits on feature.
new_repo() {
  name=$1
  dir="$tmp/$name"
  rm -rf "$dir"
  mkdir -p "$dir"
  gitq "$dir" init -q -b main
  printf 'base\n' >"$dir/base.txt"
  gitq "$dir" add base.txt
  gitq "$dir" commit -q -m 'base'
  gitq "$dir" checkout -q -b feature
  printf '%s\n' "$dir"
}

lines() { awk -v n="$1" 'BEGIN { for (i = 0; i < n; i++) print "line " i }'; }

# commit_all DIR MESSAGE
commit_all() {
  gitq "$1" add -A
  gitq "$1" commit -q -m "$2"
}

run_gate() {
  dir=$1
  shift
  out=$(cd "$dir" && python3 "$SCRIPT" "$@" 2>&1)
  code=$?
}

check_out() {
  label=$1
  needle=$2
  if printf '%s\n' "$out" | grep -qF -- "$needle"; then
    ok "$label contains: $needle"
  else
    bad "$label missing: $needle"
  fi
}

# --- 1. Exactly 1,000 changed lines passes; 1,001 fails.
dir=$(new_repo at-limit)
lines 1000 >"$dir/app.py"
commit_all "$dir" 'add 1000 lines'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 0 ]; then
  ok "1,000 changed lines passes (exit 0)"
else
  bad "1,000 changed lines failed (exit $code)"
fi
check_out "at-limit" "Changed lines: 1000"
check_out "at-limit" "production"
check_out "at-limit" "PASS"
if printf '%s\n' "$out" | grep -q '^FAIL:'; then
  bad "at-limit prints FAIL"
else
  ok "at-limit has no FAIL line"
fi

dir=$(new_repo over-limit)
lines 1000 >"$dir/app.py"
printf 'one more\n' >>"$dir/app.py"
commit_all "$dir" 'add 1001 lines'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 1 ]; then
  ok "1,001 changed lines fails (exit 1)"
else
  bad "1,001 changed lines exited $code, expected 1"
fi
check_out "over-limit" "Changed lines: 1001"
check_out "over-limit" "FAIL: 1001 changed lines exceeds limit 1000 by 1"
check_out "over-limit" "Split options:"
check_out "over-limit" "size:exception"
check_out "over-limit" "By path"
check_out "over-limit" "By commit"

# --- 2. Below the limit: a small diff never blocks.
dir=$(new_repo small)
printf 'a\nb\n' >"$dir/app.py"
printf 'c\n' >"$dir/notes.md"
commit_all "$dir" 'small change'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 0 ] && printf '%s\n' "$out" | grep -q '^PASS:'; then
  ok "small diff passes without false block"
else
  bad "small diff blocked (exit $code)"
fi
check_out "small" "Changed lines: 2"

# --- 3. Breakdown buckets: tests and other counted, docs excluded.
dir=$(new_repo buckets)
mkdir -p "$dir/tests" "$dir/docs" "$dir/config"
lines 500 >"$dir/app.py"
lines 300 >"$dir/tests/app_test.py"
lines 100 >"$dir/docs/guide.md"
lines 100 >"$dir/config/settings.json"
commit_all "$dir" 'mixed 900 counted plus docs'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 0 ]; then
  ok "mixed 900 counted (500 production + 300 tests + 100 other) + 100 docs excluded passes"
else
  bad "mixed 900 counted blocked (exit $code)"
fi
check_out "buckets" "Changed lines: 900"
check_out "buckets" "production: 500 lines"
check_out "buckets" "tests: 300 lines"
check_out "buckets" "other: 100 lines"
check_out "buckets" "docs 100 lines/1 files"
check_out "buckets" "tests 300 included"

dir=$(new_repo tests-count-over)
mkdir -p "$dir/tests"
lines 500 >"$dir/app.py"
lines 501 >"$dir/tests/app_test.py"
commit_all "$dir" 'tests push over'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 1 ]; then
  ok "501 test lines + 500 production fails (tests are counted)"
else
  bad "tests not counted (exit $code)"
fi

# --- 4. Exclusions: lockfile, generated, evidence, binary.
dir=$(new_repo excluded)
mkdir -p "$dir/dist" "$dir/build" "$dir/coverage" "$dir/docs/evidence" "$dir/tests"
lines 1000 >"$dir/app.py"
lines 5000 >"$dir/package-lock.json"
lines 4000 >"$dir/yarn.lock"
lines 3000 >"$dir/Cargo.lock"
lines 2000 >"$dir/dist/bundle.js"
lines 1500 >"$dir/dist/app.min.js"
lines 700 >"$dir/build/out.js"
lines 600 >"$dir/coverage/lcov.info"
lines 500 >"$dir/dist/bundle.js.map"
lines 4000 >"$dir/docs/evidence/big.md"
printf '\0\1\2\3binary\0' >"$dir/blob.bin"
commit_all "$dir" 'add files with excluded noise'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 0 ]; then
  ok "lockfile/generated/evidence/binary noise is excluded (exit 0)"
else
  bad "excluded noise counted (exit $code)"
fi
check_out "excluded" "Changed lines: 1000"
check_out "excluded" "lockfile"
check_out "excluded" "generated"
check_out "excluded" "evidence"
check_out "excluded" "binary"
check_out "excluded" "excluded"
if printf '%s\n' "$out" | grep -qF 'package-lock.json'; then
  bad "lockfile listed as counted path"
else
  ok "lockfile not counted in path breakdown"
fi

# --- 4b. Docs and migrations are excluded from counted lines.
dir=$(new_repo noncode-excluded)
mkdir -p "$dir/docs" "$dir/db/migrations" "$dir/db/migrate" "$dir/alembic/versions" "$dir/src"
lines 1000 >"$dir/app.py"
lines 5000 >"$dir/docs/guide.md"
lines 4000 >"$dir/README.md"
lines 3000 >"$dir/db/migrations/0001_init.sql"
lines 2500 >"$dir/db/migrate/20260101_create.rb"
lines 2000 >"$dir/alembic/versions/abc.py"
lines 1500 >"$dir/src/V1__seed.sql"
commit_all "$dir" 'docs and migrations with 1000 app lines'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 0 ]; then
  ok "docs and migrations excluded from counted lines"
else
  bad "docs or migrations counted (exit $code)"
fi
check_out "noncode" "Changed lines: 1000"
check_out "noncode" "docs"
check_out "noncode" "migration"
printf 'extra\n' >>"$dir/app.py"
commit_all "$dir" 'one counted line over'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 1 ]; then
  ok "1001 counted lines + docs/migrations still fails"
else
  bad "1001 counted + docs/migrations exited $code, expected 1"
fi

# Exclusions do not hide real lines: adding 1 more counted line fails.
dir=$(new_repo excluded-plus-one)
mkdir -p "$dir/dist" "$dir/docs/evidence"
lines 1000 >"$dir/app.py"
lines 8000 >"$dir/yarn.lock"
lines 3000 >"$dir/dist/bundle.js"
lines 3000 >"$dir/docs/evidence/log.md"
commit_all "$dir" 'excluded plus 1000'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 0 ]; then
  ok "1000 counted + exclusions passes"
else
  bad "1000 counted + exclusions failed (exit $code)"
fi
printf 'extra\n' >>"$dir/app.py"
commit_all "$dir" 'one more line'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 1 ]; then
  ok "1001 counted + exclusions fails"
else
  bad "1001 counted + exclusions exited $code, expected 1"
fi

# --- 5. Split hints: mult-commit over-limit repo gives concrete options.
dir=$(new_repo splits)
mkdir -p "$dir/src" "$dir/tests" "$dir/docs"
lines 400 >"$dir/src/a.py"
commit_all "$dir" 'slice one'
lines 350 >"$dir/src/b.py"
commit_all "$dir" 'slice two'
lines 300 >"$dir/tests/c_test.py"
commit_all "$dir" 'slice three'
lines 200 >"$dir/docs/d.md"
commit_all "$dir" 'slice four'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 1 ]; then
  ok "multi-commit 1050-line diff (200 docs excluded) fails"
else
  bad "multi-commit 1050-line diff exited $code, expected 1"
fi
check_out "splits" "Split options:"
check_out "splits" "1. Path slice:"
check_out "splits" "2. "
stacked=$(printf '%s\n' "$out" | grep -c -E 'Commit slice:|Stacked PRs:')
if [ "$stacked" -ge 1 ]; then
  ok "split options include commit/stacked hints"
else
  bad "split options missing commit/stacked hints"
fi
option_count=$(printf '%s\n' "$out" | grep -c -E '^  [123]\. ')
if [ "$option_count" -ge 2 ] && [ "$option_count" -le 3 ]; then
  ok "split hints give 2-3 concrete options ($option_count)"
else
  bad "split hint count is $option_count, expected 2-3"
fi

# --- 6. Exception: over-limit passes only with a documented reason.
dir=$(new_repo exception)
lines 1200 >"$dir/app.py"
commit_all "$dir" 'large inherent change'
run_gate "$dir" --base main --head feature
if [ "$code" -eq 1 ]; then
  ok "over-limit without exception fails"
else
  bad "over-limit without exception exited $code"
fi
run_gate "$dir" --base main --head feature --exception 'single-file parser rewrite'
if [ "$code" -eq 0 ]; then
  ok "over-limit with documented exception passes (exit 0)"
else
  bad "over-limit with exception exited $code"
fi
check_out "exception" "EXCEPTION size:exception:"
check_out "exception" "single-file parser rewrite"
if printf '%s\n' "$out" | grep -q '^FAIL:'; then
  bad "exception output still prints FAIL"
else
  ok "exception output has no FAIL line"
fi
run_gate "$dir" --base main --head feature --exception '   '
if [ "$code" -eq 1 ]; then
  ok "blank exception does not waive the limit"
else
  bad "blank exception waived the limit (exit $code)"
fi

# --- 7. --max override and default base/head resolution.
dir=$(new_repo custom-max)
printf 'a\nb\nc\nd\n' >"$dir/app.py"
commit_all "$dir" 'four lines'
run_gate "$dir" --base main --head feature --max 4
if [ "$code" -eq 0 ]; then
  ok "--max 4 allows 4 lines"
else
  bad "--max 4 blocked 4 lines (exit $code)"
fi
run_gate "$dir" --base main --head feature --max 3
if [ "$code" -eq 1 ]; then
  ok "--max 3 rejects 4 lines"
else
  bad "--max 3 exited $code, expected 1"
fi
run_gate "$dir"
if [ "$code" -eq 0 ]; then
  ok "default base (main) and head (HEAD) resolve"
else
  bad "default base/head failed (exit $code)"
fi
check_out "defaults" "PR size: base=main head=HEAD"

# --- 8. Bad ref and missing base exit 2, never a silent pass.
dir=$(new_repo bad-ref)
printf 'x\n' >"$dir/app.py"
commit_all "$dir" 'one line'
run_gate "$dir" --base no-such-ref --head feature
if [ "$code" -eq 2 ]; then
  ok "bad --base exits 2 with an error"
else
  bad "bad --base exited $code, expected 2"
fi
if [ "${PR_SIZE_MUTATE:-1}" = 1 ]; then
  # This check must fail when the gate itself always passes.
  mutroot="$tmp/mutroot"
  mkdir -p "$mutroot/skills/code-review/scripts" "$mutroot/tests"
  sed 's/total <= limit/True/' "$SCRIPT" >"$mutroot/skills/code-review/scripts/pr_size.py"
  cp "$0" "$mutroot/tests/pr-size-test.sh"
  if ROOT="$mutroot" PR_SIZE_MUTATE=0 PR_SIZE_FAIL_FAST=1 sh "$mutroot/tests/pr-size-test.sh" >/dev/null 2>&1; then
    bad "test passes with an always-pass mutant"
  else
    ok "test catches an always-pass mutant"
  fi
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
