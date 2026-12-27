#!/bin/sh
# product-ui skill contract and runtime proof: design board, lint, palette, 1440/390 render.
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
truth "product-ui names the updated source commit" grep -q 'e938069' "$SKILL/SKILL.md"
truth "product-ui records screenshot and contrast proof" grep -qE '1440.*390|390.*1440' "$SKILL/SKILL.md"
truth "product-ui keeps design board wiring" grep -q 'design_board.py' "$SKILL/SKILL.md"
truth "product-ui carries a runtime checklist" test -f "$SKILL/references/checklist.md"
truth "product-ui checklist requires screenshots and accessibility" grep -q 'accessibility/contrast' "$SKILL/references/checklist.md"
truth "product-ui checklist records design board and art proof" grep -q 'design board' "$SKILL/references/checklist.md"
truth "product-ui composes with browser verification" grep -q 'browser-verify' "$SKILL/references/verification.md"
truth "product-ui design board reference exists" test -f "$SKILL/references/design-board.md"
truth "product-ui art backdrop reference exists" test -f "$SKILL/references/art-backdrops.md"
truth "product-ui stacks reference exists" test -f "$SKILL/references/stacks.md"
truth "product-ui design board script exists" test -f "$SKILL/scripts/design_board.py"
truth "product-ui design board fixture exists" test -f "$SKILL/fixtures/design/brief-landing.json"
truth "product-ui art sample fixture exists" test -s "$SKILL/fixtures/design/art-sample.png"
truth "product-ui board flow fixture exists" test -f "$SKILL/fixtures/flows/board-live-edit.json"
truth "product-ui stacks flow fixture exists" test -f "$SKILL/fixtures/flows/board-site-edit.json"
truth "product-ui stack fixture lock exists" test -f "$SKILL/fixtures/stacks/tailwind4/bun.lock"
truth "product-ui stack fixture flow exists" test -f "$SKILL/fixtures/stacks/tailwind4/flow.json"
truth "product-ui stack fixture package is pinned" grep -q '"tailwindcss"' "$SKILL/fixtures/stacks/tailwind4/package.json"
truth "product-ui has no vendored node_modules" test ! -d "$SKILL/fixtures/stacks/tailwind4/node_modules"

# Design board: schema and five-direction init from the fixture brief.
if python3 "$SKILL/scripts/design_board.py" --schema >"$tmp/schema.json" 2>&1; then
  ok "design_board reports its schema"
  truth "design_board schema lists init" grep -q '"init"' "$tmp/schema.json"
else
  bad "design_board --schema failed: $(tail -n 1 "$tmp/schema.json")"
fi
if python3 "$SKILL/scripts/design_board.py" init "$SKILL/fixtures/design/brief-landing.json" --out "$tmp/design" >"$tmp/board.txt" 2>&1; then
  ok "design_board init writes the board"
  truth "design_board writes design.json" test -s "$tmp/design/design.json"
  truth "design_board writes review.html" test -s "$tmp/design/review.html"
  frames=$(find "$tmp/design/frames" -name 'direction-*.html' 2>/dev/null | wc -l | tr -d ' ')
  truth "design_board writes five frames" test "$frames" = "5"
  truth "design_board frame contains the editor canvas" grep -q 'id="canvas-stage"' "$tmp/design/review.html"
else
  bad "design_board init failed: $(tail -n 1 "$tmp/board.txt")"
fi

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
cat >"$tmp/remote-art.html" <<'EOF'
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Art check</title><style>:root{--ink:#18201f}body{margin:0;color:var(--ink)}:focus-visible{outline:2px solid var(--ink);outline-offset:3px}@media (prefers-reduced-motion: reduce){*{animation:none;transition:none}}</style></head><body><main><h1>Art check</h1><img src="https://example.com/art.png" alt="Remote art" width="640" height="420"></main></body></html>
EOF
if python3 "$SKILL/scripts/design_lint.py" "$tmp/remote-art.html" >"$tmp/art-lint.txt" 2>&1; then
  bad "design_lint accepts a remote image"
else
  ok "design_lint rejects a remote image"
  truth "design_lint names the remote art rule" grep -q 'quality/art-remote' "$tmp/art-lint.txt"
fi

# Palette contrast check and theme bridge.
if python3 "$SKILL/scripts/palette.py" --main '#2563EB' >"$tmp/palette.txt" 2>&1; then
  ok "palette derives tokens"
  truth "palette reports zero low-contrast pairs" grep -q '0 low' "$tmp/palette.txt"
else
  bad "palette failed: $(tail -n 1 "$tmp/palette.txt")"
fi
if python3 "$SKILL/scripts/palette.py" --main '#0A5CFF' --tailwind >"$tmp/tailwind.css" 2>&1; then
  ok "palette emits the theme bridge"
  truth "theme bridge uses @theme inline" grep -q '@theme inline' "$tmp/tailwind.css"
  truth "theme bridge maps main to a live variable" grep -q -- '--color-main: var(--main);' "$tmp/tailwind.css"
  truth "theme bridge has no raw hex" sh -c "! grep -q '#' '$tmp/tailwind.css'"
else
  bad "palette --tailwind failed: $(tail -n 1 "$tmp/tailwind.css")"
fi
if python3 "$SKILL/scripts/palette.py" --main '#1b3a6b' --tonal --tailwind >"$tmp/tonal.css" 2>&1; then
  ok "palette supports tonal mode with the theme bridge"
else
  bad "palette --tonal --tailwind failed: $(tail -n 1 "$tmp/tonal.css")"
fi
if python3 "$SKILL/scripts/palette.py" --main '#0A5CFF' --tailwind --json >"$tmp/conflict.txt" 2>&1; then
  bad "palette accepts conflicting --tailwind and --json"
else
  ok "palette rejects conflicting --tailwind and --json"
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
