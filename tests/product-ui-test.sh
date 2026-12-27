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
truth "product-ui requires a Figma handoff phase" grep -q 'figma_handoff.py' "$SKILL/SKILL.md"
truth "product-ui requires a motion pass" grep -q 'references/motion.md' "$SKILL/SKILL.md"
truth "product-ui requires brand mark checks" grep -q 'brand_check.py' "$SKILL/SKILL.md"
truth "product-ui Figma reference exists" test -f "$SKILL/references/figma.md"
truth "product-ui motion reference exists" test -f "$SKILL/references/motion.md"
truth "product-ui brand-mark reference exists" test -f "$SKILL/references/brand-mark.md"
truth "product-ui Figma validator exists" test -f "$SKILL/scripts/figma_handoff.py"
truth "product-ui Figma fixture exists" test -f "$SKILL/fixtures/design/figma-handoff.json"
truth "product-ui brand checker exists" test -f "$SKILL/scripts/brand_check.py"
truth "product-ui checklist covers Figma, motion, brand and section rhythm" sh -c "grep -q 'Figma phase' '$SKILL/references/checklist.md' && grep -q 'Motion and shell' '$SKILL/references/checklist.md' && grep -q 'Brand mark' '$SKILL/references/checklist.md' && grep -q 'Section rhythm' '$SKILL/references/checklist.md'"
truth "product-ui prevents unrequested themes and accent stripes" sh -c "grep -q 'Mode fidelity' '$SKILL/SKILL.md' && grep -q 'Colour discipline' '$SKILL/SKILL.md' && grep -q 'quality/unrequested-theme' '$SKILL/references/checklist.md' && grep -q 'quality/accent-stripe' '$SKILL/references/checklist.md'"
truth "product-ui asks and records the primary conversion goal" sh -c "grep -q 'primary conversion action' '$SKILL/SKILL.md' && grep -q 'Conversion goal' '$SKILL/assets/STYLE.template.md' && grep -q 'Conversion goal' '$SKILL/references/checklist.md' && grep -q 'Conversion goal' '$SKILL/scripts/plan_check.py'"
truth "product-ui forbids numbered section labels and compressed how-to blocks" sh -c "grep -q 'No numbered section labels' '$SKILL/references/premium.md' && grep -q 'quality/numbered-section-label' '$SKILL/references/checklist.md' && grep -q 'How-to spacing' '$SKILL/references/checklist.md' && grep -q 'quality/numbered-section-label' '$SKILL/scripts/design_lint.py'"
truth "product-ui requires external links to open in a new tab" sh -c "grep -q 'External links leave the page' '$SKILL/references/premium.md' && grep -q 'target=\"_blank\"' '$SKILL/references/checklist.md' && grep -q 'quality/external-link-target' '$SKILL/scripts/design_lint.py'"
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

# Figma handoff: valid fixture passes, an incomplete manifest fails.
if python3 "$SKILL/scripts/figma_handoff.py" "$SKILL/fixtures/design/figma-handoff.json" >"$tmp/figma.txt" 2>&1; then
  ok "figma_handoff validates the fixture manifest"
  truth "figma_handoff reports OK" grep -q 'figma_handoff: OK' "$tmp/figma.txt"
else
  bad "figma_handoff failed on fixture: $(tail -n 1 "$tmp/figma.txt")"
fi
printf '{"source":"https://www.figma.com/design/x?node-id=1-2","frames":[]}\n' >"$tmp/bad-figma.json"
if python3 "$SKILL/scripts/figma_handoff.py" "$tmp/bad-figma.json" >"$tmp/bad-figma.txt" 2>&1; then
  bad "figma_handoff accepts a manifest without frames or tokens"
else
  ok "figma_handoff rejects an incomplete manifest"
  truth "figma_handoff names missing frames" grep -q 'frames need at least 2' "$tmp/bad-figma.txt"
fi

# Brand mark: a multi-colour, multi-shape mark passes; a generic two-colour check fails.
cat >"$tmp/good-logo.svg" <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96" role="img" aria-label="Good mark">
  <rect x="4" y="4" width="88" height="88" rx="24" fill="#C7F464"/>
  <path d="M20 58c4-18 20-30 38-28 12 1 20 8 24 18" fill="none" stroke="#0B101A" stroke-width="8" stroke-linecap="round"/>
  <circle cx="44" cy="48" r="11" fill="#1F6FEB"/>
  <path d="M72 64l4 8 8 4-8 4-4 8-4-8-8-4 8-4z" fill="#FF8A5C"/>
</svg>
EOF
cat >"$tmp/bad-logo.svg" <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96" role="img" aria-label="Generic mark">
  <rect x="4" y="4" width="88" height="88" rx="22" fill="#1F6FEB"/>
  <circle cx="48" cy="48" r="30" fill="none" stroke="#FFFFFF" stroke-width="6"/>
  <path d="M34 49l10 10 18-20" fill="none" stroke="#FFFFFF" stroke-width="6"/>
