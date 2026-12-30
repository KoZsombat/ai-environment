#!/bin/sh
# product-ui contract and runtime proof: free direction workflow, tokens/art, slop/style/a11y lint, browser proof.
# usage: sh tests/product-ui-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
SKILL="$ROOT/skills/product-ui"
FIX="$ROOT/tests/fixtures/product-ui"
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
truth "product-ui links all eight references" sh -c "for f in direction systems craft slop research workflow art fonts; do grep -q \"references/\$f.md\" '$SKILL/SKILL.md' || exit 1; done"
truth "product-ui links all eight tools" sh -c "for f in design_lint.py check.mjs tokens.py art.py fonts.py scaffold.py design_board.py render_asset.py; do grep -q \"scripts/\$f\" '$SKILL/SKILL.md' || exit 1; done"
truth "product-ui links the reusable UI kit assets" sh -c "grep -q 'assets/components.css' '$SKILL/SKILL.md' && grep -q 'assets/interactions.js' '$SKILL/SKILL.md'"

# Old prescriptive files are gone and nothing else remains.
missing=0
for f in BUILD.md fixtures references/figma.md references/checklist.md references/design-board.md references/verification.md scripts/design_system.py scripts/palette.py scripts/plan_check.py scripts/inspect_styles.py scripts/figma_handoff.py scripts/brand_check.py scripts/shot.py assets/tokens.css assets/details.css assets/STYLE.template.md assets/feedback.js; do
  if [ -e "$SKILL/$f" ]; then missing=$((missing + 1)); printf '      still present: %s\n' "$f"; fi
done
truth "obsolete product-ui files are deleted" test "$missing" -eq 0
count=$(find "$SKILL" -type f | wc -l | tr -d ' ')
truth "product-ui holds exactly 20 files (SKILL + 8 refs + 8 tools + 3 assets), found $count" test "$count" -eq 20
for f in references/direction.md references/systems.md references/craft.md references/slop.md references/research.md references/workflow.md references/art.md references/fonts.md scripts/design_lint.py scripts/check.mjs scripts/tokens.py scripts/art.py scripts/fonts.py scripts/scaffold.py scripts/design_board.py scripts/render_asset.py assets/components.css assets/interactions.js assets/pixel-life.js; do
  truth "product-ui file exists: $f" test -f "$SKILL/$f"
done
truth "reusable UI kit assets lint clean" python3 "$SKILL/scripts/design_lint.py" "$SKILL/assets" --strict
truth "components CSS ships reusable wind-sway and drifting-particle motion with reduced-motion fallback" sh -c "grep -q '.wind-sway' '$SKILL/assets/components.css' && grep -q '.wind-leaves' '$SKILL/assets/components.css' && grep -q 'wind-leaf' '$SKILL/assets/components.css' && grep -q '.wind-sway, .wind-leaves > span { animation: none' '$SKILL/assets/components.css' && grep -q 'Landscape backgrounds stay still by default' '$SKILL/assets/components.css' && grep -q '.art-drift { animation: art-drift' '$SKILL/assets/components.css' && grep -q 'opt-in abstract background drift' '$SKILL/assets/components.css' && grep -q '.pixel-life' '$SKILL/assets/components.css' && grep -q 'image-rendering: pixelated' '$SKILL/assets/components.css' && grep -q 'pixel-life.js' '$SKILL/SKILL.md' && grep -q 'prefers-reduced-motion: reduce' '$SKILL/assets/pixel-life.js' && grep -q 'fillRect' '$SKILL/assets/pixel-life.js' && grep -q 'requestAnimationFrame' '$SKILL/assets/pixel-life.js'"

