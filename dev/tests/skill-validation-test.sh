#!/bin/sh
# Proves structural skill validation catches bad fixtures and routing eval scores owner pairs.
# usage: sh dev/tests/skill-validation-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
VAL="$ROOT/scripts/skill-validate.py"
ROUT="$ROOT/scripts/routing-eval.py"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

if "$PYTHON" "$VAL" --skills-dir "$ROOT/skills" --readme "$ROOT/README.md" >"$TMP/val-real.out" 2>&1; then
  ok "real skills pass structural validation"
else
  bad "real skills failed: $(cat "$TMP/val-real.out")"
fi

S="$TMP/skills"
mkdir -p "$S/good/references"
cat > "$S/good/SKILL.md" <<'EOF'
---
name: good
description: Good skill with a short description for validation.
---
# good
> Original to this repo.
## Steps
See [reference](references/note.md).
EOF
printf 'note\n' > "$S/good/references/note.md"
printf '`good`\n' > "$TMP/README.md"
if "$PYTHON" "$VAL" --skills-dir "$S" --readme "$TMP/README.md" >/dev/null 2>&1; then
  ok "good fixture passes validation"
else
  bad "good fixture failed validation"
fi

cp -R "$S/good" "$S/bad-front"
sed -i '' 's/^name: good/name: wrong/' "$S/bad-front/SKILL.md" 2>/dev/null || sed -i 's/^name: good/name: wrong/' "$S/bad-front/SKILL.md"
printf '`good` `bad-front`\n' > "$TMP/README.md"
if "$PYTHON" "$VAL" --skills-dir "$S" --readme "$TMP/README.md" >/dev/null 2>&1; then
  bad "bad frontmatter passed"
else
  ok "bad frontmatter fails validation"
fi
rm -rf "$S/bad-front"

cp -R "$S/good" "$S/bad-section"
sed -i '' 's/^## Steps$//' "$S/bad-section/SKILL.md" 2>/dev/null || sed -i 's/^## Steps$//' "$S/bad-section/SKILL.md"
printf '`good` `bad-section`\n' > "$TMP/README.md"
if "$PYTHON" "$VAL" --skills-dir "$S" --readme "$TMP/README.md" >/dev/null 2>&1; then
  bad "missing section passed"
else
  ok "missing section fails validation"
fi
rm -rf "$S/bad-section"

cp -R "$S/good" "$S/bad-ref"
printf 'orphan\n' > "$S/bad-ref/references/orphan.md"
printf '`good` `bad-ref`\n' > "$TMP/README.md"
if "$PYTHON" "$VAL" --skills-dir "$S" --readme "$TMP/README.md" >/dev/null 2>&1; then
  bad "unlinked reference passed"
else
  ok "unlinked reference fails validation"
fi
rm -rf "$S/bad-ref"

# Routing eval fixture with positive and negative owner pairs.
R="$TMP/routing"
mkdir -p "$R/skills/build" "$R/skills/prose"
cat > "$R/skills/build/SKILL.md" <<'EOF'
---
name: build
description: Build features test first and verify runtime artifacts.
---
EOF
cat > "$R/skills/prose/SKILL.md" <<'EOF'
---
name: prose
description: Clean prose remove filler vague words and tighten writing.
---
EOF
cat > "$R/cases.json" <<'EOF'
[
  {"skill":"build","owner":"build","positive":["build feature test first runtime artifact"],"negative":["clean prose remove filler writing"]},
  {"skill":"prose","owner":"prose","positive":["clean prose filler writing"],"negative":["build feature test runtime artifact"]}
]
EOF
out=$("$PYTHON" "$ROUT" --skills-dir "$R/skills" --cases "$R/cases.json" --floor 0.3 2>&1)
if [ $? -eq 0 ] && printf '%s\n' "$out" | grep -q 'routing eval: ok (2 owner pairs, floor 0.30)' && printf '%s\n' "$out" | grep -q 'positive owner=build'; then
  ok "routing eval scores every owner pair against floor"
else
  bad "routing eval fixture failed: $out"
fi
if "$PYTHON" "$ROUT" --skills-dir "$R/skills" --cases "$R/cases.json" --floor 0.99 >/dev/null 2>&1; then
  bad "high rank floor passed"
else
  ok "score below floor fails routing eval"
fi
cat > "$R/bad.json" <<'EOF'
[{"skill":"prose","owner":"prose","positive":["build feature test runtime artifact"],"negative":["clean prose"]}]
EOF
if "$PYTHON" "$ROUT" --skills-dir "$R/skills" --cases "$R/bad.json" --floor 0.3 >/dev/null 2>&1; then
  bad "wrong owner positive passed"
else
  ok "wrong owner positive fails routing eval"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