</svg>
EOF
if python3 "$SKILL/scripts/brand_check.py" "$tmp/good-logo.svg" >"$tmp/brand.txt" 2>&1; then
  ok "brand_check accepts a distinctive multi-colour mark"
  truth "brand_check reports OK" grep -q 'brand_check: OK' "$tmp/brand.txt"
else
  bad "brand_check rejected the good mark: $(tail -n 1 "$tmp/brand.txt")"
fi
if python3 "$SKILL/scripts/brand_check.py" "$tmp/bad-logo.svg" >"$tmp/bad-brand.txt" 2>&1; then
  bad "brand_check accepts a generic one-colour check mark"
else
  ok "brand_check rejects a generic check mark"
  truth "brand_check names shape and colour failures" sh -c "grep -q 'foreground shapes' '$tmp/bad-brand.txt' && grep -q 'chromatic brand colours' '$tmp/bad-brand.txt'"
fi

# plan_check requires the explicit conversion goal on new profiles.
cat >"$tmp/valid-style.md" <<'EOF'
# Style profile

## Product
- Primary job (verb + object), and the success signal: evaluate and adopt the kit
- Conversion goal (primary conversion action asked in the gate): install the kit
- Retention stance (from gate/brief): none

## Stack
- Framework / language: single-file HTML/CSS/JS
- Figma source: unavailable — design board used

## Style source
- Visual direction: quiet compact data
- Category trust conventions: real command and dated ledger

## Composition plan
- Hero family: centered launch
- Argument order: promise, proof, install
- Section rhythm: hero, ledger, install
- Shell decisions: sticky header and compact footer
- Signature move: live command artifact
- Content object -> layout: ratio values in a ledger

## Tokens
- Colour mode: golden-angle
- Secondary colour role: accent on CTA and data marks

## Style lock
| Scale | Values |
| --- | --- |
| Spacing | 0, 4, 8, 16 |

## Decisions log
| Decision | Options (recommended marked) | Tradeoffs | Stakes | Chosen | Why others lost |
| --- | --- | --- | --- | --- | --- |
| Ground | dark (recommended) / light | dark fits the tool | clear answer | dark | light adds unrequested surface |

## Open decisions
- none

## Terms
- kit — portable skill folder
EOF
if python3 "$SKILL/scripts/plan_check.py" "$tmp/valid-style.md" --new >"$tmp/goal-check.txt" 2>&1; then
  ok "plan_check accepts a valid STYLE profile with Conversion goal"
else
  bad "plan_check rejected the valid STYLE fixture: $(tail -n 1 "$tmp/goal-check.txt")"
fi
grep -v 'Conversion goal' "$tmp/valid-style.md" > "$tmp/no-goal.md"
if python3 "$SKILL/scripts/plan_check.py" "$tmp/no-goal.md" --new >"$tmp/no-goal-check.txt" 2>&1; then
  bad "plan_check accepts a STYLE profile without a Conversion goal"