# Workflow and reference keywords.
truth "workflow covers prompt coaching, look intake, DESIGN.md, tokens, art, prototype, iteration and final build" sh -c "grep -q 'grill-me' '$SKILL/references/workflow.md' && grep -q 'prompt' '$SKILL/references/workflow.md' && grep -q 'DESIGN.md' '$SKILL/references/workflow.md' && grep -q 'tokens.py' '$SKILL/references/workflow.md' && grep -q 'art.py' '$SKILL/references/workflow.md' && grep -q 'prototype/' '$SKILL/references/workflow.md' && grep -q 'final' '$SKILL/references/workflow.md' && grep -q 'design_lint.py' '$SKILL/references/workflow.md' && grep -q 'check.mjs' '$SKILL/references/workflow.md' && grep -q 'data-bleed=\"full\"' '$SKILL/references/workflow.md' && grep -q 'how much motion' '$SKILL/references/workflow.md'"
truth "SKILL requires look intake, prompt coaching, tokens, art, prototype and final gates" sh -c "grep -q 'grill-me' '$SKILL/SKILL.md' && grep -qi 'look' '$SKILL/SKILL.md' && grep -qi 'prompt' '$SKILL/SKILL.md' && grep -q 'tokens.py' '$SKILL/SKILL.md' && grep -q 'art.py' '$SKILL/SKILL.md' && grep -q 'DESIGN.md' '$SKILL/SKILL.md' && grep -q 'prototype/' '$SKILL/SKILL.md' && grep -q 'final.*build' '$SKILL/SKILL.md'"
truth "product-ui intake invokes grill-me via the host ask form and keeps a one-batch fallback" sh -c "grep -Fq '\`ask\` tool' '$SKILL/SKILL.md' && grep -Fq 'structured question form' '$SKILL/SKILL.md' && grep -Fq 'never print a numbered question block' '$SKILL/SKILL.md' && grep -Fq '\`ask\` tool' '$SKILL/references/workflow.md' && grep -Fq 'structured question form' '$SKILL/references/workflow.md' && grep -Fq 'one numbered batch' '$SKILL/references/workflow.md' && grep -Fq '\`ask\` tool' '$SKILL/references/direction.md' && grep -Fq 'structured question form' '$SKILL/references/direction.md'"
truth "direction reference covers look words, options, references, prompt coaching, brand worksheet and DESIGN.md" sh -c "grep -q '3–5 adjectives' '$SKILL/references/direction.md' && grep -q 'Offer ideas without presets' '$SKILL/references/direction.md' && grep -q 'Reference mining' '$SKILL/references/direction.md' && grep -q 'Prompt coaching' '$SKILL/references/direction.md' && grep -q 'Brand worksheet' '$SKILL/references/direction.md' && grep -q 'Positioning sentence' '$SKILL/references/direction.md' && grep -q 'Look words' '$SKILL/references/direction.md' && grep -q 'Motion, what it is about and decoration amount' '$SKILL/references/direction.md' && grep -q 'Ask what the motion should be about' '$SKILL/references/direction.md' && grep -q 'Only when the user chooses pixel art' '$SKILL/references/direction.md' && grep -q 'whatever visual style' '$SKILL/references/direction.md' && grep -q 'keep ground/horizon/sun fixed' '$SKILL/references/direction.md' && grep -q 'game-like ambient pixel life' '$SKILL/references/direction.md' && grep -q 'Art intensity' '$SKILL/references/direction.md'"
truth "systems reference covers type, one radius, colour, tokens, motion, smooth disclosures, animation menu, full-bleed and a11y/perf" sh -c "grep -q 'Typography' '$SKILL/references/systems.md' && grep -q '4, 8, 12, 16, 24, 32, 48, 64, 96' '$SKILL/references/systems.md' && grep -q 'One corner radius per page' '$SKILL/references/systems.md' && grep -q -- '--radius' '$SKILL/references/systems.md' && grep -qi 'no leading dot bullets' '$SKILL/references/systems.md' && grep -q 'smooth height/opacity accordions' '$SKILL/references/systems.md' && grep -q 'Animation menu' '$SKILL/references/systems.md' && grep -q 'background art rules' '$SKILL/references/systems.md' && grep -q 'wind does not wobble the ground like a ship' '$SKILL/references/systems.md' && grep -q 'game-like pixel life' '$SKILL/references/systems.md' && grep -q 'data-bleed=\"full\"' '$SKILL/references/systems.md' && grep -q 'collapse the padding too' '$SKILL/references/systems.md' && grep -q '60% background' '$SKILL/references/systems.md' && grep -qi 'one primary button per view' '$SKILL/references/systems.md' && grep -q 'tokens.py' '$SKILL/references/systems.md' && grep -q 'Core Web Vitals' '$SKILL/references/systems.md' && grep -q '24×24' '$SKILL/references/systems.md' && grep -q '200% zoom' '$SKILL/references/systems.md'"
truth "craft reference covers UX heuristics, retention ethics, copy and ship checklist" sh -c "grep -q 'Jakob' '$SKILL/references/craft.md' && grep -q 'Hick' '$SKILL/references/craft.md' && grep -q 'Peak-end' '$SKILL/references/craft.md' && grep -q 'Digital Fairness' '$SKILL/references/craft.md' && grep -q 'Page order' '$SKILL/references/craft.md' && grep -q 'Ship checklist' '$SKILL/references/craft.md' && grep -q 'logo-swap test' '$SKILL/references/craft.md'"
truth "slop reference separates machine checks from manual judgment and cites sources" sh -c "grep -q 'Machine-checkable' '$SKILL/references/slop.md' && grep -q 'Manual judgment' '$SKILL/references/slop.md' && grep -q 'https://' '$SKILL/references/slop.md' && grep -q 'design-allow' '$SKILL/references/slop.md' && grep -q '57%' '$SKILL/references/slop.md' && grep -q 'token/spacing-scale' '$SKILL/references/slop.md' && grep -q 'slop/dot-marker' '$SKILL/references/slop.md' && grep -q 'token/radius-scale' '$SKILL/references/slop.md'"
truth "research reference carries new research, libraries, handoff and Web Vitals gates" sh -c "grep -q 'Anti Web Slop' '$SKILL/references/research.md' && grep -q 'WCAG 2.2' '$SKILL/references/research.md' && grep -q 'Digital Fairness' '$SKILL/references/research.md' && grep -q 'Core Web Vitals' '$SKILL/references/research.md' && grep -q 'LCP ≤2.5s' '$SKILL/references/research.md' && grep -q 'Maintenance' '$SKILL/references/research.md' && grep -q 'Token fit' '$SKILL/references/research.md' && grep -q 'humanizer' '$SKILL/references/research.md' && grep -q 'JSON-LD' '$SKILL/references/research.md'"
truth "art reference covers free generation, media defaults, background/drops, animated backgrounds, modern AI logos, rounded favicon tiles and brand marks" sh -c "grep -q 'art.py backdrop' '$SKILL/references/art.md' && grep -q 'art.py mark' '$SKILL/references/art.md' && grep -q 'data-contrast' '$SKILL/references/art.md' && grep -q 'no gradients-for-ornament' '$SKILL/references/art.md' && grep -q 'Brand mark standard' '$SKILL/references/art.md' && grep -q 'generative-branding' '$SKILL/references/art.md' && grep -q 'Never default to watercolor' '$SKILL/references/art.md' && grep -q 'Hero art belongs in the background' '$SKILL/references/art.md' && grep -q 'data-bleed=\"full\"' '$SKILL/references/art.md' && grep -q 'Animated backgrounds' '$SKILL/references/art.md' && grep -q 'wind does not make the ground wobble like a ship' '$SKILL/references/art.md' && grep -q 'deliberate vertical breathing room' '$SKILL/references/art.md' && grep -q 'Game-like pixel life recipe' '$SKILL/references/art.md' && grep -q 'ambient_pixels' '$SKILL/references/art.md' && grep -q 'not with smooth CSS transforms/opacity tweens' '$SKILL/references/art.md' && grep -q 'pixel-life.js' '$SKILL/references/art.md' && grep -q 'integer steps' '$SKILL/references/art.md' && grep -q 'art-bg--still' '$SKILL/references/art.md' && grep -q 'Luminary' '$SKILL/references/art.md' && grep -q 'pixel' '$SKILL/references/art.md' && grep -q 'flat single ink' '$SKILL/references/art.md' && grep -q 'favicon always sits on a rounded' '$SKILL/references/art.md'"
truth "research reference records AI-startup logo and art-medium research" sh -c "grep -q 'AI-startup logo and art-medium research' '$SKILL/references/research.md' && grep -q 'Luminary' '$SKILL/references/research.md' && grep -q '74%' '$SKILL/references/research.md' && grep -q 'BamboUI' '$SKILL/references/research.md'"
truth "craft reference requires smooth open/close FAQ and single radius/no-dot/background art checklist" sh -c "grep -q 'every.*item in both directions' '$SKILL/references/craft.md' && grep -q 'one radius' '$SKILL/references/craft.md' && grep -qi 'full-bleed background' '$SKILL/references/craft.md' && grep -q 'No leading dot bullets' '$SKILL/references/craft.md'"
truth "SKILL forbids presets, exemplar galleries and copied assets" sh -c "grep -q 'no site exemplars, presets or borrowed galleries' '$SKILL/SKILL.md' && grep -q 'never copy logos, illustrations, copy, layouts or proprietary assets' '$SKILL/SKILL.md'"

