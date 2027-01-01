#!/bin/sh
# Prove retro's enforce mode: detection, replay proof, ratchet, record, reflect.
# usage: sh dev/tests/retro-test.sh [detect|replay|ratchet|record|reflect]

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
TOOL="$ROOT/skills/retro/references/retro-enforce.py"

pass=0
fail=0
ok() { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

# A pre-commit hook exports GIT_DIR and friends; fixtures below make their own
# repos, so strip inherited git context once for this test and its children.
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_OBJECT_DIRECTORY GIT_COMMON_DIR \
  GIT_NAMESPACE GIT_PREFIX GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_CEILING_DIRECTORIES

# A temp repo with a deterministic identity.
new_repo() {
  mkdir -p "$1"
  git -C "$1" init -q
  git -C "$1" config user.name retro
  git -C "$1" config user.email retro@example.com
}
commit() { git -C "$1" add -A && git -C "$1" commit -qm "${2:-commit}"; }

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

detect_test() {
  printf '\n== detect\n'
  mkdir -p "$TMP/py" "$TMP/go" "$TMP/js" "$TMP/rust" "$TMP/ruby" "$TMP/empty"
  printf '[tool.ruff]\nline-length = 100\n' > "$TMP/py/pyproject.toml"
  printf 'module example.com/x\n\ngo 1.22\n' > "$TMP/go/go.mod"
  printf '{"devDependencies":{"eslint":"^9.0.0"}}\n' > "$TMP/js/package.json"
  : > "$TMP/js/eslint.config.mjs"
  printf '[package]\nname = "x"\nversion = "0.1.0"\n' > "$TMP/rust/Cargo.toml"
  printf "source 'https://rubygems.org'\n" > "$TMP/ruby/Gemfile"
  printf '# notes\n' > "$TMP/empty/README.md"

  "$PYTHON" "$TOOL" detect "$TMP/py" > "$TMP/out" 2>&1
  if grep -qx 'linter: ruff' "$TMP/out" && grep -qx 'config: pyproject.toml' "$TMP/out"; then
    ok "python names ruff and its config"
  else
    bad "python detection: $(tr '\n' ' ' < "$TMP/out")"
  fi

  "$PYTHON" "$TOOL" detect "$TMP/js" > "$TMP/out" 2>&1
  if grep -qx 'linter: eslint' "$TMP/out" && grep -qx 'config: eslint.config.mjs' "$TMP/out"; then
    ok "js names eslint and its config"
  else
    bad "js detection: $(tr '\n' ' ' < "$TMP/out")"
  fi

  "$PYTHON" "$TOOL" detect "$TMP/go" > "$TMP/out" 2>&1
  if grep -qx 'linter: go vet' "$TMP/out" && grep -qx 'config: go.mod' "$TMP/out"; then
    ok "go names go vet and its config"
  else
    bad "go detection: $(tr '\n' ' ' < "$TMP/out")"
  fi

  "$PYTHON" "$TOOL" detect "$TMP/rust" > "$TMP/out" 2>&1
  if grep -qx 'linter: clippy' "$TMP/out" && grep -qx 'config: Cargo.toml' "$TMP/out"; then
    ok "rust names clippy and its config"
  else
    bad "rust detection: $(tr '\n' ' ' < "$TMP/out")"
  fi

  "$PYTHON" "$TOOL" detect "$TMP/ruby" > "$TMP/out" 2>&1
  if grep -qx 'linter: rubocop' "$TMP/out" && grep -qx 'action: stop' "$TMP/out"; then
    ok "an unnamed stack names its tool and stops"
  else
    bad "other-stack detection: $(tr '\n' ' ' < "$TMP/out")"
  fi

  "$PYTHON" "$TOOL" detect "$TMP/empty" > "$TMP/out" 2>&1
  if grep -qx 'stack: unknown' "$TMP/out" && grep -qx 'linter: none' "$TMP/out" && grep -qx 'action: stop' "$TMP/out"; then
    ok "an unknown stack stops"
  else
    bad "unknown-stack detection: $(tr '\n' ' ' < "$TMP/out")"
  fi
}

replay_test() {
  printf '\n== replay\n'
  repo="$TMP/replay"
  new_repo "$repo"
  printf 'import logging\n\n\ndef main():\n    logging.info("hello")\n' > "$repo/app.py"
  commit "$repo" baseline

  "$PYTHON" "$TOOL" author --repo "$repo" --slug no-print \
    --pattern 'print\(' --replacement 'logging.info' \
    --message 'use logging.info instead of print' > "$TMP/out" 2>&1 || bad "author failed: $(cat "$TMP/out")"
  commit "$repo" "rule: no print"

  printf 'import logging\n\n\ndef main():\n    print("hello")\n' > "$repo/app.py"
  commit "$repo" "bad commit: print"
  printf 'import logging\n\n\ndef main():\n    logging.info("hello")\n' > "$repo/app.py"
  commit "$repo" "fix: logging"

  if grep -q 'logging.info' "$repo/scripts/retro/no-print.sh"; then
    ok "the written rule names the replacement"
  else
    bad "the rule does not name logging.info"
  fi

  "$PYTHON" "$TOOL" prove --repo "$repo" --check 'sh scripts/retro/no-print.sh' --rev HEAD > "$TMP/out" 2>&1
  if [ $? -eq 0 ] && grep -q 'prove: pass' "$TMP/out"; then
    ok "reverse replay fails and the fixed tree passes"
  else
    bad "replay proof: $(cat "$TMP/out")"
  fi

  if "$PYTHON" "$TOOL" prove --repo "$repo" --check true --rev HEAD > "$TMP/out" 2>&1; then
    bad "a check that never fails was accepted as proof"
  else
    ok "a rule that passes on the bad tree is rejected"
  fi
}

ratchet_test() {
  printf '\n== ratchet\n'
  repo="$TMP/ratchet"
  new_repo "$repo"
  printf 'print("one")\nprint("two")\n' > "$repo/app.py"
  commit "$repo" baseline

  "$PYTHON" "$TOOL" author --repo "$repo" --slug no-print \
    --pattern 'print\(' --replacement 'logging.info' > "$TMP/out" 2>&1 || bad "author failed: $(cat "$TMP/out")"
  commit "$repo" "rule: no print"

  if sh "$repo/scripts/retro/no-print.sh" > "$TMP/out" 2>&1; then
    ok "the fixture with two known violations passes"
  else
    bad "known violations failed: $(cat "$TMP/out")"
  fi
  known=$(grep -c . "$repo/scripts/retro/no-print.baseline" || true)
  if [ "$known" -eq 2 ]; then
    ok "the baseline seeded both known violations"
  else
    bad "baseline has $known entries, expected 2"
  fi

  printf 'print("three")\n' >> "$repo/app.py"
  if sh "$repo/scripts/retro/no-print.sh" > "$TMP/out" 2>&1; then
    bad "a new violation passed the ratchet"
  else
    ok "one new violation fails"
  fi
  after=$(grep -c . "$repo/scripts/retro/no-print.baseline" || true)
  if [ "$after" -eq 2 ]; then
    ok "a failing run did not grow the baseline"
  else
    bad "a failing run moved the baseline to $after"
  fi

  printf 'print("one")\nprint("two")\n' > "$repo/app.py"
  if sh "$repo/scripts/retro/no-print.sh" > /dev/null 2>&1; then
    ok "a restored tree passes again"
  else
    bad "the restored tree failed"
  fi
  printf 'print("one")\n' > "$repo/app.py"
  sh "$repo/scripts/retro/no-print.sh" > /dev/null 2>&1
  shrunk=$(grep -c . "$repo/scripts/retro/no-print.baseline" || true)
  if [ "$shrunk" -eq 1 ]; then
    ok "a passing run may shrink the baseline"
  else
    bad "baseline is $shrunk after a shrink, expected 1"
  fi
}

record_test() {
  printf '\n== record\n'
  cat > "$TMP/valid.md" <<'EOF'
# Mistakes

| mistake | enforcer | level | replay proof | status | eval |
| --- | --- | --- | --- | --- | --- |
| debug print | `scripts/retro/no-print.sh` | lint | `sh scripts/retro/no-print.sh` | active | no-eval: fixture has no eval runner |
EOF
  if "$PYTHON" "$TOOL" record --file "$TMP/valid.md" > /dev/null 2>&1; then
    ok "a row with all six columns validates"
  else
    bad "a valid row was rejected"
  fi

  sed 's/| `sh scripts\/retro\/no-print.sh` |/| |/' "$TMP/valid.md" > "$TMP/empty.md"
  if "$PYTHON" "$TOOL" record --file "$TMP/empty.md" > /dev/null 2>&1; then
    bad "an empty replay proof cell was accepted"
  else
    ok "an empty replay proof is rejected"
  fi

  cat > "$TMP/old.md" <<'EOF'
# Mistakes

| mistake | enforcer | level | replay proof | status |
| --- | --- | --- | --- | --- |
| debug print | `scripts/retro/no-print.sh` | lint | `sh scripts/retro/no-print.sh` | active |
EOF
  if "$PYTHON" "$TOOL" record --file "$TMP/old.md" > /dev/null 2>&1; then
    bad "a row without the eval column was accepted"
  else
    ok "a missing eval column is rejected"
  fi

  sed 's/no-eval: fixture has no eval runner/not an eval case/' "$TMP/valid.md" > "$TMP/malformed.md"
  if "$PYTHON" "$TOOL" record --file "$TMP/malformed.md" > /dev/null 2>&1; then
    bad "an active row with a malformed eval value was accepted"
  else
    ok "a malformed eval value is rejected"
  fi

  sed 's/no-eval: fixture has no eval runner/no-eval:/' "$TMP/valid.md" > "$TMP/empty-reason.md"
  if "$PYTHON" "$TOOL" record --file "$TMP/empty-reason.md" > /dev/null 2>&1; then
    bad "an empty no-eval reason was accepted"
  else
    ok "an empty no-eval reason is rejected"
  fi

  mkdir -p "$TMP/repo/docs" "$TMP/repo/eval"
  printf '{"id":"t6-enforce","task":"T6","check":"true"}\n' > "$TMP/repo/eval/cases.jsonl"
  sed 's/no-eval: fixture has no eval runner/t6-enforce/' "$TMP/valid.md" > "$TMP/repo/docs/mistakes.md"
  if "$PYTHON" "$TOOL" record --file "$TMP/repo/docs/mistakes.md" > /dev/null 2>&1; then
    ok "an active row with a known eval case id validates"
  else
    bad "a known eval case id was rejected"
  fi
  sed 's/no-eval: fixture has no eval runner/no-such-case/' "$TMP/valid.md" > "$TMP/repo/docs/mistakes.md"
  if "$PYTHON" "$TOOL" record --file "$TMP/repo/docs/mistakes.md" > /dev/null 2>&1; then
    bad "an active row with an unknown eval case id was accepted"
  else
    ok "an unknown eval case id is rejected"
  fi

  if "$PYTHON" "$TOOL" record --file "$TMP/missing.md" > /dev/null 2>&1; then
    bad "a missing file was accepted"
  else
    ok "a missing file is rejected"
  fi

  if "$PYTHON" "$TOOL" record --file "$ROOT/docs/mistakes.md" > /dev/null 2>&1; then
    ok "the repo's docs/mistakes.md validates"
  else
    bad "the repo's docs/mistakes.md does not validate"
  fi
}

reflect_test() {
  printf '\n== reflect\n'
  repo="$TMP/reflect"
  new_repo "$repo"
  mkdir -p "$repo/docs" "$repo/skills/demo"
  cat > "$repo/docs/mistakes.md" <<'EOF'
# Mistakes

| mistake | enforcer | level | replay proof | status | eval |
| --- | --- | --- | --- | --- | --- |
| debug print | `scripts/retro/no-print.sh` | lint | `sh scripts/retro/no-print.sh` | active | no-eval: fixture has no eval runner |
EOF
  printf '# demo\n\nAlways run the full test suite before every commit.\n' > "$repo/skills/demo/SKILL.md"
  commit "$repo" baseline
  ( cd "$repo" && env_git git status --porcelain > "$TMP/before" )

  ( cd "$repo" && "$PYTHON" "$TOOL" reflect --repo . --changed skills/demo/SKILL.md \
      --mistake 'debug print' > "$TMP/out" 2>&1 )
  proposals=$(grep -c '^proposal ' "$TMP/out" || true)
  if [ "$proposals" -ge 1 ] && [ "$proposals" -le 3 ]; then
    ok "reflect proposes between one and three edits"
  else
    bad "reflect proposed $proposals edits"
  fi
  if grep -q 'approval required' "$TMP/out"; then
    ok "reflect waits for approval"
  else
    bad "reflect did not ask for approval"
  fi
  if ! grep -qi 'ablation' "$TMP/out"; then
    ok "no ablation text without the flag"
  else
    bad "reflect mentioned ablation without the flag"
  fi
  ( cd "$repo" && git status --porcelain > "$TMP/after" )
  if cmp -s "$TMP/before" "$TMP/after"; then
    ok "reflect applies nothing"
  else
    bad "reflect changed the tree"
  fi

  ( cd "$repo" && "$PYTHON" "$TOOL" reflect --repo . --changed skills/demo/SKILL.md --ablate \
      > "$TMP/out" 2>&1 )
  if grep -qi 'ablation' "$TMP/out"; then
    ok "ablation text appears on request"
  else
    bad "ablation text is missing with the flag"
  fi
}

case "${1:-all}" in
  detect) detect_test ;;
  replay) replay_test ;;
  ratchet) ratchet_test ;;
  record) record_test ;;
  reflect) reflect_test ;;
  all)
    detect_test
    replay_test
    ratchet_test
    record_test
    reflect_test
    ;;
  *)
    echo "usage: sh dev/tests/retro-test.sh [detect|replay|ratchet|record|reflect]" >&2
    exit 2
    ;;
esac

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
