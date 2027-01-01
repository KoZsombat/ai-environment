#!/bin/sh
# Proves unrelated stack fixtures pass using their own tools and no kit config is prescribed.
# usage: sh dev/tests/universal-stack-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
DOCTOR="$ROOT/scripts/doctor.py"
GUARD="$ROOT/skills/verify/references/guardrails.py"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT INT TERM
pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

# Python CLI fixture uses its own unittest command through verify.sh.
py="$TMP/py-cli"
mkdir -p "$py/tests"
printf '[project]\nname = "fixture"\n' > "$py/pyproject.toml"
cat > "$py/tests/test_ok.py" <<'EOF'
import unittest
class Ok(unittest.TestCase):
    def test_ok(self):
        self.assertEqual(1 + 1, 2)
EOF
cat > "$py/verify.sh" <<'EOF'
#!/bin/sh
set -eu
python3 -m unittest discover -s tests -q
EOF
chmod +x "$py/verify.sh"
out=$("$PYTHON" "$DOCTOR" --root "$py" --require-green 2>&1)
if [ $? -eq 0 ] && printf '%s\n' "$out" | grep -q '^stack: python$' && printf '%s\n' "$out" | grep -q '^baseline: green'; then
  ok "python CLI fixture passes through its own verify"
else
  bad "python fixture failed: $out"
fi
if "$PYTHON" "$GUARD" --detect "$py" | grep -q 'python ruff/pytest'; then
  ok "python stack detection uses its own tool"
else
  bad "python detection failed"
fi

# JS service fixture uses node's own test runner.
js="$TMP/js-service"
mkdir -p "$js"
printf '{"name":"fixture","private":true}\n' > "$js/package.json"
cat > "$js/app.test.mjs" <<'EOF'
import test from "node:test";
import assert from "node:assert/strict";
test("ok", () => assert.equal(1 + 1, 2));
EOF
cat > "$js/verify.sh" <<'EOF'
#!/bin/sh
set -eu
node --test app.test.mjs
EOF
chmod +x "$js/verify.sh"
if command -v node >/dev/null 2>&1; then
  out=$("$PYTHON" "$DOCTOR" --root "$js" --require-green 2>&1)
  if [ $? -eq 0 ] && printf '%s\n' "$out" | grep -q '^stack: js$' && printf '%s\n' "$out" | grep -q '^baseline: green'; then
    ok "JS service fixture passes through its own verify"
  else
    bad "js fixture failed: $out"
  fi
else
  bad "node missing for js fixture"
fi
if "$PYTHON" "$GUARD" --detect "$js" | grep -q 'js eslint'; then
  ok "js stack detection uses its own tool"
else
  bad "js detection failed"
fi

for config in pyproject.toml package.json go.mod Cargo.toml; do
  if [ ! -e "$ROOT/$config" ]; then
    ok "kit ships no prescriptive $config"
  else
    bad "kit ships $config"
  fi
done
if grep -q 'Chosen stack' "$ROOT/skills/workplace/references/plan.md" && \
   grep -q 'exact commands' "$ROOT/skills/workplace/references/plan.md"; then
  ok "new products record chosen stack and commands in the plan"
else
  bad "workplace plan does not record chosen stack/commands"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