# Fixtures exist.
truth "bad slop/a11y/style fixture exists" test -f "$FIX/bad.html"
truth "clean fixture exists" test -f "$FIX/clean.html"
truth "clean fixture mark exists" test -f "$FIX/mark.svg"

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

# design-allow suppresses a deliberate non-floor exception; floor rules stay enforced.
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
if python3 "$SKILL/scripts/design_lint.py" "$tmp/allow.html" >"$tmp/allow.txt" 2>&1; then
  ok "design-allow suppresses a deliberate slop exception"
  truth "allowed rule is not reported" sh -c "! grep -q 'slop/gradient-text' '$tmp/allow.txt'"
else
  bad "design-allow did not suppress the allowed rule: $(tail -n 1 "$tmp/allow.txt")"
fi
sed 's/<html lang="en">/<html>/' "$tmp/allow.html" >"$tmp/floor.html"
if python3 "$SKILL/scripts/design_lint.py" "$tmp/floor.html" >"$tmp/floor.txt" 2>&1; then
  bad "design_lint waived the accessibility floor"
else
  ok "design_lint refuses to waive the accessibility floor"
fi
truth "floor failure name is reported" grep -q 'quality/lang' "$tmp/floor.txt"

# Token generator: contrast-checked semantic CSS from user input, requested mode only.
if python3 "$SKILL/scripts/tokens.py" --main "#0b5d4f" --out "$tmp/tokens.css" >"$tmp/tokout.txt" 2>"$tmp/tokerr.txt"; then
  ok "tokens.py derives tokens from user main colour"
  truth "tokens report all contrast pairs ok" grep -q '16/16 contrast pairs ok' "$tmp/tokerr.txt"
  truth "tokens include spacing scale" grep -q -- '--space-4: 16px;' "$tmp/tokens.css"
  truth "tokens include one page radius" grep -q -- '--radius: 12px;' "$tmp/tokens.css"
  truth "tokens emit no second radius scale" sh -c "! grep -q -- '--radius-md' '$tmp/tokens.css'"
  truth "tokens include semantic colour roles" grep -q -- '--color-action:' "$tmp/tokens.css"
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

