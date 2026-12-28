#!/bin/sh
# Proves the website landing page: real repo facts, local assets, dark-only brief and UX gates.
# usage: sh tests/landing-site-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
SITE="$ROOT/website"
SKILL="$ROOT/skills/product-ui/scripts"
pass=0
fail=0

ok()    { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()   { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }

truth "landing page exists" test -f "$SITE/index.html"
truth "landing page style brief exists" test -f "$SITE/STYLE.md"
truth "landing page logo exists" test -f "$SITE/logo.svg"
truth "landing hero scene exists" test -f "$SITE/assets/hero-kite.svg"
truth "landing wind scene exists" test -f "$SITE/assets/scene-wind.svg"
truth "landing star scene exists" test -f "$SITE/assets/scene-star.svg"
truth "landing style brief passes plan_check" python3 "$SKILL/plan_check.py" "$SITE/STYLE.md" --new
truth "landing page passes design_lint" python3 "$SKILL/design_lint.py" "$SITE/index.html"
truth "landing logo passes brand_check" python3 "$SKILL/brand_check.py" "$SITE/logo.svg"
truth "landing records the GitHub-star conversion goal" sh -c "grep -qi 'Conversion goal.*GitHub' '$SITE/STYLE.md' && grep -q 'Star on GitHub' '$SITE/index.html'"
truth "landing records the chosen main colour" grep -q '#228CF5' "$SITE/STYLE.md"
truth "landing cites the real skill count" grep -q '41' "$SITE/index.html"
truth "landing cites the recorded adherence result" grep -q '11/11' "$SITE/index.html"
truth "landing cites both recorded token ratios" sh -c "grep -q '0.80' '$SITE/index.html' && grep -q '0.65' '$SITE/index.html'"
truth "landing cites its sources" grep -q 'README.md' "$SITE/index.html"
truth "landing keeps install facts in the page" grep -q 'sh install.sh ~/.omp/agent/skills' "$SITE/index.html"
truth "landing states dark-only brief" grep -q 'Mode: dark only' "$SITE/STYLE.md"
truth "landing has no theme toggle or light CSS" sh -c "! grep -qiE 'theme-toggle|prefers-color-scheme|data-theme=\"light\"' '$SITE/index.html'"
truth "landing has silent alt on decorative art" sh -c "grep -q 'scene-art.*alt=\"\"' '$SITE/index.html'"
truth "landing links the real repo externally" sh -c "grep -q 'https://github.com/KoZsombat/ai-environment.*target=\"_blank\" rel=\"noopener noreferrer\"' '$SITE/index.html'"

printf '%s passed, %s failed\n' "$pass" "$fail"
test "$fail" -eq 0
