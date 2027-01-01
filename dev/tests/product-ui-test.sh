#!/bin/sh
# product-ui contract and runtime proof: open prototype workflow, floor/taste lint, tokens, art, assets, critique, browser proof.
# usage: sh dev/tests/product-ui-test.sh

set -u
export PYTHONDONTWRITEBYTECODE=1

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SKILL="$ROOT/skills/product-ui"
FIX="$ROOT/dev/tests/fixtures/product-ui"
pass=0
fail=0

ok()   { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM

# Front door, budgets, attribution and links.
truth "product-ui exists" test -f "$SKILL/SKILL.md"
desc=$(sed -n 's/^description: *//p' "$SKILL/SKILL.md" | head -n 1)
words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
truth "product-ui description is compact ($words words)" test "$words" -le 35
body_lines=$(awk 'BEGIN { n = 0 } /^---$/ { n++; if (n == 2) { print NR + 1; exit } }' "$SKILL/SKILL.md" | xargs -I{} awk -v s={} 'NR >= s' "$SKILL/SKILL.md" | wc -l | tr -d ' ')
truth "product-ui body is compact ($body_lines lines, target <=150)" test "$body_lines" -le 150
truth "product-ui names its upstream draft" grep -q 'KoZsombat/design-skill' "$SKILL/SKILL.md"
truth "product-ui names the source commit" grep -q 'e938069' "$SKILL/SKILL.md"
grep '^Related:' "$SKILL/SKILL.md" >"$tmp/related"
if awk '{ line=$0; sub(/^Related:[ \t]*/, "", line); n=split(line, c, ","); for (i=1; i<=n; i++) { sub(/^[ \t]+/, "", c[i]); sub(/[ \t]+$/, "", c[i]); if (c[i] !~ /^`[A-Za-z0-9_.-]+` \(fallback: [^)]+\)$/) exit 1 } exit (n >= 5 ? 0 : 1) }' "$tmp/related"; then
  ok "product-ui has a Related line with five fallback clauses"
else
  bad "product-ui Related line is missing fallback clauses"
fi
truth "Related names the handoff skills" sh -c "grep -q 'grill-me' '$tmp/related' && grep -q 'marketing-council' '$tmp/related' && grep -q 'humanizer' '$tmp/related' && grep -q 'browser-verify' '$tmp/related' && grep -q 'verify' '$tmp/related'"
truth "product-ui links all thirteen references" sh -c "for f in direction systems craft slop research workflow art fonts motion critique surfaces production design-system; do grep -q \"references/\$f.md\" '$SKILL/SKILL.md' || exit 1; done"
truth "product-ui links all thirteen tools" sh -c "for f in design_lint.py check.mjs tokens.py art.py fonts.py scaffold.py design_board.py render_asset.py assets_check.py critique.py inspect_styles.py shot.py design_system.py; do grep -q \"scripts/\$f\" '$SKILL/SKILL.md' || exit 1; done"
truth "product-ui links the reusable UI kit assets" sh -c "grep -q 'assets/components.css' '$SKILL/SKILL.md' && grep -q 'assets/interactions.js' '$SKILL/SKILL.md'"

# Exact modular file set: required files present, obsolete prescriptive files gone.
cat >"$tmp/expected" <<'EOF'
SKILL.md
assets/components.css
assets/interactions.js
fixtures/art/bakery-editorial.svg
fixtures/art/developer-tool.svg
fixtures/art/fintech-data-app.svg
fixtures/art/game-playful.svg
fixtures/art/saas-dashboard.svg
fixtures/briefs/bakery-editorial.json
fixtures/briefs/developer-tool.json
fixtures/briefs/fintech-data-app.json
fixtures/briefs/game-playful.json
fixtures/briefs/saas-dashboard.json
references/art.md
references/craft.md
references/critique.md
references/design-system.md
references/direction.md
references/fonts.md
references/motion.md
references/production.md
references/research.md
references/slop.md
references/surfaces.md
references/systems.md
references/workflow.md
scripts/art.py
scripts/assets_check.py
scripts/check.mjs
scripts/critique.py
scripts/design_board.py
scripts/design_lint.py
scripts/design_system.py
scripts/fonts.py
scripts/inspect_styles.py
scripts/render_asset.py
scripts/scaffold.py
scripts/shot.py
scripts/tokens.py
EOF
sort -o "$tmp/expected" "$tmp/expected"
(cd "$SKILL" && find . -type f ! -path '*/__pycache__/*' ! -name '*.pyc' | sed 's|^\./||' | sort) >"$tmp/actual"
truth "product-ui holds exactly the expected modular file set" diff -u "$tmp/expected" "$tmp/actual"

obsolete=0
for f in BUILD.md references/figma.md references/checklist.md references/verification.md references/brand-mark.md references/stacks.md references/mobile.md references/devices.md references/details.md references/premium.md references/styles.md references/brands.md references/landing-references.md references/ai-startups.md references/art-backdrops.md references/extract-taste.md references/feedback-loop.md references/multi-page.md references/components.md references/design-system-loop.md scripts/palette.py scripts/plan_check.py scripts/figma_handoff.py scripts/brand_check.py assets/pixel-life.js assets/tokens.css assets/details.css assets/STYLE.template.md assets/feedback.js; do
  if [ -e "$SKILL/$f" ]; then obsolete=$((obsolete + 1)); printf '      still present: %s\n' "$f"; fi
done
truth "obsolete prescriptive product-ui files are deleted" test "$obsolete" -eq 0
truth "no style-specific legacy assets or preset variant names remain" sh -c "! grep -RqE 'pixel-life|wind-sway|wind-leaves|art-drift|VARIANTS|Direct and clean|Editorial and spacious|Centred and bold' '$SKILL'"
truth "reusable UI kit assets lint clean" python3 "$SKILL/scripts/design_lint.py" "$SKILL/assets" --strict

# Workflow and reference keywords.
truth "workflow covers fast/deep intake, prototype-only contract, tools, critique and handoff" sh -c "grep -q 'Default to fast intake' '$SKILL/references/workflow.md' && grep -q 'grill-me' '$SKILL/references/workflow.md' && grep -q 'structured question form' '$SKILL/references/workflow.md' && grep -q 'inspect_styles.py' '$SKILL/references/workflow.md' && grep -q 'DESIGN.md' '$SKILL/references/workflow.md' && grep -q 'style-profile' '$SKILL/references/workflow.md' && grep -q 'tokens.py' '$SKILL/references/workflow.md' && grep -q 'art.py' '$SKILL/references/workflow.md' && grep -q 'asset ladder' '$SKILL/references/workflow.md' && grep -q 'assets/manifest.json' '$SKILL/references/workflow.md' && grep -q 'assets_check.py' '$SKILL/references/workflow.md' && grep -q 'scaffold.py' '$SKILL/references/workflow.md' && grep -q 'design_board.py' '$SKILL/references/workflow.md' && grep -q 'prototype/index.html' '$SKILL/references/workflow.md' && grep -q 'critique.py' '$SKILL/references/workflow.md' && grep -q 'check.mjs' '$SKILL/references/workflow.md' && grep -q -- '--json' '$SKILL/references/workflow.md' && grep -q -- '--frames' '$SKILL/references/workflow.md' && grep -q 'loop copies the approved design' '$SKILL/references/workflow.md' && grep -q 'does not build the production stack' '$SKILL/references/workflow.md'"
truth "SKILL states the open prototype contract, floor/taste split and all modules" sh -c "grep -q 'fast mode' '$SKILL/SKILL.md' && grep -q 'grill-me' '$SKILL/SKILL.md' && grep -q 'prototype/index.html' '$SKILL/SKILL.md' && grep -q 'loop copies the approved design' '$SKILL/SKILL.md' && grep -q 'style-profile' '$SKILL/SKILL.md' && grep -qi 'floor' '$SKILL/SKILL.md' && grep -qi 'taste' '$SKILL/SKILL.md' && grep -q 'tokens.py' '$SKILL/SKILL.md' && grep -q 'art.py' '$SKILL/SKILL.md' && grep -q 'assets_check.py' '$SKILL/SKILL.md' && grep -q 'critique.py' '$SKILL/SKILL.md' && grep -q 'inspect_styles.py' '$SKILL/SKILL.md' && grep -q 'shot.py' '$SKILL/SKILL.md' && grep -q 'design_system.py' '$SKILL/SKILL.md' && grep -q 'motion.md' '$SKILL/SKILL.md' && grep -q 'critique.md' '$SKILL/SKILL.md' && grep -q 'surfaces.md' '$SKILL/SKILL.md' && grep -q 'production.md' '$SKILL/SKILL.md' && grep -q 'design-system.md' '$SKILL/SKILL.md' && grep -q 'final' '$SKILL/SKILL.md' && grep -q 'no site exemplars, presets, style-specific assets or borrowed galleries' '$SKILL/SKILL.md' && grep -q 'never copy logos, illustrations, copy, layouts or proprietary assets' '$SKILL/SKILL.md'"
truth "product-ui intake uses grill-me via the host ask form and keeps a one-batch fallback" sh -c "grep -Fq '\`ask\` tool' '$SKILL/SKILL.md' && grep -Fq 'structured question form' '$SKILL/SKILL.md' && grep -Fq 'never print a numbered block' '$SKILL/SKILL.md' && grep -Fq '\`ask\` tool' '$SKILL/references/workflow.md' && grep -Fq 'structured question form' '$SKILL/references/workflow.md' && grep -Fq 'one numbered batch' '$SKILL/references/workflow.md' && grep -Fq '\`ask\` tool' '$SKILL/references/direction.md' && grep -Fq 'structured question form' '$SKILL/references/direction.md'"
truth "direction reference covers fast/deep intake, presets ban, references, coaching, worksheet and DESIGN.md fields" sh -c "grep -q 'Fast mode (default)' '$SKILL/references/direction.md' && grep -q 'Intake: fast' '$SKILL/references/direction.md' && grep -q 'Intake: deep' '$SKILL/references/direction.md' && grep -q 'Offer ideas without presets' '$SKILL/references/direction.md' && grep -q 'Reference mining' '$SKILL/references/direction.md' && grep -q 'Prompt coaching' '$SKILL/references/direction.md' && grep -q 'Brand worksheet' '$SKILL/references/direction.md' && grep -q 'Positioning sentence' '$SKILL/references/direction.md' && grep -q 'Directions considered' '$SKILL/references/direction.md' && grep -q 'Assumptions' '$SKILL/references/direction.md' && grep -q 'Critique' '$SKILL/references/direction.md' && grep -q 'style-profile' '$SKILL/references/direction.md' && grep -qi 'never offer a preset menu' '$SKILL/references/direction.md'"
truth "systems reference covers floor/taste, type, radius preference, motion module, disclosures, full-bleed and a11y/perf" sh -c "grep -q 'Floor versus style profile' '$SKILL/references/systems.md' && grep -q 'Typography' '$SKILL/references/systems.md' && grep -q '4, 8, 12, 16, 24, 32, 48, 64, 96' '$SKILL/references/systems.md' && grep -q 'One corner radius per page' '$SKILL/references/systems.md' && grep -q -- '--radius' '$SKILL/references/systems.md' && grep -q 'No leading dot bullets' '$SKILL/references/systems.md' && grep -q 'motion.md' '$SKILL/references/systems.md' && grep -q 'quality/reduced-motion-js' '$SKILL/references/systems.md' && grep -q 'data-bleed=\"full\"' '$SKILL/references/systems.md' && grep -q 'collapse the padding too' '$SKILL/references/systems.md' && grep -q '60% background' '$SKILL/references/systems.md' && grep -qi 'one primary button per view' '$SKILL/references/systems.md' && grep -q 'tokens.py' '$SKILL/references/systems.md' && grep -q -- '--tailwind' '$SKILL/references/systems.md' && grep -q 'Core Web Vitals' '$SKILL/references/systems.md' && grep -q '24×24' '$SKILL/references/systems.md' && grep -q '200% zoom' '$SKILL/references/systems.md'"
truth "craft reference covers UX heuristics, retention ethics, copy, manifest and ship checklist" sh -c "grep -q 'Jakob' '$SKILL/references/craft.md' && grep -q 'Hick' '$SKILL/references/craft.md' && grep -q 'Peak-end' '$SKILL/references/craft.md' && grep -q 'Digital Fairness' '$SKILL/references/craft.md' && grep -q 'Page order' '$SKILL/references/craft.md' && grep -q 'Ship checklist' '$SKILL/references/craft.md' && grep -q 'logo-swap test' '$SKILL/references/craft.md' && grep -q 'radius preference' '$SKILL/references/craft.md' && grep -q 'assets/manifest.json' '$SKILL/references/craft.md' && grep -q 'assets_check.py' '$SKILL/references/craft.md' && grep -q 'Floor lint clean' '$SKILL/references/craft.md' && grep -q 'every.*item in both directions' '$SKILL/references/craft.md'"
truth "slop reference separates floor from taste, machine checks from manual judgment and cites sources" sh -c "grep -q 'Floor vs taste profile' '$SKILL/references/slop.md' && grep -q 'Machine-checkable' '$SKILL/references/slop.md' && grep -q 'Manual judgment' '$SKILL/references/slop.md' && grep -q 'https://' '$SKILL/references/slop.md' && grep -q 'design-allow' '$SKILL/references/slop.md' && grep -q '57%' '$SKILL/references/slop.md' && grep -q 'token/spacing-scale' '$SKILL/references/slop.md' && grep -q 'slop/dot-marker' '$SKILL/references/slop.md' && grep -q 'token/radius-scale' '$SKILL/references/slop.md' && grep -q 'quality/reduced-motion-js' '$SKILL/references/slop.md'"
truth "research reference carries research, library, handoff and Web Vitals gates without stack catalogue" sh -c "grep -q 'Anti Web Slop' '$SKILL/references/research.md' && grep -q 'WCAG 2.2' '$SKILL/references/research.md' && grep -q 'Digital Fairness' '$SKILL/references/research.md' && grep -q 'Core Web Vitals' '$SKILL/references/research.md' && grep -q 'LCP ≤2.5s' '$SKILL/references/research.md' && grep -q 'Maintenance' '$SKILL/references/research.md' && grep -q 'Token fit' '$SKILL/references/research.md' && grep -q 'humanizer' '$SKILL/references/research.md' && grep -q 'JSON-LD' '$SKILL/references/research.md' && grep -q 'AI-startup logo and art-medium research' '$SKILL/references/research.md' && grep -q '74%' '$SKILL/references/research.md' && grep -q 'No starter stack catalogue' '$SKILL/references/research.md' && ! grep -q 'BamboUI' '$SKILL/references/research.md'"
truth "art reference covers asset ladder, manifest/checker, honest procedural limits and brand mark standard" sh -c "grep -q 'Asset ladder' '$SKILL/references/art.md' && grep -q 'no motif or style allowlist' '$SKILL/references/art.md' && grep -q 'assets/manifest.json' '$SKILL/references/art.md' && grep -q 'assets_check.py' '$SKILL/references/art.md' && grep -q 'Honest limits of the procedural fallback' '$SKILL/references/art.md' && grep -q 'Brand mark standard' '$SKILL/references/art.md' && grep -q 'favicon' '$SKILL/references/art.md' && grep -q 'assets_check.py' '$SKILL/references/art.md' && ! grep -qiE 'pixel-life|wind|leaves|painterly|watercolor' '$SKILL/references/art.md'"
truth "motion reference is principle-based with a reduced-motion path and frame proof, no canned menu" sh -c "grep -q 'Choose the technique from constraints' '$SKILL/references/motion.md' && grep -q 'Performance budget' '$SKILL/references/motion.md' && grep -q 'Reduced-motion path' '$SKILL/references/motion.md' && grep -q 'quality/reduced-motion-js' '$SKILL/references/motion.md' && grep -q -- '--frames' '$SKILL/references/motion.md' && grep -q -- '--json' '$SKILL/references/motion.md' && grep -q 'no preset templates' '$SKILL/references/motion.md' && ! grep -qiE 'wind|bamboo|pixel-life|pixel-art|pixel' '$SKILL/references/motion.md'"
truth "critique reference covers rubric, capture, deterministic proxies and the fix-two loop" sh -c "grep -q 'Rubric' '$SKILL/references/critique.md' && grep -q 'Capture protocol' '$SKILL/references/critique.md' && grep -q 'Deterministic proxies' '$SKILL/references/critique.md' && grep -q 'Loop' '$SKILL/references/critique.md' && grep -q 'taste score' '$SKILL/references/critique.md' && grep -qi 'fix the two worst' '$SKILL/references/critique.md'"
truth "restored surfaces/production/design-system references are principle-based modules" sh -c "grep -q 'Onboarding and sign-up' '$SKILL/references/surfaces.md' && grep -q 'Checkout and payments' '$SKILL/references/surfaces.md' && grep -q 'AI chat and agent interfaces' '$SKILL/references/surfaces.md' && grep -q 'Semantics and access' '$SKILL/references/production.md' && grep -q 'Failure probes' '$SKILL/references/production.md' && grep -q 'Feedback ledger and resolve loop' '$SKILL/references/design-system.md' && grep -q 'Handoff' '$SKILL/references/design-system.md' && grep -q 'design_system.py' '$SKILL/references/design-system.md' && grep -q 'tokens.py' '$SKILL/references/design-system.md'"

# Fixtures exist.
truth "bad slop/a11y/style fixture exists" test -f "$FIX/bad.html"
truth "clean fixture exists" test -f "$FIX/clean.html"
truth "clean fixture mark exists" test -f "$FIX/mark.svg"
truth "taste-only fixture exists" test -f "$FIX/taste.html"
truth "unguarded JS motion fixture exists" test -f "$FIX/motion-loop.html"

# Deterministic lint: bad fixture fails the expected rule ids.
if python3 "$SKILL/scripts/design_lint.py" "$FIX/bad.html" >"$tmp/bad.txt" 2>&1; then
  bad "design_lint accepts the bad fixture"
else
  ok "design_lint rejects the bad slop/a11y/style fixture"
fi
for rule in slop/gradient-text slop/glass slop/purple slop/transition-all slop/hover-scale slop/pulse slop/eyebrow slop/uppercase slop/tiny-text slop/emoji slop/fake-stat slop/unsourced-proof slop/placeholder-copy slop/buzzwords slop/fake-urgency slop/confirmshaming slop/prechecked-upsell slop/streak-guilt slop/middle-dot slop/dot-marker copy/manual-break copy/generic-button quality/clickable-div quality/img-alt quality/unnamed-control quality/full-bleed-padded quality/lang quality/title quality/viewport quality/focus quality/reduced-motion slop/outline-none quality/meta-description quality/social-meta quality/heading-order type/body-size type/family-count type/input-size type/line-height token/weight-scale token/type-scale token/spacing-scale token/radius-scale token/shadow-levels token/raw-color motion/duration-long motion/ease-in motion/layout-prop form/autocomplete color/multiple-primary; do
  if grep -q " $rule" "$tmp/bad.txt"; then
    ok "bad fixture hits $rule"
  else
    bad "bad fixture misses $rule"
  fi
done

# Clean fixture passes with zero failures and zero warnings.
if python3 "$SKILL/scripts/design_lint.py" "$FIX/clean.html" >"$tmp/clean.txt" 2>&1; then
  ok "design_lint accepts the clean fixture"
  truth "clean fixture reports zero failures" grep -q '0 failures' "$tmp/clean.txt"
  truth "clean fixture reports zero warnings" grep -q '0 warnings' "$tmp/clean.txt"
else
  bad "design_lint rejects the clean fixture: $(tail -n 1 "$tmp/clean.txt")"
fi

# Floor vs taste: taste-only fixture warns by default, fails under strict/profile; floor stays unwaivable.
cat >"$tmp/DESIGN.strict.md" <<'EOF'
style-profile: strict
EOF
cat >"$tmp/DESIGN.standard.md" <<'EOF'
style-profile: standard
EOF
if python3 "$SKILL/scripts/design_lint.py" "$FIX/taste.html" >"$tmp/taste.txt" 2>&1; then
  ok "taste-only fixture passes default lint"
  truth "taste fixture has zero failures" grep -q '0 failures' "$tmp/taste.txt"
  for rule in slop/gradient-text slop/pulse slop/transition-all slop/hover-scale slop/middle-dot slop/dot-marker copy/manual-break token/radius-scale; do
    if grep -q " $rule" "$tmp/taste.txt" && grep -q "warn .* $rule" "$tmp/taste.txt" 2>/dev/null; then
      ok "taste rule is a warning: $rule"
    elif grep -q " $rule" "$tmp/taste.txt"; then
      ok "taste rule reported (warn by default): $rule"
    else
      bad "taste fixture misses $rule"
    fi
  done
else
  bad "design_lint rejects the taste-only fixture by default: $(tail -n 1 "$tmp/taste.txt")"
fi
if python3 "$SKILL/scripts/design_lint.py" "$FIX/taste.html" --strict >"$tmp/taste-strict.txt" 2>&1; then
  bad "design_lint --strict accepted the taste fixture"
else
  ok "design_lint --strict fails the taste fixture"
fi
if python3 "$SKILL/scripts/design_lint.py" "$FIX/taste.html" --style "$tmp/DESIGN.strict.md" >"$tmp/taste-style.txt" 2>&1; then
  bad "design_lint style-profile strict accepted the taste fixture"
else
  ok "design_lint style-profile strict fails the taste fixture"
fi
if python3 "$SKILL/scripts/design_lint.py" "$FIX/taste.html" --style "$tmp/DESIGN.standard.md" >"$tmp/taste-std.txt" 2>&1; then
  ok "design_lint style-profile standard keeps taste as warnings"
else
  bad "design_lint style-profile standard failed the taste fixture: $(tail -n 1 "$tmp/taste-std.txt")"
fi
if python3 "$SKILL/scripts/design_lint.py" "$FIX/motion-loop.html" >"$tmp/motion-loop.txt" 2>&1; then
  bad "design_lint accepted an unguarded requestAnimationFrame/setInterval loop"
else
  ok "design_lint rejects an unguarded JS motion loop"
fi
truth "motion-loop fixture fails only quality/reduced-motion-js" sh -c "grep -q 'quality/reduced-motion-js' '$tmp/motion-loop.txt' && grep -q '1 failures' '$tmp/motion-loop.txt'"

# design-allow suppresses a deliberate non-floor exception; floor rules stay enforced even with --allow.
cat >"$tmp/allow.html" <<'EOF'
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Allow check</title>
<meta name="description" content="Allow check description.">
<meta property="og:title" content="Allow check"><meta property="og:description" content="Allow check description."><meta property="og:image" content="mark.svg"><meta name="twitter:card" content="summary">
<style>
:root{--ink:#18201f;--accent:#0b5d4f}
body{margin:0;color:var(--ink);font-size:16px}
/* design-allow: slop/gradient-text deliberate brand wordmark */
.mark{background-clip:text;color:transparent}
:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
@media (prefers-reduced-motion: reduce){*{transition:none!important;animation:none!important}}
</style></head><body><main><h1>Allow check</h1><p>Plain copy.</p></main></body></html>
EOF
if python3 "$SKILL/scripts/design_lint.py" "$tmp/allow.html" --strict >"$tmp/allow.txt" 2>&1; then
  ok "design-allow suppresses a deliberate taste warning even under strict"
  truth "allowed rule is not reported" sh -c "! grep -q 'slop/gradient-text' '$tmp/allow.txt'"
else
  bad "design-allow did not suppress the allowed rule: $(tail -n 1 "$tmp/allow.txt")"
fi
sed 's/<html lang="en">/<html>/' "$tmp/allow.html" >"$tmp/floor.html"
if python3 "$SKILL/scripts/design_lint.py" "$tmp/floor.html" --allow quality/lang >"$tmp/floor.txt" 2>&1; then
  bad "design_lint waived the accessibility floor"
else
  ok "design_lint refuses to waive the accessibility floor with --allow"
fi
truth "floor failure name is reported" grep -q 'quality/lang' "$tmp/floor.txt"

# Token generator: contrast-checked semantic CSS, requested mode only, tailwind/tonal bridges.
if python3 "$SKILL/scripts/tokens.py" --main "#0b5d4f" --out "$tmp/tokens.css" >"$tmp/tokout.txt" 2>"$tmp/tokerr.txt"; then
  ok "tokens.py derives tokens from user main colour"
  truth "tokens report all contrast pairs ok" grep -q '16/16 contrast pairs ok' "$tmp/tokerr.txt"
  truth "tokens include spacing scale" grep -q -- '--space-4: 16px;' "$tmp/tokens.css"
  truth "tokens include one page radius" grep -q -- '--radius: 12px;' "$tmp/tokens.css"
  truth "tokens emit no second radius scale" sh -c "! grep -q -- '--radius-md' '$tmp/tokens.css'"
  truth "tokens include semantic colour roles and ui source aliases" sh -c "grep -q -- '--color-action:' '$tmp/tokens.css' && grep -q -- '--ui-action:' '$tmp/tokens.css' && grep -q -- '--color-action: var(--ui-action);' '$tmp/tokens.css'"
  truth "tokens include motion tokens" grep -q -- '--motion-duration-enter:' "$tmp/tokens.css"
else
  bad "tokens.py failed on a valid main colour: $(cat "$tmp/tokerr.txt")"
fi
if python3 "$SKILL/scripts/tokens.py" --main "#0b5d4f" --mode dark --out "$tmp/dark.css" >/dev/null 2>&1; then
  ok "tokens.py supports dark-only mode"
  truth "dark-only tokens emit no prefers-color-scheme media rule" sh -c "! grep -q '@media (prefers-color-scheme' '$tmp/dark.css'"
  truth "dark-only tokens declare dark-only note" grep -q 'Dark-only' "$tmp/dark.css"
else
  bad "tokens.py failed on dark-only mode"
fi
if python3 "$SKILL/scripts/tokens.py" --main "not-a-colour" --out "$tmp/bad.css" >/dev/null 2>&1; then
  bad "tokens.py accepted an invalid colour"
else
  ok "tokens.py rejects an invalid colour"
fi
if python3 "$SKILL/scripts/tokens.py" --main "#12345" --out "$tmp/bad.css" >/dev/null 2>&1; then
  bad "tokens.py accepted a malformed five-digit hex colour"
else
  ok "tokens.py rejects a malformed five-digit hex colour"
fi
if python3 "$SKILL/scripts/tokens.py" --main "#0b5d4f" --mode light --tailwind >"$tmp/tw.css" 2>"$tmp/tw.err"; then
  ok "tokens.py emits a Tailwind v4 theme bridge"
  truth "tailwind bridge uses @theme inline and non-cyclic ui source variables" sh -c "grep -q '@theme inline' '$tmp/tw.css' && grep -q -- '--color-bg: var(--ui-bg);' '$tmp/tw.css' && ! grep -q -- '--color-bg: var(--color-bg)' '$tmp/tw.css' && grep -q '8/8 contrast pairs ok' '$tmp/tw.err'"
else
  bad "tokens.py --tailwind failed: $(cat "$tmp/tw.err")"
fi
if python3 "$SKILL/scripts/tokens.py" --main "#0b5d4f" --mode light --tonal --json >"$tmp/tonal.json" 2>"$tmp/tonal.err"; then
  ok "tokens.py emits a same-hue tonal set"
  truth "tonal JSON records tonal accent rule and tones" sh -c "grep -q '\"accent_rule\": \"tonal' '$tmp/tonal.json' && grep -q '\"tone-light\"' '$tmp/tonal.json' && grep -q '\"tone-dark\"' '$tmp/tonal.json'"
else
  bad "tokens.py --tonal failed: $(cat "$tmp/tonal.err")"
fi
if python3 "$SKILL/scripts/tokens.py" --main "#0b5d4f" --json --tailwind >/dev/null 2>&1; then
  bad "tokens.py combined --json and --tailwind"
else
  ok "tokens.py rejects --json with --tailwind"
fi

# Free deterministic procedural art/mark generator and checker (no fixed motif/style menu).
cat >"$tmp/art.json" <<'EOF'
{"prompt":"quiet botanical dusk with a red kite over dunes","palette":["#0B5D4F","#F4EDE1","#D6B992","#081213"],"composition":"horizon","density":"medium","style":"watercolor grain soft","seed":7}
EOF
if python3 "$SKILL/scripts/art.py" backdrop --brief "$tmp/art.json" --out "$tmp/art" --seeds 1,2 >"$tmp/art-out.txt" 2>"$tmp/art-err.txt"; then
  ok "art.py generates a procedural backdrop from arbitrary brief words and seeds"
  truth "two distinct backdrop seeds and meta emitted" sh -c "test -f '$tmp/art/backdrop-1.svg' && test -f '$tmp/art/backdrop-2.svg' && test -f '$tmp/art/meta.json'"
  truth "backdrop is deterministic (same input same bytes)" sh -c "h1=\$(sha256sum '$tmp/art/backdrop-1.svg' | cut -d' ' -f1); python3 '$SKILL/scripts/art.py' backdrop --brief '$tmp/art.json' --out '$tmp/art2' --seed 1 >/dev/null 2>&1; h2=\$(sha256sum '$tmp/art2/backdrop-1.svg' | cut -d' ' -f1); test \"\$h1\" = \"\$h2\""
  truth "backdrop is text-free and remote-free with no style filters" sh -c "! grep -qE '<text|<image|href=\"http|src=\"http|feTurbulence' '$tmp/art/backdrop-1.svg'"
  truth "backdrop meta records procedural source, license, origin and dimensions" python3 -c "import json; a=json.load(open('$tmp/art/meta.json'))['assets'][0]; assert a['source']=='procedural' and a['license'] and a['origin'] and a['width']==1440 and a['height']==640 and 'pixel' not in a, a"
  truth "backdrop passes art.py check" python3 "$SKILL/scripts/art.py" check "$tmp/art/backdrop-1.svg" --kind backdrop
  cat >"$tmp/art-weird.json" <<'EOF'
{"prompt":"zxqv blorp seven unlikely words","palette":["#55605c","#f7f5ef"],"composition":"radial","density":"sparse","seed":3}
EOF
  if python3 "$SKILL/scripts/art.py" backdrop --brief "$tmp/art-weird.json" --out "$tmp/art-weird" --seed 3 >/dev/null 2>&1; then
    truth "arbitrary brief words produce a deterministic backdrop with a different seed signature" sh -c "test -f '$tmp/art-weird/backdrop-3.svg' && ! cmp -s '$tmp/art/backdrop-1.svg' '$tmp/art-weird/backdrop-3.svg'"
    truth "weird brief backdrop passes art.py check" python3 "$SKILL/scripts/art.py" check "$tmp/art-weird/backdrop-3.svg" --kind backdrop
  else
    bad "art.py failed on arbitrary brief words"
  fi
else
  bad "art.py backdrop failed: $(cat "$tmp/art-err.txt")"
fi
cat >"$tmp/brand.json" <<'EOF'
{"name":"Field Notes","idea":"folded page and green corner","prompt":"loop and proof","palette":["#0B5D4F","#F4EDE1","#D6B992","#081213"],"seed":4}
EOF
if python3 "$SKILL/scripts/art.py" mark --brief "$tmp/brand.json" --out "$tmp/mark.svg" >"$tmp/mark-out.txt" 2>"$tmp/mark-err.txt"; then
  ok "art.py generates a brand mark"
  truth "brand mark passes art.py check" python3 "$SKILL/scripts/art.py" check "$tmp/mark.svg"
  truth "brand mark has accessible name" sh -c "grep -q 'role=\"img\"' '$tmp/mark.svg' && grep -q 'aria-label=' '$tmp/mark.svg' && grep -q '<title>' '$tmp/mark.svg'"
  truth "brand mark is one flat ink colour on transparent canvas" test "$(grep -o '#[0-9A-Fa-f]\{6\}' "$tmp/mark.svg" | sort -u | wc -l | tr -d ' ')" = "1"
else
  bad "art.py mark failed: $(cat "$tmp/mark-err.txt")"
fi
cat >"$tmp/generic.svg" <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" role="img" aria-label="Generic check"><title>Generic check</title><rect width="96" height="96" fill="#2563eb"/><path d="M 20 50 L 40 70 L 80 25" fill="none" stroke="#ffffff" stroke-width="8"/></svg>
EOF
if python3 "$SKILL/scripts/art.py" check "$tmp/generic.svg" >/dev/null 2>&1; then
  bad "art.py check accepted a generic badge mark"
else
  ok "art.py check rejects a generic badge mark"
fi

# Logo package: subject-driven mark, wordmark, lockup and favicon.
if python3 "$SKILL/scripts/art.py" logo --brief "$tmp/brand.json" --out "$tmp/brand" >"$tmp/logo-out.txt" 2>"$tmp/logo-err.txt"; then
  ok "art.py logo builds a complete brand package"
  truth "logo package emits mark, favicon, wordmark, lockup and meta" sh -c "for f in mark.svg favicon.svg wordmark.svg logo.svg meta.json; do test -f '$tmp/brand/'\$f || exit 1; done"
  truth "logo meta lists every asset with source, license, origin, dimensions and alt" python3 -c "import json; m=json.load(open('$tmp/brand/meta.json')); assert set(m['files'])=={'mark.svg','wordmark.svg','logo.svg','favicon.svg'}; [(_ for _ in ()).throw(AssertionError(a)) for a in m['assets'].values() if not (a.get('source') and a.get('license') and a.get('origin') and a.get('width') and a.get('height') and 'alt' in a)]"
  truth "favicon has a rounded contrasting background tile" sh -c "grep -q 'rx=' '$tmp/brand/favicon.svg' && python3 '$SKILL/scripts/art.py' check '$tmp/brand/favicon.svg' --kind favicon"
  if python3 "$SKILL/scripts/art.py" check "$tmp/brand/mark.svg" --kind favicon >/dev/null 2>&1; then
    bad "favicon check accepted a transparent tile-less mark"
  else
    ok "favicon check rejects a transparent tile-less mark"
  fi
  truth "mark, favicon, logo and wordmark checks pass" sh -c "python3 '$SKILL/scripts/art.py' check '$tmp/brand/mark.svg' && python3 '$SKILL/scripts/art.py' check '$tmp/brand/favicon.svg' && python3 '$SKILL/scripts/art.py' check '$tmp/brand/logo.svg' && python3 '$SKILL/scripts/art.py' check '$tmp/brand/wordmark.svg'"
else
  bad "art.py logo failed: $(cat "$tmp/logo-err.txt")"
fi

# Font search, pairing and license/source output.
if python3 "$SKILL/scripts/fonts.py" --look "quiet editorial warm serif" --pair >"$tmp/fonts.txt" 2>"$tmp/fonts-err.txt"; then
  ok "fonts.py ranks open fonts from look words and suggests a pair"
  truth "font output includes family, license and source" sh -c "grep -q 'Newsreader' '$tmp/fonts.txt' && grep -q 'OFL-1.1' '$tmp/fonts.txt' && grep -q 'https://fonts.google.com' '$tmp/fonts.txt'"
  truth "font pair output includes tokens.py variables" sh -c "grep -q -- '--font-display' '$tmp/fonts.txt' && grep -q -- '--font-sans' '$tmp/fonts.txt' && grep -q -- '--font-mono' '$tmp/fonts.txt'"
  truth "font output includes live search links" sh -c "grep -q 'https://fonts.google.com/?query=' '$tmp/fonts.txt' && grep -q 'https://www.fontshare.com/search?q=' '$tmp/fonts.txt' && grep -q 'web_search:' '$tmp/fonts.txt'"
else
  bad "fonts.py failed: $(cat "$tmp/fonts-err.txt")"
fi
truth "fonts.py --list lists curated families" sh -c "python3 '$SKILL/scripts/fonts.py' --list | grep -q 'Fraunces' && python3 '$SKILL/scripts/fonts.py' --list | grep -q 'Fontshare'"
truth "fonts.py JSON output carries pair and license fields" sh -c "python3 '$SKILL/scripts/fonts.py' --look 'technical developer dashboard' --json --pair | grep -q 'JetBrains Mono' && python3 '$SKILL/scripts/fonts.py' --look 'technical developer dashboard' --json --pair | grep -q '\"license\"' && python3 '$SKILL/scripts/fonts.py' --look 'technical developer dashboard' --json --pair | grep -q '\"pair\"'"
if python3 "$SKILL/scripts/fonts.py" --download "Definitely Not A Font" --out "$tmp/fonts" >/dev/null 2>&1; then
  bad "fonts.py accepted unknown family for download"
else
  ok "fonts.py rejects an unknown font family before network"
fi

# Scaffold: neutral structural prototype shell with manifest and no look/copy presets.
if python3 "$SKILL/scripts/scaffold.py" --brief "$FIX/brief.json" --out "$tmp/proto" >"$tmp/scaffold-out.txt" 2>"$tmp/scaffold-err.txt"; then
  ok "scaffold.py builds a neutral prototype shell from a brief"
  truth "scaffold emits index, tokens, components, interactions, brand/art, manifest, PWA, flows and DESIGN.md" sh -c "for f in index.html tokens.css components.css interactions.js icon.svg favicon.svg logo.svg wordmark.svg art-1.svg assets/manifest.json manifest.webmanifest sw.js flows.json DESIGN.md; do test -f '$tmp/proto/'\$f || exit 1; done"
  truth "scaffold output has no canned copy or style-specific classes" sh -c "! grep -qE 'Accessible by default|Get started|Studio|wind-sway|wind-leaves|pixel-life|art-drift' '$tmp/proto/index.html' '$tmp/proto/DESIGN.md' '$tmp/proto/components.css'"
  truth "scaffold DESIGN.md carries style-profile, Intake, Assumptions, Directions considered and Critique" sh -c "grep -q '^style-profile: ' '$tmp/proto/DESIGN.md' && grep -q '^Intake: ' '$tmp/proto/DESIGN.md' && grep -q '^Assumptions: ' '$tmp/proto/DESIGN.md' && grep -q '^Directions considered: ' '$tmp/proto/DESIGN.md' && grep -q '^Critique: ' '$tmp/proto/DESIGN.md'"
  truth "scaffold rejects removed look presets (--layout/--kind)" sh -c "! python3 '$SKILL/scripts/scaffold.py' --brief '$FIX/brief.json' --out '$tmp/proto-layout' --layout centred >/dev/null 2>&1 && ! python3 '$SKILL/scripts/scaffold.py' --brief '$FIX/brief.json' --out '$tmp/proto-kind' --kind app >/dev/null 2>&1"
  truth "scaffold output is lint clean (strict)" python3 "$SKILL/scripts/design_lint.py" "$tmp/proto" --strict
  truth "scaffold output passes assets_check" python3 "$SKILL/scripts/assets_check.py" "$tmp/proto"
  truth "scaffold manifest has source, license, origin, dimensions and alt for every asset" python3 -c "import json; m=json.load(open('$tmp/proto/assets/manifest.json')); ae=m['assets']; assert len(ae)==5; [(_ for _ in ()).throw(AssertionError(a)) for a in ae if not (a.get('path') and a.get('kind') and a.get('source') in ('owned','licensed','generated','procedural') and a.get('license') and a.get('origin') and a.get('width') and a.get('height') and 'alt' in a)]"
  truth "scaffold manifest paths match real files" sh -c "for p in icon.svg favicon.svg wordmark.svg logo.svg art-1.svg; do test -f '$tmp/proto/'\$p || exit 1; done"
  # assets_check rejects missing manifest entry, remote URL and missing license.
  cp -R "$tmp/proto" "$tmp/proto-missing"
  python3 - "$tmp/proto-missing/assets/manifest.json" <<'PY'
import json, sys
p = sys.argv[1]; d = json.load(open(p))
d["assets"] = [a for a in d["assets"] if a["path"] != "art-1.svg"]
json.dump(d, open(p, "w"), indent=2)
PY
  if python3 "$SKILL/scripts/assets_check.py" "$tmp/proto-missing" >"$tmp/assets-missing.txt" 2>&1; then
    bad "assets_check accepted a prototype with an unlisted image"
  else
    ok "assets_check rejects a missing manifest entry"
    truth "missing-entry finding is named" grep -q 'missing-manifest-entry' "$tmp/assets-missing.txt"
  fi
  cp -R "$tmp/proto" "$tmp/proto-remote"
  python3 - "$tmp/proto-remote/index.html" <<'PY'
import sys
p = sys.argv[1]
s = open(p).read()
s = s.replace("</main>", '<img src="https://example.com/photo.png" alt="remote"></main>')
open(p, "w").write(s)
PY
  if python3 "$SKILL/scripts/assets_check.py" "$tmp/proto-remote" >"$tmp/assets-remote.txt" 2>&1; then
    bad "assets_check accepted a remote image URL"
  else
    ok "assets_check rejects a remote image URL"
    truth "remote URL finding is named" grep -q 'remote-url' "$tmp/assets-remote.txt"
  fi
  cp -R "$tmp/proto" "$tmp/proto-license"
  python3 - "$tmp/proto-license/assets/manifest.json" <<'PY'
import json, sys
p = sys.argv[1]; d = json.load(open(p))
d["assets"][0]["license"] = ""
json.dump(d, open(p, "w"), indent=2)
PY
  if python3 "$SKILL/scripts/assets_check.py" "$tmp/proto-license" >"$tmp/assets-license.txt" 2>&1; then
    bad "assets_check accepted an asset without a license"
  else
    ok "assets_check rejects an asset without a license"
    truth "missing-license finding is named" grep -q 'missing-license' "$tmp/assets-license.txt"
  fi
  # Minimal brief: no invented sections/copy, still valid and lint-clean.
  cat >"$tmp/min.json" <<'EOF'
{"name":"Minimal","headline":"One clear page","main":"#0B5D4F"}
EOF
  if python3 "$SKILL/scripts/scaffold.py" --brief "$tmp/min.json" --out "$tmp/proto-min" >/dev/null 2>&1; then
    ok "scaffold.py handles a minimal brief without inventing copy"
    truth "minimal scaffold omits canned marketing sections" sh -c "! grep -qE 'Accessible by default|Get started|Studio|Ready to' '$tmp/proto-min/index.html'"
    truth "minimal scaffold passes assets_check and lint" sh -c "python3 '$SKILL/scripts/assets_check.py' '$tmp/proto-min' && python3 '$SKILL/scripts/design_lint.py' '$tmp/proto-min' --strict"
  else
    bad "scaffold.py failed on a minimal brief"
  fi
else
  bad "scaffold.py failed: $(cat "$tmp/scaffold-err.txt")"
fi

# Direction board: derived directions from the brief, no fixed variant gallery.
if python3 "$SKILL/scripts/design_board.py" --brief "$FIX/brief.json" --out "$tmp/board" >"$tmp/board-out.txt" 2>"$tmp/board-err.txt"; then
  ok "design_board.py derives directions from a brief"
  truth "board has three direction prototypes and design.json" sh -c "test -f '$tmp/board/directions.html' && test -f '$tmp/board/design.json' && for d in 1 2 3; do test -f '$tmp/board/direction-'\$d'/index.html' || exit 1; done"
  truth "board directions are structurally distinct derived params" python3 -c "import json; d=json.load(open('$tmp/board/design.json')); ps=d['directions']; assert len(ps)==3; assert len({(p['params']['density'],p['params']['radius'],p['params']['seed'],p['params']['composition']) for p in ps})==3; assert all(p['label'].startswith('Direction ') for p in ps)"
  truth "board has no hardcoded variant names" sh -c "! grep -qE 'VARIANTS|Direct and clean|Editorial and spacious|Centred and bold' '$SKILL/scripts/design_board.py' '$tmp/board/design.json'"
  truth "design_system has no hardcoded hero-family menu" sh -c "! grep -qE 'HERO_FAMILIES|Families come from the skills|split, product-first' '$SKILL/scripts/design_system.py'"
  truth "direction prototype is lint clean (strict)" python3 "$SKILL/scripts/design_lint.py" "$tmp/board/direction-1" --strict
  truth "direction board page is lint clean (strict)" python3 "$SKILL/scripts/design_lint.py" "$tmp/board/directions.html" --strict
  truth "direction prototype passes assets_check" python3 "$SKILL/scripts/assets_check.py" "$tmp/board/direction-1"
else
  bad "design_board.py failed: $(cat "$tmp/board-err.txt")"
fi

# Restored optional tools: inspect_styles, design_system, shot.
if python3 "$SKILL/scripts/inspect_styles.py" "$FIX/clean.html" >"$tmp/inspect.txt" 2>&1; then
  ok "inspect_styles.py runs or skips cleanly on an existing page"
  truth "inspect_styles output is explicit (report or skip)" sh -c "grep -qiE 'skipped|font|size|colour|color' '$tmp/inspect.txt'"
else
  bad "inspect_styles.py failed on a local page: $(tail -n 2 "$tmp/inspect.txt")"
fi
if python3 "$SKILL/scripts/design_system.py" --schema >"$tmp/ds.json" 2>"$tmp/ds-err.txt"; then
  ok "design_system.py prints a design-system schema"
  truth "design-system schema is valid JSON" python3 -c "import json; d=json.load(open('$tmp/ds.json')); assert isinstance(d, dict) and d"
  if python3 "$SKILL/scripts/design_system.py" "$tmp/ds.json" --out "$tmp/ds.html" >"$tmp/ds-out.txt" 2>"$tmp/ds-build-err.txt"; then
    ok "design_system.py compiles a static sheet on tokens.py"
    truth "design-system sheet is a readable HTML file" sh -c "test -s '$tmp/ds.html' && grep -q 'html' '$tmp/ds.html'"
    truth "design_system.py has no palette.py import" sh -c "! grep -qE 'palette\.py|from palette|import palette' '$SKILL/scripts/design_system.py'"
  else
    bad "design_system.py compile failed: $(cat "$tmp/ds-build-err.txt")"
  fi
else
  bad "design_system.py --schema failed: $(cat "$tmp/ds-err.txt")"
fi
if python3 "$SKILL/scripts/shot.py" "$FIX/clean.html" --out "$tmp/shot" >"$tmp/shot.txt" 2>&1; then
  ok "shot.py runs or skips cleanly when Playwright/Pillow is unavailable"
  truth "shot.py output is explicit (skip or checks)" sh -c "grep -qiE 'skipped|overflow|target|focus|void' '$tmp/shot.txt'"
else
  bad "shot.py failed on the clean fixture: $(tail -n 2 "$tmp/shot.txt")"
fi

# Browser proof smoke: 1440/390/narrow/zoom, generic checks, contrast, states, frames, JSON, critique.
has_chrome() {
  [ -n "${CHROME_PATH:-}" ] && [ -x "$CHROME_PATH" ] && return 0
  [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ] && return 0
  command -v google-chrome >/dev/null 2>&1 || command -v chromium >/dev/null 2>&1 || command -v chromium-browser >/dev/null 2>&1
}
png_dim() {
  python3 -c 'import struct,sys; d=open(sys.argv[1],"rb").read(24); assert d[:8]==b"\x89PNG\r\n\x1a\n"; print(*struct.unpack(">II", d[16:24]))' "$1" 2>/dev/null
}
if command -v bun >/dev/null 2>&1 && has_chrome; then
  # Independent browser/render runs write to distinct dirs; launch together with --wait 0
  # (readiness is polled via readyState, network idle, fonts and rAF), then report in order.
  bun "$SKILL/scripts/check.mjs" "$FIX/clean.html" --scheme dark --out "$tmp/ui" --states --json "$tmp/ui/report.json" --frames 0,100 --wait 0 >"$tmp/check.txt" 2>&1 &
  pid_clean=$!
  bun "$SKILL/scripts/check.mjs" "$FIX/bad.html" --scheme dark --out "$tmp/ui-bad" --json "$tmp/ui-bad/report.json" --wait 0 >"$tmp/check-bad.txt" 2>&1 &
  pid_bad=$!
  bun "$SKILL/scripts/check.mjs" "$tmp/proto/index.html" --scheme light --out "$tmp/proto-ui" --states --flows "$tmp/proto/flows.json" --wait 0 >"$tmp/proto-check.txt" 2>&1 &
  pid_proto=$!
  python3 "$SKILL/scripts/render_asset.py" "$tmp/art/backdrop-1.svg" --out "$tmp/art/backdrop.png" --width 720 --height 320 >/dev/null 2>"$tmp/render-err.txt" &
  pid_render=$!
  wait "$pid_clean"; clean_rc=$?
  wait "$pid_bad"; bad_rc=$?
  wait "$pid_proto"; proto_rc=$?
  wait "$pid_render"; render_rc=$?
  if [ "$clean_rc" -eq 0 ]; then
    ok "check.mjs renders the clean fixture with states, json and frames"
    truth "render check passes 1440x900" grep -q 'desktop 1440x900 dark: ok' "$tmp/check.txt"
    truth "render check passes 390x844" grep -q 'mobile 390x844 dark: ok' "$tmp/check.txt"
    truth "render check passes 320x568 narrow" grep -q 'narrow 320x568 dark: ok' "$tmp/check.txt"
    truth "render check passes 200% zoom width" grep -q 'zoom-200 720x450 dark: ok' "$tmp/check.txt"
    truth "render check probes default state" grep -q 'state default: ok' "$tmp/check.txt"
    truth "render check probes hidden empty state" grep -q 'state empty: ok' "$tmp/check.txt"
    truth "desktop PNG is true 1440x900" test "$(png_dim "$tmp/ui/desktop-dark.png")" = "1440 900"
    truth "mobile PNG is true 390x844" test "$(png_dim "$tmp/ui/mobile-dark.png")" = "390 844"
    truth "frames writes sequential desktop frames" sh -c "test -f '$tmp/ui/desktop-dark-frame-0.png' && test -f '$tmp/ui/desktop-dark-frame-100.png'"
    truth "json report carries viewport metrics and findings" python3 -c "import json; r=json.load(open('$tmp/ui/report.json')); vs=r['viewports']; assert r['scheme']=='dark' and len(vs)>=4 and r['hard_count']==0; m=vs[0]['metrics']; assert all(k in m for k in ('ctas','sections','unique_type_sizes','first_viewport_density','motion_count','headings')); assert r['frames'] and len(r['frames'])==2"
    if python3 "$SKILL/scripts/critique.py" --check "$tmp/ui/report.json" --out "$tmp/critique.md" >"$tmp/critique-out.txt" 2>"$tmp/critique-err.txt"; then
      ok "critique.py emits a deterministic proxy scorecard"
      truth "critique output states proxies are not a taste score" sh -c "grep -q 'not a taste score' '$tmp/critique-out.txt' && grep -qi 'CTA' '$tmp/critique-out.txt' && grep -qi 'sections' '$tmp/critique-out.txt'"
      truth "critique --out writes markdown" test -s "$tmp/critique.md"
    else
      bad "critique.py failed: $(cat "$tmp/critique-err.txt")"
    fi
  else
    bad "check.mjs failed on the clean fixture: $(tail -n 3 "$tmp/check.txt" | tr '\n' ' ')"
  fi
  if [ "$bad_rc" -eq 0 ]; then
    bad "check.mjs accepted the bad fixture"
  else
    ok "check.mjs rejects the bad fixture"
    truth "bad check reports heading order" grep -q 'heading order skipped' "$tmp/check-bad.txt"
    truth "bad check reports small targets" grep -q 'small targets:' "$tmp/check-bad.txt"
    truth "report-only heuristics appear without being the only failure" sh -c "grep -q 'report desktop:' '$tmp/check-bad.txt'"
  fi
  # Restored flow actions: select, viewport, reducedMotion, sleep, goto, reload, expectNoConsoleErrors.
  cat >"$tmp/flow-actions.html" <<'EOF'
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Flow actions</title>
<meta name="description" content="Flow action fixture.">
<meta property="og:title" content="Flow actions"><meta property="og:description" content="Flow action fixture."><meta property="og:image" content="mark.svg"><meta name="twitter:card" content="summary">
<style>
body{margin:0;background:#f7f5ef;color:#18201f;font-family:system-ui,sans-serif;font-size:16px}
main{max-width:960px;margin:0 auto;padding:16px}
label{display:block;margin:12px 0 4px}
select,button{min-height:44px;font:inherit;padding:0 12px}
button{background:#0b5d4f;color:#fff;border:0}
:focus-visible{outline:3px solid #0b5d4f;outline-offset:3px}
@media (prefers-reduced-motion: reduce){*{transition:none!important;animation:none!important}}
</style></head><body><main>
<h1>Flow actions</h1>
<select id="s" aria-label="Choose"><option value="a">Alpha</option><option value="b">Beta</option></select>
<button id="go" type="button">Go</button>
<div id="more">More content</div>
</main></body></html>
EOF
  cat >"$tmp/flow-actions.json" <<'EOF'
{"flows":[{"name":"actions","steps":[
 {"action":"reducedMotion","value":"reduce"},
 {"action":"sleep","ms":40},
 {"action":"select","selector":"#s","value":"b"},
 {"action":"expect","selector":"#s","value":"b"},
 {"action":"viewport","width":390,"height":844},
 {"action":"viewport","width":1440,"height":900},
 {"action":"click","selector":"#go"},
 {"action":"goto","url":"#more"},
 {"action":"expect","selector":"#more","visible":true},
 {"action":"reload"},
 {"action":"expect","selector":"#s","value":"a"},
 {"action":"expectNoConsoleErrors"}
]}]}
EOF
  if bun "$SKILL/scripts/check.mjs" "$tmp/flow-actions.html" --scheme light --out "$tmp/flow-actions-out" --flows "$tmp/flow-actions.json" >"$tmp/flow-actions.txt" 2>&1; then
    ok "check.mjs runs all restored flow actions"
    truth "restored flow reports ok" grep -q 'flow actions: ok' "$tmp/flow-actions.txt"
  else
    bad "check.mjs restored flow actions failed: $(tail -n 4 "$tmp/flow-actions.txt" | tr '\n' ' ')"
  fi
  if bun "$SKILL/scripts/check.mjs" "$FIX/clean.html" --frames nope >/dev/null 2>&1; then
    bad "check.mjs accepted invalid --frames"
  else
    ok "check.mjs rejects invalid --frames"
  fi
  if [ "$proto_rc" -eq 0 ]; then
    ok "check.mjs proves the scaffold page and interactions"
    truth "scaffold check passes 1440/390/320/zoom" sh -c "grep -q 'desktop 1440x900 light: ok' '$tmp/proto-check.txt' && grep -q 'mobile 390x844 light: ok' '$tmp/proto-check.txt' && grep -q 'narrow 320x568 light: ok' '$tmp/proto-check.txt' && grep -q 'zoom-200 720x450 light: ok' '$tmp/proto-check.txt'"
    truth "scaffold check reports no failures" sh -c "! grep -q 'FAIL' '$tmp/proto-check.txt'"
    truth "scaffold flow passes calculator interaction" grep -q 'flow page: ok' "$tmp/proto-check.txt"
  else
    bad "check.mjs failed on the scaffold: $(tail -n 4 "$tmp/proto-check.txt" | tr '\n' ' ')"
  fi
  if [ "$render_rc" -eq 0 ]; then
    ok "render_asset.py rasterizes a procedural SVG to PNG"
    truth "rendered PNG is true 720x320" test "$(png_dim "$tmp/art/backdrop.png")" = "720 320"
  else
    bad "render_asset.py failed: $(cat "$tmp/render-err.txt")"
  fi
else
  ok "browser proof skipped: bun or Chrome not installed"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