# Free deterministic art/mark generator and checker.
cat >"$tmp/art.json" <<'EOF'
{"prompt":"quiet botanical dusk with a red kite over dunes","palette":["#0B5D4F","#F4EDE1","#D6B992","#081213"],"motifs":"botanical,dunes,celestial","mood":"quiet dusk","composition":"horizon","density":"medium","style":"watercolor grain","seed":7}
EOF
if python3 "$SKILL/scripts/art.py" backdrop --brief "$tmp/art.json" --out "$tmp/art" --seeds 1,2 >"$tmp/art-out.txt" 2>"$tmp/art-err.txt"; then
  ok "art.py generates backdrop from brief and seeds"
  truth "two distinct backdrop seeds emitted" sh -c "test -f '$tmp/art/backdrop-1.svg' && test -f '$tmp/art/backdrop-2.svg' && test -f '$tmp/art/meta.json'"
  truth "backdrop is deterministic (same input same bytes)" sh -c "h1=\$(sha256sum '$tmp/art/backdrop-1.svg' | cut -d' ' -f1); python3 '$SKILL/scripts/art.py' backdrop --brief '$tmp/art.json' --out '$tmp/art2' --seed 1 >/dev/null 2>&1; h2=\$(sha256sum '$tmp/art2/backdrop-1.svg' | cut -d' ' -f1); test \"\$h1\" = \"\$h2\""
  truth "backdrop is text-free and remote-free" sh -c "! grep -qE '<text|<image|href=\"http|src=\"http' '$tmp/art/backdrop-1.svg'"
  truth "painterly style emits texture filters only when explicitly asked" sh -c "grep -q 'feTurbulence' '$tmp/art/backdrop-1.svg' && grep -q 'filter=\"url(#paint)\"' '$tmp/art/backdrop-1.svg'"
  truth "backdrop passes art.py check" python3 "$SKILL/scripts/art.py" check "$tmp/art/backdrop-1.svg" --kind backdrop
  cat >"$tmp/art-flat.json" <<'EOF'
{"prompt":"quiet botanical dusk with a red kite over dunes","palette":["#0B5D4F","#F4EDE1","#D6B992","#081213"],"motifs":"botanical,dunes,celestial","mood":"quiet dusk","composition":"horizon","density":"medium","style":"paper grain soft texture","seed":7}
EOF
  if python3 "$SKILL/scripts/art.py" backdrop --brief "$tmp/art-flat.json" --out "$tmp/art-flat" --seed 1 >/dev/null 2>&1; then
    truth "paper/grain/soft words do not trigger watercolor filters by default" sh -c "! grep -q 'feTurbulence' '$tmp/art-flat/backdrop-1.svg' && grep -q '\"style\": \"flat\"' '$tmp/art-flat/meta.json'"
  else
    bad "art.py flat backdrop failed"
  fi
  cat >"$tmp/art-pixel.json" <<'EOF'
{"prompt":"pixel art sunrise bamboo grove dither botanical","palette":["#071A0E","#0E361E","#F0A765","#EDEACA","#A9D08C","#5E6B3E"],"motifs":"botanical,celestial","mood":"sunny pixel dawn","composition":"layered","density":"dense","style":"pixel art 8-bit dither","seed":4}
EOF
  if python3 "$SKILL/scripts/art.py" backdrop --brief "$tmp/art-pixel.json" --out "$tmp/art-pixel" --seed 1 >/dev/null 2>&1; then
    truth "pixel-art style emits crisp block/dither artwork without watercolor filters" sh -c "! grep -q 'feTurbulence' '$tmp/art-pixel/backdrop-1.svg' && grep -q 'shape-rendering=\"crispEdges\"' '$tmp/art-pixel/backdrop-1.svg' && grep -q 'px-dither-' '$tmp/art-pixel/backdrop-1.svg' && grep -q '\"style\": \"pixel\"' '$tmp/art-pixel/meta.json'"
    truth "pixel-art backdrop passes art.py check" python3 "$SKILL/scripts/art.py" check "$tmp/art-pixel/backdrop-1.svg" --kind backdrop
    truth "pixel art defaults to fine density and records the pixel unit" python3 -c "import json; a=json.load(open('$tmp/art-pixel/meta.json'))['assets'][0]; assert a['pixel_size']=='fine' and 4 <= a['pixel_unit'] <= 7, a"
    cat >"$tmp/art-band.json" <<'EOF'
{"prompt":"pixel art dense bamboo leaves and sunrise ribbon, dithered botanical band","palette":["#071A0E","#0E361E","#F0A765","#EDEACA","#A9D08C","#5E6B3E"],"motifs":"botanical,celestial","mood":"sunny pixel dawn","composition":"band","density":"dense","style":"pixel art 8-bit dither","size":"1600x360","pixel_size":"fine","seed":2}
EOF
    if python3 "$SKILL/scripts/art.py" backdrop --brief "$tmp/art-band.json" --out "$tmp/art-band" --seed 2 >/dev/null 2>&1; then
      truth "pixel band composition is dense edge-to-edge and records fine pixel unit" python3 -c "import json,re; a=json.load(open('$tmp/art-band/meta.json'))['assets'][0]; s=open('$tmp/art-band/backdrop-2.svg').read(); assert a['composition']=='band' and a['pixel_size']=='fine' and a['pixel_unit']==4, a; assert len(re.findall(r'<rect ', s)) > 400, len(re.findall(r'<rect ', s)); assert 'px-dither-a' in s"
      truth "pixel band passes art.py check" python3 "$SKILL/scripts/art.py" check "$tmp/art-band/backdrop-2.svg" --kind backdrop
    else
      bad "art.py pixel band failed"
    fi
    cat >"$tmp/art-medium.json" <<'EOF'
{"prompt":"pixel art sunrise bamboo grove dither botanical","palette":["#071A0E","#0E361E","#F0A765","#EDEACA","#A9D08C","#5E6B3E"],"motifs":"botanical,celestial","mood":"sunny pixel dawn","composition":"layered","density":"dense","style":"pixel art 8-bit dither","size":"800x600","pixel_size":"medium","seed":4}
EOF
    cat >"$tmp/art-coarse.json" <<'EOF'
{"prompt":"pixel art sunrise bamboo grove dither botanical","palette":["#071A0E","#0E361E","#F0A765","#EDEACA","#A9D08C","#5E6B3E"],"motifs":"botanical,celestial","mood":"sunny pixel dawn","composition":"layered","density":"dense","style":"pixel art 8-bit dither","size":"800x600","pixel_size":"coarse","seed":4}
EOF
    truth "pixel_size adapts the grid (fine smaller than medium smaller than coarse)" sh -c "python3 '$SKILL/scripts/art.py' backdrop --brief '$tmp/art-medium.json' --out '$tmp/art-medium' --seed 4 >/dev/null 2>&1 && python3 '$SKILL/scripts/art.py' backdrop --brief '$tmp/art-coarse.json' --out '$tmp/art-coarse' --seed 4 >/dev/null 2>&1 && python3 -c \"import json; f=json.load(open('$tmp/art-pixel/meta.json'))['assets'][0]['pixel_unit']; m=json.load(open('$tmp/art-medium/meta.json'))['assets'][0]['pixel_unit']; c=json.load(open('$tmp/art-coarse/meta.json'))['assets'][0]['pixel_unit']; assert f <= m < c, (f,m,c)\""
    cat >"$tmp/art-life.json" <<'EOF'
{"prompt":"pixel art sunrise bamboo grove dither botanical","palette":["#071A0E","#0E361E","#F0A765","#EDEACA","#A9D08C","#5E6B3E"],"motifs":"botanical,celestial","mood":"sunny pixel dawn","composition":"layered","density":"dense","style":"pixel art 8-bit dither","size":"800x600","ambient_pixels":true,"seed":4}
EOF
    if python3 "$SKILL/scripts/art.py" backdrop --brief "$tmp/art-life.json" --out "$tmp/art-life" --seed 4 >/dev/null 2>&1; then
      truth "ambient_pixels records pixel-grid life config (canvas, sun grid, seed) for canvas animation" python3 -c "import json,os; a=json.load(open('$tmp/art-life/meta.json'))['assets'][0]; life=a['life']; assert life['canvas'][0]>0 and life['canvas'][1]>0 and len(life['sun'])==3 and life['seed']==4 and life['unit']==a['pixel_unit'], a; assert not os.path.exists('$tmp/art-life/backdrop-4.life.svg')"
    else
      bad "art.py ambient_pixels overlay failed"
    fi
  else
    bad "art.py pixel-art backdrop failed"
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

