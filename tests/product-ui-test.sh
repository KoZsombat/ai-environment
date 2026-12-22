#!/bin/sh
# product-ui skill contract and runtime proof: lint, contrast, 1440/390 render.
# usage: sh tests/product-ui-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
SKILL="$ROOT/skills/product-ui"
pass=0
fail=0

ok()   { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM

truth "product-ui exists" test -f "$SKILL/SKILL.md"
truth "product-ui names its upstream draft" grep -q 'KoZsombat/design-skill' "$SKILL/SKILL.md"
truth "product-ui records screenshot and contrast proof" grep -qE '1440.*390|390.*1440' "$SKILL/SKILL.md"
truth "product-ui carries a runtime checklist" test -f "$SKILL/references/checklist.md"
truth "product-ui checklist requires screenshots and accessibility" grep -q 'accessibility/contrast' "$SKILL/references/checklist.md"
truth "product-ui composes with browser verification" grep -q 'browser-verify' "$SKILL/references/verification.md"

# Static lint: the calibration page passes, a broken page fails.
if python3 "$SKILL/scripts/design_lint.py" "$SKILL/assets/exemplars/style-editorial.html" >"$tmp/lint.txt" 2>&1; then
  ok "design_lint passes the calibration page"
  truth "design_lint reports zero failures" grep -q '0 failures' "$tmp/lint.txt"
else
  bad "design_lint fails the calibration page: $(tail -n 1 "$tmp/lint.txt")"
fi
printf '<html><body><p><img src="x.png"></p></body></html>\n' >"$tmp/bad.html"
if python3 "$SKILL/scripts/design_lint.py" "$tmp/bad.html" >"$tmp/bad-lint.txt" 2>&1; then
  bad "design_lint accepts a broken page with no lang, h1 or alt"
else
  ok "design_lint rejects a page with no lang, h1 or alt"
fi

# Palette contrast check.
if python3 "$SKILL/scripts/palette.py" --main '#2563EB' >"$tmp/palette.txt" 2>&1; then
  ok "palette derives tokens"
  truth "palette reports zero low-contrast pairs" grep -q '0 low' "$tmp/palette.txt"
else
  bad "palette failed: $(tail -n 1 "$tmp/palette.txt")"
fi

has_chrome() {
  [ -n "${CHROME_PATH:-}" ] && [ -x "$CHROME_PATH" ] && return 0
  [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ] && return 0
  command -v google-chrome >/dev/null 2>&1 || command -v chromium >/dev/null 2>&1 || command -v chromium-browser >/dev/null 2>&1
}

if command -v bun >/dev/null 2>&1 && has_chrome; then
  if bun "$SKILL/scripts/check.mjs" "$SKILL/assets/exemplars/style-editorial.html" --scheme light --out "$tmp/ui" >"$tmp/check.txt" 2>&1; then
    ok "check.mjs renders the page"
    truth "render check passes 1440x900" grep -q 'desktop 1440x900 light: ok' "$tmp/check.txt"
    truth "render check passes 390x844" grep -q 'mobile 390x844 light: ok' "$tmp/check.txt"
    truth "desktop 1440x900 PNG exists" test -s "$tmp/ui/desktop-light.png"
    truth "mobile 390x844 PNG exists" test -s "$tmp/ui/mobile-light.png"
  else
    bad "check.mjs failed: $(tail -n 1 "$tmp/check.txt")"
  fi
else
  ok "render check skipped: bun or Chrome not installed"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
