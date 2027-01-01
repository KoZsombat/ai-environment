#!/bin/sh
# Proves the sole landing page: repo facts, release metadata, style contract, local assets,
# static initial-request budget, and browser render at 1440x900 and 390x844 when Bun and Chrome exist.
# usage: sh dev/tests/landing-site-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SITE="$ROOT/dev/website"
PAGE="$SITE/index.html"
SKILL="$ROOT/skills/product-ui/scripts"
BUDGET=2500000
pass=0
fail=0
srv=""

ok()    { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()   { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
skip()  { printf 'skip  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }
has()   { test -f "$PAGE" && grep -q "$@" "$PAGE"; }
lacks() { test -f "$PAGE" && ! grep -q "$@" "$PAGE"; }

tmp=$(mktemp -d)
trap '[ -n "$srv" ] && kill "$srv" 2>/dev/null; rm -rf "$tmp"' EXIT INT TERM

has_chrome() {
  [ -n "${CHROME_PATH:-}" ] && [ -x "$CHROME_PATH" ] && return 0
  [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ] && return 0
  command -v google-chrome >/dev/null 2>&1 || command -v chromium >/dev/null 2>&1 || command -v chromium-browser >/dev/null 2>&1
}

# Local asset references from stdin: drops inline data: URIs and internal %23 fragments.
local_refs() {
  body=$(sed -E 's/url\(["'"'"']?data:[^"'"'"')]*//g')
  {
    printf '%s\n' "$body" \
      | grep -oE '(src|href)="[^"#?:]+"|url\(["'"'"']?[^)"'"'"':#]+' \
      | sed -E 's/^(src|href)="//; s/"$//; s/^url\(["'"'"']?//'
    printf '%s\n' "$body" | grep -oE 'srcset="[^"]*"' \
      | sed -E 's/^srcset="//; s/"$//' | tr ',' '\n' \
      | sed -E 's/^[[:space:]]+//; s/[[:space:]].*$//'
  } | grep -vE '^(%23|https?:|//|data:|$)' | sort -u
}

png_dim_ok() {
  python3 -c 'import struct,sys; d=open(sys.argv[1],"rb").read(24); assert d[:8]==b"\x89PNG\r\n\x1a\n"; w,h=struct.unpack(">II",d[16:24]); assert (w,h)==(1200,630)' "$1"
}

# Page and repo facts.
truth "landing page exists" test -f "$PAGE"
truth "landing page declares lang" has -i '<html[^>]*lang='
truth "landing style brief exists" test -f "$SITE/STYLE.md"
truth "landing style brief records its conversion goal" grep -q 'Conversion goal' "$SITE/STYLE.md"
truth "landing page passes design_lint" python3 "$SKILL/design_lint.py" "$PAGE" --style "$SITE/STYLE.md"
truth "landing favicon is an SVG" grep -q '<svg' "$SITE/favicon.svg"
truth "landing logo exists" test -f "$SITE/logo.svg"
truth "landing favicon exists" test -f "$SITE/favicon.svg"
truth "landing split-kite mark exists" test -f "$SITE/assets/mark.svg"
truth "self-hosted Archivo font exists" test -f "$SITE/assets/fonts/archivo-var.woff2"
truth "Archivo OFL licence exists" test -f "$SITE/assets/fonts/OFL.txt"
truth "cinematic hero art exists" test -f "$SITE/assets/hero-scene.webp"
truth "cinematic mobile hero art exists" test -f "$SITE/assets/hero-scene-mobile.webp"
truth "cinematic story plates exist" test -f "$SITE/assets/plate-wind.webp"
truth "old park page assets removed" sh -c "test ! -e '$SITE/assets/stage-path.jpg' && test ! -e '$SITE/assets/runner-0.png'"
truth "duplicate website-cinematic directory removed" test ! -e "$ROOT/website-cinematic"

truth "README states 41 plain skills" grep -q '41 plain' "$ROOT/README.md"
truth "README states 22 adapted from eight MIT packs and 19 original" grep -q '22 adapted from eight MIT-licensed packs, 19 original' "$ROOT/README.md"
truth "README records 11/11 adherence" grep -q '11/11' "$ROOT/README.md"
truth "README records the 0.80 and 0.65 token ratios" sh -c "grep -q '| 0.80 |' '$ROOT/README.md' && grep -q '| 0.65 |' '$ROOT/README.md'"
truth "README links the sole landing page" grep -q 'https://kozsombat.github.io/ai-environment/' "$ROOT/README.md"
truth "QUICKSTART names the three task skills" grep -q 'tdd`, `code-review` and `loop' "$ROOT/docs/QUICKSTART.md"

repo_skills=$(ls -d "$ROOT"/skills/*/SKILL.md 2>/dev/null | wc -l | tr -d ' ')
truth "repo has 41 skill folders with SKILL.md" test "$repo_skills" -eq 41
truth "page cites the repo skill count ($repo_skills)" has -w "$repo_skills"
truth "page states 22 adapted from eight MIT packs" has -w '22'
truth "page states 19 original skills" has -w '19'
truth "page states eight source packs" has -wi 'eight'
truth "page names the MIT licence" has -w 'MIT'
truth "page states 5 loop moves" has -iE '(five|5) (loop )?(moves|steps)'
truth "page states 1 verify gate" has -iE '(one|1) (verify )?gate'
truth "page records 11/11 adherence" has -F '11/11'
truth "page records the 0.80 ratio" has -F '0.80'
truth "page records the 0.65 ratio" has -F '0.65'
truth "page names the three task skills tdd, code-review, loop" sh -c "grep -qw 'tdd' '$PAGE' && grep -qw 'code-review' '$PAGE' && grep -qw 'loop' '$PAGE'"
truth "page carries the install command" has -F 'sh install.sh ~/.omp/agent/skills'
truth "install command matches QUICKSTART" grep -qF 'sh install.sh ~/.omp/agent/skills' "$ROOT/docs/QUICKSTART.md"

# Release metadata and accessibility.
truth "page declares canonical landing URL" has -F '<link rel="canonical" href="https://kozsombat.github.io/ai-environment/">'
truth "page declares og:type website" has -F '<meta property="og:type" content="website">'
truth "page declares og:title and og:description" sh -c "grep -q 'property=\"og:title\"' '$PAGE' && grep -q 'property=\"og:description\"' '$PAGE'"
truth "page declares og:url landing URL" has -F '<meta property="og:url" content="https://kozsombat.github.io/ai-environment/">'
truth "page declares absolute og:image" has -F '<meta property="og:image" content="https://kozsombat.github.io/ai-environment/og.png">'
truth "page declares og:image dimensions 1200x630" sh -c "grep -q 'property=\"og:image:width\" content=\"1200\"' '$PAGE' && grep -q 'property=\"og:image:height\" content=\"630\"' '$PAGE'"
truth "page declares Twitter summary_large_image card" has -F '<meta name="twitter:card" content="summary_large_image">'
truth "page declares Twitter image and alt" sh -c "grep -q 'name=\"twitter:image\"' '$PAGE' && grep -q 'name=\"twitter:image:alt\"' '$PAGE'"
truth "page links the favicon" has -F '<link rel="icon" href="favicon.svg" type="image/svg+xml">'
truth "page preloads desktop hero" has -F '<link rel="preload" as="image" href="assets/hero-scene.webp" media="(min-width: 761px)" fetchpriority="high">'
truth "page preloads mobile hero" has -F '<link rel="preload" as="image" href="assets/hero-scene-mobile.webp" media="(max-width: 760px)" fetchpriority="high">'
truth "page marks hero image high priority" has -F 'fetchpriority="high"'
truth "og social image exists" test -f "$SITE/og.png"
truth "og social image is a 1200x630 PNG" png_dim_ok "$SITE/og.png"
truth "404 page exists" test -f "$SITE/404.html"
truth "404 page links back to the landing page" sh -c "grep -q 'href=\"https://kozsombat.github.io/ai-environment/\"' '$SITE/404.html'"
truth "404 page links the GitHub repo" sh -c "grep -q 'href=\"https://github.com/KoZsombat/ai-environment\"' '$SITE/404.html'"
truth "404 page loads no remote asset" sh -c "! grep -qiE '(src|href)=[\"']?https?://[^\"']+\\.(png|jpg|webp|svg|css|js)|url\\([\"']?https?:' '$SITE/404.html'"
truth "page keeps reduced-motion composed static scenes" has -F 'prefers-reduced-motion'
truth "page reflows schematics at <=760px" has -E 'max-width:[[:space:]]*760px'
mobile_marks() { test -f "$PAGE" && [ "$(grep -o 'data-mobile-schematic' "$PAGE" | wc -l | tr -d ' ')" -ge 2 ]; }
truth "page marks two mobile schematic containers (data-mobile-schematic)" mobile_marks
truth "page has a skip link" has -E 'class="skip|href="#main"'
truth "page has the copy-install control" sh -c "grep -qF 'data-copy-command' '$PAGE' && grep -qF 'data-copy-status' '$PAGE' && grep -qF 'role=\"status\"' '$PAGE' && grep -qF 'aria-label=\"Copy install command\"' '$PAGE' && grep -qF 'navigator.clipboard' '$PAGE'"

# Collapsed 41-name wall: a compact summary, not the full list.
if test -f "$PAGE"; then
  named=0
  for d in "$ROOT"/skills/*/; do
    n=$(basename "$d")
    if grep -qwF -- "$n" "$PAGE"; then named=$((named + 1)); fi
  done
  truth "41-name wall is collapsed (<=15 skill names on page, found $named)" test "$named" -le 15
else
  bad "41-name wall is collapsed (page missing)"
fi

# Links.
truth "page links all 41 skills on GitHub" has -F 'https://github.com/KoZsombat/ai-environment#skills'
truth "page links the GitHub repo" has -F 'https://github.com/KoZsombat/ai-environment"'
truth "external GitHub links open in a new tab" has -E 'target="_blank"[^>]*rel="noopener'
truth "landing Pages workflow uploads website/" sh -c "grep -qF 'branches: [main]' '$ROOT/.github/workflows/landing-pages.yml' && grep -qF 'dev/website/**' '$ROOT/.github/workflows/landing-pages.yml' && grep -qF 'path: dev/website' '$ROOT/.github/workflows/landing-pages.yml' && grep -qF 'workflow_dispatch:' '$ROOT/.github/workflows/landing-pages.yml'"

# Local assets, no remote loads, no legacy page references.
refs="$tmp/refs"
if test -f "$PAGE"; then
  local_refs <"$PAGE" >"$refs"
else
  : >"$refs"
fi
missing=0
while IFS= read -r r; do
  [ -z "$r" ] && continue
  if [ ! -f "$SITE/$r" ]; then missing=$((missing + 1)); printf '      missing local asset: %s\n' "$r"; fi
done <"$refs"
truth "every referenced local asset exists (missing: $missing)" test -f "$PAGE" -a "$missing" -eq 0

truth "page loads no remote script, style, font, image or CSS url" lacks -iE "(src|srcset)=[\"']?https?:|<link[^>]*rel=[\"']?(stylesheet|preload|modulepreload|icon)[\"'][^>]*href=[\"']?https?:|url\([\"']?https?:|@import[^;]*https?:|<script[^>]*src=|fonts\.(googleapis|gstatic)"
truth "page has no WebGL" lacks -i 'webgl'
truth "page has no duplicate website-cinematic or waterpaint references" lacks -E 'website-cinematic/|website-waterpaint/'

# Static initial-request budget: index.html plus local assets requested without loading="lazy".
# Browser transfer sizes are not exposed by check.mjs, so this is a static upper bound, not a measurement.
payload=0
if test -f "$PAGE"; then
  grep -v 'loading="lazy"' "$PAGE" | local_refs >"$tmp/initial"
  while IFS= read -r r; do
    [ -z "$r" ] && continue
    f="$SITE/$r"
    [ -f "$f" ] && payload=$((payload + $(wc -c <"$f" | tr -d ' ')))
  done <"$tmp/initial"
  payload=$((payload + $(wc -c <"$PAGE" | tr -d ' ')))
fi
truth "static initial request bytes <= 2.5 MB (got $payload)" test "$payload" -le "$BUDGET" -a "$payload" -gt 0

# Browser render at 1440x900 and 390x844, mirroring tests/product-ui-test.sh.
if command -v bun >/dev/null 2>&1 && has_chrome; then
  if ! test -f "$PAGE"; then
    bad "browser checks need dev/website/index.html"
  elif ! command -v python3 >/dev/null 2>&1 || ! command -v curl >/dev/null 2>&1; then
    bad "browser checks need python3 and curl for the ephemeral server"
  else
    port=$((18000 + $$ % 1000))
    python3 -m http.server "$port" --bind 127.0.0.1 --directory "$SITE" >"$tmp/server.log" 2>&1 &
    srv=$!
    i=0
    until curl -fsS "http://127.0.0.1:$port/" >/dev/null 2>&1 || [ "$i" -ge 100 ]; do i=$((i + 1)); sleep 0.05; done
    if bun "$SKILL/check.mjs" --url "http://127.0.0.1:$port/" --scheme dark --out "$tmp/ui" --wait 0 >"$tmp/check.txt" 2>&1; then
      ok "check.mjs renders the page"
      truth "render check passes 1440x900" grep -q 'desktop 1440x900 dark: ok' "$tmp/check.txt"
      truth "render check passes 390x844" grep -q 'mobile 390x844 dark: ok' "$tmp/check.txt"
      truth "desktop 1440x900 PNG exists" test -s "$tmp/ui/desktop-dark.png"
      truth "mobile 390x844 PNG exists" test -s "$tmp/ui/mobile-dark.png"
    else
      bad "check.mjs renders the page: $(tail -n 1 "$tmp/check.txt")"
    fi
    kill "$srv" 2>/dev/null
    srv=""
  fi
else
  skip "browser checks (bun or Chrome absent)"
fi

printf '\n%s passed, %s failed\n' "$pass" "$fail"
test "$fail" -eq 0