# Logo package: subject-driven mark, wordmark, lockup and favicon.
cat >"$tmp/trellis-brand.json" <<'EOF'
{"name":"Trellis","idea":"trellis grid of coins for safe spending","prompt":"trellis ledger coin safe spending","palette":["#0B5D4F","#F4EDE1","#D6B992","#081213"],"font":"Fraunces","tagline":"Know what you can spend","seed":4}
EOF
cat >"$tmp/aienv-brand.json" <<'EOF'
{"name":"ai-environment","idea":"split kite wind and proof loop","prompt":"split kite wind proof loop","palette":["#081213","#F4EDE1","#D3F064","#D6B992"],"font":"Archivo","seed":7}
EOF
if python3 "$SKILL/scripts/art.py" logo --brief "$tmp/trellis-brand.json" --out "$tmp/trellis" >"$tmp/logo-out.txt" 2>"$tmp/logo-err.txt" && python3 "$SKILL/scripts/art.py" logo --brief "$tmp/aienv-brand.json" --out "$tmp/aienv" >/dev/null 2>&1; then
  ok "art.py logo builds complete brand packages"
  truth "logo package emits mark, favicon, wordmark, lockup and meta" sh -c "for f in mark.svg favicon.svg wordmark.svg logo.svg meta.json; do test -f '$tmp/trellis/'\$f || exit 1; done"
  truth "Trellis idea picks trellis mark and wordmark uses chosen font" sh -c "grep -q '\"mark_kind\": \"trellis\"' '$tmp/trellis/meta.json' && grep -q 'font-family=\"Fraunces\"' '$tmp/trellis/logo.svg' && grep -q '>Trellis<' '$tmp/trellis/logo.svg'"
  truth "Trellis mark is transparent, flat single-ink modern AI style" sh -c "grep -q '\"background\": \"none\"' '$tmp/trellis/meta.json' && test \"\$(grep -o '#[0-9A-Fa-f]\{6\}' '$tmp/trellis/mark.svg' | sort -u | wc -l | tr -d ' ')\" = '1'"
  truth "favicon always has a rounded contrasting background tile" sh -c "grep -q '<rect x=\"4\" y=\"4\" width=\"88\" height=\"88\" rx=\"22\"' '$tmp/trellis/favicon.svg' && grep -q '\"favicon_bg\"' '$tmp/trellis/meta.json' && python3 '$SKILL/scripts/art.py' check '$tmp/trellis/favicon.svg' --kind favicon"
  if python3 "$SKILL/scripts/art.py" check "$tmp/trellis/mark.svg" --kind favicon >/dev/null 2>&1; then
    bad "favicon check accepted a transparent tile-less mark"
  else
    ok "favicon check rejects a transparent tile-less mark"
  fi
  truth "ai-environment idea picks kite mark" grep -q 'kite' "$tmp/aienv/meta.json"
  truth "mark, favicon, logo and wordmark checks pass" sh -c "python3 '$SKILL/scripts/art.py' check '$tmp/trellis/mark.svg' && python3 '$SKILL/scripts/art.py' check '$tmp/trellis/favicon.svg' && python3 '$SKILL/scripts/art.py' check '$tmp/trellis/logo.svg' && python3 '$SKILL/scripts/art.py' check '$tmp/trellis/wordmark.svg'"
  if python3 "$SKILL/scripts/art.py" check "$tmp/trellis/logo.svg" --kind mark >/dev/null 2>&1; then
    bad "mark check accepted wordmark text"
  else
    ok "mark check rejects text in a standalone mark"
  fi
