#!/bin/sh
# Landing page contract and runtime proof for website/index.html.
# usage: sh tests/landing-page-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
SKILL="$ROOT/skills/product-ui"
PAGE="$ROOT/website/index.html"
EVIDENCE="$ROOT/docs/evidence/landing-page"
pass=0
fail=0

ok()   { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM

truth "landing page exists" test -s "$PAGE"
truth "landing page has one h1" test "$(grep -c '<h1' "$PAGE")" -eq 1
truth "landing page declares dark default mode" grep -q 'data-theme="dark"' "$PAGE"
truth "landing page is dark-only with no alternate theme" sh -c "! grep -q 'data-theme=\"light\"' '$PAGE' && ! grep -q 'theme-toggle' '$PAGE' && ! grep -q 'prefers-color-scheme' '$PAGE' && ! grep -q 'Light mode' '$PAGE'"
truth "landing page declares dark color-scheme and no light color-scheme" sh -c "grep -q 'name=\"color-scheme\" content=\"dark\"' '$PAGE' && ! grep -q 'content=\"dark light\"' '$PAGE'"
truth "landing page has no full-bleed band tokens" sh -c "! grep -q -- '--band-' '$PAGE'"
truth "landing page has no decorative horizontal divider rules" sh -c "! grep -Eq 'border-(top|bottom): *(1|2|3)px solid' '$PAGE'"
truth "landing page uses plain unnumbered section labels" sh -c "! grep -Eq '>0?[0-9]+ *(/|·|\\.) *[A-Za-z]' '$PAGE' && ! grep -q 'step-number' '$PAGE'"
truth "landing quickstart uses spacious equal copy/artifact rows, not a compressed grid" sh -c "grep -q 'quickstart-step { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr))' '$PAGE' && ! grep -q 'repeat(3, minmax(0, 1fr)); gap: 32px' '$PAGE' && grep -q 'quickstart-artifact' '$PAGE'"
truth "landing page declares language and viewport" grep -q '<html lang="en"' "$PAGE"
truth "landing page declares viewport" grep -q 'name="viewport"' "$PAGE"
truth "landing page includes reduced motion support" grep -q 'prefers-reduced-motion' "$PAGE"
truth "landing page includes focus-visible" grep -q ':focus-visible' "$PAGE"
truth "landing page has no card class" sh -c "! grep -qi 'class=\"[^\"]*card' '$PAGE'"
if grep -Eq '<(img|script|link)[^>]+(src|href)="https?://' "$PAGE"; then
  bad "landing page has a remote image or script"
else
  ok "landing page has no remote image or script"
fi
truth "landing page links in-page quickstart" grep -q 'href="#quickstart"' "$PAGE"
truth "landing page embeds the quickstart steps" grep -q 'Five minutes, three runs' "$PAGE"
truth "landing page embeds install list and uninstall commands" sh -c "grep -q 'sh install.sh --list' '$PAGE' && grep -q 'sh install.sh --uninstall' '$PAGE'"
truth "landing page embeds quickstart use-case and troubleshooting data" sh -c "grep -q 'Start with your use case' '$PAGE' && grep -q 'If something is missing' '$PAGE'"
truth "landing page has no raw Markdown download links" sh -c "! grep -Eq 'href=\"[^\"]*\\.md([?#][^\"]*)?\"' '$PAGE'"
truth "landing page embeds the full 41-skill catalog" test "$(grep -c 'class="skill-row"' "$PAGE")" -eq 41
truth "landing page has skill catalog search and filters" sh -c "grep -q 'id=\"skill-search\"' '$PAGE' && grep -q 'id=\"skill-catalog\"' '$PAGE' && grep -q 'data-group=\"review\"' '$PAGE'"
truth "landing page shows sourced skills fact" grep -q '41 plain Markdown skills' "$PAGE"
truth "landing page shows sourced benchmark ratio" grep -q '<td><strong>0.80</strong></td>' "$PAGE"
truth "landing page shows sourced task-two ratio" grep -q '<td><strong>0.65</strong></td>' "$PAGE"
truth "landing page shows sourced adherence result" grep -q '<td><strong>11/11</strong> answered every role</td>' "$PAGE"
truth "landing page shows the directional result disclosure" grep -q 'directional' "$PAGE"
truth "landing page shows the install command" grep -q 'sh install.sh ~/.omp/agent/skills' "$PAGE"
truth "landing page has copy control and no theme toggle" sh -c "grep -q 'id=\"copy-install\"' '$PAGE' && grep -q 'id=\"copy-status\"' '$PAGE' && ! grep -q 'theme-toggle' '$PAGE'"
truth "landing hero primary CTA is Star on GitHub" grep -q 'class="button primary" href="https://github.com/KoZsombat/ai-environment" target="_blank" rel="noopener noreferrer">Star on GitHub' "$PAGE"
truth "landing page links the real GitHub repo from hero, proof, install and footer" test "$(grep -c 'https://github.com/KoZsombat/ai-environment' "$PAGE")" -eq 4
truth "every external link opens in a new tab" sh -c "test \$(grep -c '<a [^>]*href=\"https?://[^>]*>' '$PAGE') -eq \$(grep -c '<a [^>]*href=\"https?://[^>]*target=\"_blank\"' '$PAGE')"
truth "landing style records the GitHub-star conversion goal" sh -c "grep -q 'Conversion goal' '$ROOT/website/STYLE.md' && grep -qi 'star.*GitHub' '$ROOT/website/STYLE.md'"
truth "landing marketing records the GitHub-star conversion action" sh -c "grep -q 'Conversion action' '$ROOT/docs/product-marketing.md' && grep -qi 'GitHub repository' '$ROOT/docs/product-marketing.md'"
truth "landing page names the product in the title" grep -q '<title>ai-environment' "$PAGE"
truth "landing page names the product in the header" grep -q '<span>ai-environment</span>' "$PAGE"
truth "landing style profile exists" test -s "$ROOT/website/STYLE.md"
truth "landing marketing context exists" test -s "$ROOT/docs/product-marketing.md"
truth "new landing logo exists" test -s "$ROOT/website/logo.svg"
truth "new landing logo has a background rectangle" grep -q '<rect' "$ROOT/website/logo.svg"
truth "landing page uses the new logo" grep -q 'src="logo.svg"' "$PAGE"
truth "landing logo appears only in header and footer" test "$(grep -c 'src="logo.svg"' "$PAGE")" -eq 2
truth "landing hero does not repeat the logo" sh -c "! sed -n '/<section class=\"hero\"/,/<\\/section>/p' '$PAGE' | grep -q 'logo.svg'"
truth "landing page declares animated landing surface" grep -q 'data-surface="landing"' "$PAGE"
truth "landing page has a sticky header" sh -c "grep -q 'position: sticky' '$PAGE' && grep -q 'data-sticky-header' '$PAGE' && grep -q '\[data-stuck=\"true\"\]' '$PAGE'"
truth "landing page offsets anchors for the sticky header" sh -c "grep -q 'scroll-padding-top' '$PAGE' && grep -q 'scroll-margin-top' '$PAGE'"
truth "landing page has purposeful animation" sh -c "grep -q '@keyframes rise-in' '$PAGE' && grep -q '@keyframes orbit' '$PAGE' && grep -q 'animation: rise-in' '$PAGE'"
truth "landing page has no coloured accent stripes" sh -c "! grep -Eq 'border-(left|right|top|bottom): *[2-9](px| ) solid.*var\\(--(accent|main|spark)' '$PAGE'"
truth "landing page keeps equal section rhythm (no zero-top section override)" sh -c "! grep -q 'padding-top: 0' '$PAGE'"
truth "landing page has no gradient CSS or transition-all" sh -c "! grep -Eq '(linear|radial)-gradient\\(|transition: *all' '$PAGE'"
truth "local vector backdrop exists" test -s "$ROOT/website/assets/hero-field.svg"
truth "landing page uses the local vector backdrop" grep -q 'assets/hero-field.svg' "$PAGE"
truth "landing page vector backdrop has the art contract" grep -q 'data-art="image"' "$PAGE"
truth "landing page vector backdrop has focal point" grep -q 'data-focal="50% 40%"' "$PAGE"
truth "landing page vector backdrop has contrast declaration" grep -q 'data-contrast="scrim"' "$PAGE"
truth "landing copy council evidence exists" test -s "$EVIDENCE/copy-council.md"
truth "landing loop-end council evidence exists" test -s "$EVIDENCE/council.md"
truth "landing render evidence exists" test -s "$EVIDENCE/ui-check/desktop-dark.png"
truth "landing mobile evidence exists" test -s "$EVIDENCE/ui-check/mobile-dark.png"
truth "landing render log exists" test -s "$EVIDENCE/render.txt"
truth "landing render log records desktop proof" grep -q 'desktop 1440x900 dark: ok' "$EVIDENCE/render.txt"
truth "landing render log records mobile proof" grep -q 'mobile 390x844 dark: ok' "$EVIDENCE/render.txt"
truth "landing has no light render evidence in a dark-only brief" sh -c "! test -e '$EVIDENCE/render-light.txt' && ! test -e '$EVIDENCE/ui-check/desktop-light.png' && ! test -e '$EVIDENCE/ui-check/mobile-light.png'"
truth "landing interaction proof exists" test -s "$EVIDENCE/interactions.txt"

if python3 "$SKILL/scripts/brand_check.py" "$ROOT/website/logo.svg" >"$tmp/brand.txt" 2>&1; then
  ok "brand_check passes the landing logo"
  truth "brand_check reports OK" grep -q 'brand_check: OK' "$tmp/brand.txt"
else
  bad "brand_check failed: $(tail -n 1 "$tmp/brand.txt")"
fi

if python3 "$SKILL/scripts/plan_check.py" "$ROOT/website/STYLE.md" --new >"$tmp/plan.txt" 2>&1; then
  ok "plan_check accepts the landing style profile"
  truth "plan_check reports OK" grep -q 'plan_check: OK' "$tmp/plan.txt"
else
  bad "plan_check failed: $(tail -n 1 "$tmp/plan.txt")"
fi

if python3 "$SKILL/scripts/design_lint.py" "$PAGE" >"$tmp/lint.txt" 2>&1; then
  ok "design_lint passes the landing page"
  truth "design_lint reports zero failures" grep -q '0 failures' "$tmp/lint.txt"
  truth "design_lint reports zero warnings" grep -q '0 warnings' "$tmp/lint.txt"
else
  bad "design_lint failed: $(tail -n 1 "$tmp/lint.txt")"
fi

has_chrome() {
  [ -n "${CHROME_PATH:-}" ] && [ -x "$CHROME_PATH" ] && return 0
  [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ] && return 0
  command -v google-chrome >/dev/null 2>&1 || command -v chromium >/dev/null 2>&1 || command -v chromium-browser >/dev/null 2>&1
}

if command -v bun >/dev/null 2>&1 && has_chrome; then
  if bun "$SKILL/scripts/check.mjs" "$PAGE" --scheme dark --flows "$ROOT/tests/landing-flow.json" --out "$tmp/ui" >"$tmp/check.txt" 2>&1; then
    ok "landing page renders at 1440 and 390 with flow proof"
    truth "desktop 1440x900 dark passes" grep -q 'desktop 1440x900 dark: ok' "$tmp/check.txt"
    truth "mobile 390x844 dark passes" grep -q 'mobile 390x844 dark: ok' "$tmp/check.txt"
    truth "landing motion/filter flow passes" grep -q 'flow landing motion and controls: ok' "$tmp/check.txt"
    truth "desktop proof PNG is produced" test -s "$tmp/ui/desktop-dark.png"
    truth "mobile proof PNG is produced" test -s "$tmp/ui/mobile-dark.png"
  else
    bad "landing render failed: $(tail -n 1 "$tmp/check.txt")"
  fi
else
  printf 'skip  landing live render skipped: bun or Chrome not installed; committed render evidence checked above\n'
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