else
  ok "plan_check rejects a STYLE profile without a Conversion goal"
  truth "plan_check names the missing Conversion goal" grep -q 'missing Conversion goal' "$tmp/no-goal-check.txt"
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
cat >"$tmp/plain-landing.html" <<'EOF'
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Plain landing</title><style>:root{--ink:#18201f}body{margin:0;color:var(--ink)}.site-header{display:flex}button{min-height:44px} :focus-visible{outline:2px solid var(--ink);outline-offset:3px}</style></head><body data-surface="landing"><header class="site-header"><span>Plain</span></header><main><h1>Plain landing</h1><button type="button">Go</button></main></body></html>
EOF
if python3 "$SKILL/scripts/design_lint.py" "$tmp/plain-landing.html" >"$tmp/plain-lint.txt" 2>&1; then
  bad "design_lint accepts a landing with no sticky header or motion"
else
  ok "design_lint rejects a landing with no sticky header or motion"
  truth "design_lint names the sticky-header rule" grep -q 'quality/sticky-header' "$tmp/plain-lint.txt"
  truth "design_lint names the landing-motion rule" grep -q 'quality/landing-motion' "$tmp/plain-lint.txt"
fi
cat >"$tmp/moving-landing.html" <<'EOF'
<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Moving landing</title><style>:root{--ink:#18201f}body{margin:0;color:var(--ink)}.site-header{display:flex;position:sticky;top:0}button{min-height:44px}@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}h1{animation:rise 500ms ease-out} :focus-visible{outline:2px solid var(--ink);outline-offset:3px}@media (prefers-reduced-motion: reduce){:root *{animation:none;transition:none}}</style></head><body data-surface="landing"><header class="site-header"><span>Moving</span></header><main><h1>Moving landing</h1><button type="button">Go</button></main></body></html>
EOF
if python3 "$SKILL/scripts/design_lint.py" "$tmp/moving-landing.html" >"$tmp/moving-lint.txt" 2>&1; then
  ok "design_lint accepts a sticky animated dark-only landing"
else
  bad "design_lint rejected a sticky animated dark-only landing: $(tail -n 1 "$tmp/moving-lint.txt")"
fi
cat >"$tmp/toggle-landing.html" <<'EOF'
<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Toggle landing</title><style>:root{--ink:#18201f}:root[data-theme="light"]{--ink:#fff}body{margin:0;color:var(--ink)}.site-header{display:flex;position:sticky;top:0}button{min-height:44px}@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}h1{animation:rise 500ms ease-out}:focus-visible{outline:2px solid var(--ink);outline-offset:3px}@media (prefers-reduced-motion: reduce){:root *{animation:none;transition:none}}</style></head><body data-surface="landing"><header class="site-header"><span>Toggle</span><button id="theme-toggle" type="button">Light mode</button></header><main><h1>Toggle landing</h1><button type="button">Go</button></main></body></html>
EOF
if python3 "$SKILL/scripts/design_lint.py" "$tmp/toggle-landing.html" >"$tmp/toggle-lint.txt" 2>&1; then
  bad "design_lint accepts a dark-only landing with a light theme toggle"
else
  ok "design_lint rejects a dark-only landing with a light theme toggle"
  truth "design_lint names the unrequested-theme rule" grep -q 'quality/unrequested-theme' "$tmp/toggle-lint.txt"
fi
cat >"$tmp/stripe-landing.html" <<'EOF'
<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Stripe landing</title><style>:root{--ink:#18201f;--accent:#c8f560}body{margin:0;color:var(--ink)}.site-header{display:flex;position:sticky;top:0}button{min-height:44px}.prompt{border-left:3px solid var(--accent);padding:8px}@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}h1{animation:rise 500ms ease-out}:focus-visible{outline:2px solid var(--ink);outline-offset:3px}@media (prefers-reduced-motion: reduce){:root *{animation:none;transition:none}}</style></head><body data-surface="landing"><header class="site-header"><span>Stripe</span></header><main><h1>Stripe landing</h1><p class="prompt">Prompt copy</p><button type="button">Go</button></main></body></html>
EOF
if python3 "$SKILL/scripts/design_lint.py" "$tmp/stripe-landing.html" >"$tmp/stripe-lint.txt" 2>&1; then
  bad "design_lint accepts a landing with a coloured accent stripe"
else
  ok "design_lint rejects a landing with a coloured accent stripe"
  truth "design_lint names the accent-stripe rule" grep -q 'quality/accent-stripe' "$tmp/stripe-lint.txt"
fi
cat >"$tmp/numbered-landing.html" <<'EOF'
<!doctype html><html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Numbered landing</title><style>:root{--ink:#18201f}body{margin:0;color:var(--ink)}.site-header{display:flex;position:sticky;top:0}button{min-height:44px}@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}h1{animation:rise 500ms ease-out}:focus-visible{outline:2px solid var(--ink);outline-offset:3px}@media (prefers-reduced-motion: reduce){:root *{animation:none;transition:none}}</style></head><body data-surface="landing"><header class="site-header"><span>Numbered</span></header><main><h1>Numbered landing</h1><p class="section-label">05 / Quickstart</p><button type="button">Go</button></main></body></html>
EOF
if python3 "$SKILL/scripts/design_lint.py" "$tmp/numbered-landing.html" >"$tmp/numbered-lint.txt" 2>&1; then
  bad "design_lint accepts a numbered section label"
else
  ok "design_lint rejects a numbered section label"
  truth "design_lint names the numbered-section-label rule" grep -q 'quality/numbered-section-label' "$tmp/numbered-lint.txt"
fi
cat >"$tmp/external-link.html" <<'EOF'
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>External link</title><style>:root{--ink:#18201f}body{margin:0;color:var(--ink)}:focus-visible{outline:2px solid var(--ink);outline-offset:3px}</style></head><body data-surface="landing"><header><span>External</span></header><main><h1>External link</h1><a href="https://example.com">Outside</a></main></body></html>
EOF
if python3 "$SKILL/scripts/design_lint.py" "$tmp/external-link.html" >"$tmp/external-lint.txt" 2>&1; then
  bad "design_lint accepts an external link without target=_blank"
else
  ok "design_lint rejects an external link without target=_blank"
  truth "design_lint names the external-link-target rule" grep -q 'quality/external-link-target' "$tmp/external-lint.txt"
fi
cat >"$tmp/md-landing.html" <<'EOF'
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Moving landing</title><style>:root{--ink:#18201f}body{margin:0;color:var(--ink)}.site-header{display:flex;position:sticky;top:0}button{min-height:44px}@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}h1{animation:rise 500ms ease-out} :focus-visible{outline:2px solid var(--ink);outline-offset:3px}@media (prefers-reduced-motion: reduce){:root *{animation:none;transition:none}}</style></head><body data-surface="landing"><header class="site-header"><span>Moving</span></header><main><h1>Moving landing</h1><a href="../docs/QUICKSTART.md">Quickstart</a><button type="button">Go</button></main></body></html>
EOF
if python3 "$SKILL/scripts/design_lint.py" "$tmp/md-landing.html" >"$tmp/md-lint.txt" 2>&1; then
  bad "design_lint accepts a landing that downloads raw Markdown"
else
  ok "design_lint rejects a landing raw Markdown download link"
  truth "design_lint names the markdown-download rule" grep -q 'quality/markdown-download' "$tmp/md-lint.txt"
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