else
  bad "art.py logo failed: $(cat "$tmp/logo-err.txt")"
fi

# Scaffold: complete static UI prototype with tokens, components, interactions, art, PWA and flows.
if python3 "$SKILL/scripts/scaffold.py" --brief "$FIX/brief.json" --out "$tmp/proto" >"$tmp/scaffold-out.txt" 2>"$tmp/scaffold-err.txt"; then
  ok "scaffold.py builds a static prototype from a brief"
  truth "scaffold emits index, tokens, components, interactions, logo, art, PWA and flow files" sh -c "for f in index.html tokens.css components.css interactions.js icon.svg favicon.svg logo.svg wordmark.svg art-1.svg manifest.webmanifest sw.js flows.json DESIGN.md; do test -f '$tmp/proto/'\$f || exit 1; done"
  truth "scaffold marks full-bleed art and uses the animated art-bg kit" sh -c "grep -q 'data-bleed=\"full\"' '$tmp/proto/index.html' && grep -q 'art-drift' '$tmp/proto/components.css' && grep -q '.wind-leaves' '$tmp/proto/components.css'"
  truth "scaffold output is lint clean (strict)" python3 "$SKILL/scripts/design_lint.py" "$tmp/proto" --strict
  if python3 "$SKILL/scripts/scaffold.py" --brief "$FIX/brief.json" --kind app --out "$tmp/proto-app" >/dev/null 2>&1 && python3 "$SKILL/scripts/scaffold.py" --brief "$FIX/brief.json" --kind story --out "$tmp/proto-story" >/dev/null 2>&1; then
    ok "scaffold.py builds app and story-ui prototypes"
    truth "scaffold app kind lint clean (strict)" python3 "$SKILL/scripts/design_lint.py" "$tmp/proto-app" --strict
    truth "scaffold story kind lint clean (strict)" python3 "$SKILL/scripts/design_lint.py" "$tmp/proto-story" --strict
    truth "scaffold story emits three scroll-film artwork layers" sh -c "test -f '$tmp/proto-story/art-1.svg' && test -f '$tmp/proto-story/art-2.svg' && test -f '$tmp/proto-story/art-3.svg' && grep -q 'data-scroll-film' '$tmp/proto-story/index.html'"
  else
    bad "scaffold.py failed on app/story kinds"
  fi
else
  bad "scaffold.py failed: $(cat "$tmp/scaffold-err.txt")"
fi

# Direction board: three distinct generated prototypes from one brief, not fixed exemplars.
if python3 "$SKILL/scripts/design_board.py" --brief "$FIX/brief.json" --out "$tmp/board" >"$tmp/board-out.txt" 2>"$tmp/board-err.txt"; then
  ok "design_board.py generates directions from a brief"
  truth "board has three direction prototypes and design.json" sh -c "test -f '$tmp/board/directions.html' && test -f '$tmp/board/design.json' && for d in 1 2 3; do test -f '$tmp/board/direction-'\$d'/index.html' || exit 1; done"
  truth "board directions differ in layout and radius" sh -c "grep -q '\"layout\": \"split\"' '$tmp/board/design.json' && grep -q '\"layout\": \"editorial\"' '$tmp/board/design.json' && grep -q '\"layout\": \"centred\"' '$tmp/board/design.json' && grep -q '\"radius\": \"sharp\"' '$tmp/board/design.json'"
  truth "direction prototype is lint clean (strict)" python3 "$SKILL/scripts/design_lint.py" "$tmp/board/direction-1" --strict
  truth "direction board page is lint clean (strict)" python3 "$SKILL/scripts/design_lint.py" "$tmp/board/directions.html" --strict
else
  bad "design_board.py failed: $(cat "$tmp/board-err.txt")"
fi

# Browser proof smoke: 1440/390/narrow/zoom, generic checks, contrast and hidden-state probes.
has_chrome() {
  [ -n "${CHROME_PATH:-}" ] && [ -x "$CHROME_PATH" ] && return 0
  [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ] && return 0
  command -v google-chrome >/dev/null 2>&1 || command -v chromium >/dev/null 2>&1 || command -v chromium-browser >/dev/null 2>&1
}
png_dim() {
  python3 -c 'import struct,sys; d=open(sys.argv[1],"rb").read(24); assert d[:8]==b"\x89PNG\r\n\x1a\n"; print(*struct.unpack(">II", d[16:24]))' "$1" 2>/dev/null
}
if command -v bun >/dev/null 2>&1 && has_chrome; then
  if bun "$SKILL/scripts/check.mjs" "$FIX/clean.html" --scheme dark --out "$tmp/ui" --states >"$tmp/check.txt" 2>&1; then
    ok "check.mjs renders the clean fixture"
    truth "render check passes 1440x900" grep -q 'desktop 1440x900 dark: ok' "$tmp/check.txt"
    truth "render check passes 390x844" grep -q 'mobile 390x844 dark: ok' "$tmp/check.txt"
    truth "render check passes 320x568 narrow" grep -q 'narrow 320x568 dark: ok' "$tmp/check.txt"
    truth "render check passes 200% zoom width" grep -q 'zoom-200 720x450 dark: ok' "$tmp/check.txt"
    truth "render check probes default state" grep -q 'state default: ok' "$tmp/check.txt"
    truth "render check probes hidden empty state" grep -q 'state empty: ok' "$tmp/check.txt"
    truth "desktop PNG is true 1440x900" test "$(png_dim "$tmp/ui/desktop-dark.png")" = "1440 900"
    truth "mobile PNG is true 390x844" test "$(png_dim "$tmp/ui/mobile-dark.png")" = "390 844"
  else
    bad "check.mjs failed on the clean fixture: $(tail -n 3 "$tmp/check.txt" | tr '\n' ' ')"
  fi
  if bun "$SKILL/scripts/check.mjs" "$FIX/bad.html" --scheme dark --out "$tmp/ui-bad" >"$tmp/check-bad.txt" 2>&1; then
    bad "check.mjs accepted the bad fixture"
  else
    ok "check.mjs rejects the bad fixture"
    truth "bad check reports heading order" grep -q 'heading order skipped' "$tmp/check-bad.txt"
    truth "bad check reports small targets" grep -q 'small targets:' "$tmp/check-bad.txt"
  fi
  if bun "$SKILL/scripts/check.mjs" "$tmp/proto/index.html" --scheme light --out "$tmp/proto-ui" --states --flows "$tmp/proto/flows.json" >"$tmp/proto-check.txt" 2>&1; then
    ok "check.mjs proves the scaffold page and interactions"
    truth "scaffold check passes 1440/390/320/zoom" sh -c "grep -q 'desktop 1440x900 light: ok' '$tmp/proto-check.txt' && grep -q 'mobile 390x844 light: ok' '$tmp/proto-check.txt' && grep -q 'narrow 320x568 light: ok' '$tmp/proto-check.txt' && grep -q 'zoom-200 720x450 light: ok' '$tmp/proto-check.txt'"
    truth "scaffold check probes all states" sh -c "grep -q 'state default: ok' '$tmp/proto-check.txt' && grep -q 'state empty: ok' '$tmp/proto-check.txt' && grep -q 'state loading: ok' '$tmp/proto-check.txt' && grep -q 'state error: ok' '$tmp/proto-check.txt'"
    truth "scaffold flow passes dialog, tabs and calculator" grep -q 'flow interactive: ok' "$tmp/proto-check.txt"
  else
    bad "check.mjs failed on the scaffold: $(tail -n 4 "$tmp/proto-check.txt" | tr '\n' ' ')"
  fi
  if python3 "$SKILL/scripts/render_asset.py" "$tmp/art/backdrop-1.svg" --out "$tmp/art/backdrop.png" --width 720 --height 320 >/dev/null 2>"$tmp/render-err.txt"; then
    ok "render_asset.py rasterizes painterly SVG to PNG"
    truth "rendered PNG is true 720x320" test "$(png_dim "$tmp/art/backdrop.png")" = "720 320"
  else
    bad "render_asset.py failed: $(cat "$tmp/render-err.txt")"
  fi
else
  ok "browser proof skipped: bun or Chrome not installed"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
