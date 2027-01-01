#!/bin/sh
# brag skill contract: budgets, upstream pin, licenses, bundled assets,
# media credits, slim handoff and invocation-only tool requirement.
# usage: sh dev/tests/brag-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
SKILL="$ROOT/skills/brag"
pass=0
fail=0

ok()   { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }
truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM

truth "brag skill exists" test -f "$SKILL/SKILL.md"
truth "slim handoff exists" test -f "$SKILL/slim.md"
truth "slim is a reference, not a shadow skill" sh -c "! grep -q '^name:' '$SKILL/slim.md'"
truth "vendor manifest exists" test -f "$SKILL/assets/MANIFEST.md"
truth "invocation tool check exists" test -f "$SKILL/scripts/check-tools.sh"

name=$(sed -n 's/^name: *//p' "$SKILL/SKILL.md" | head -n 1)
[ "$name" = "brag" ] && ok "name matches the directory" || bad "name is '$name'"

desc=$(sed -n 's/^description: *//p' "$SKILL/SKILL.md" | head -n 1)
words=$(printf '%s' "$desc" | wc -w | tr -d ' ')
if [ -n "$desc" ] && [ "$words" -le 35 ]; then
  ok "description is $words words (max 35)"
else
  bad "description is ${words:-missing} words (max 35)"
fi

body_start=$(awk 'BEGIN { n = 0 } /^---$/ { n++; if (n == 2) { print NR + 1; exit } }' "$SKILL/SKILL.md")
body_lines=$(awk -v s="$body_start" 'NR >= s' "$SKILL/SKILL.md" | wc -l | tr -d ' ')
if [ -n "$body_start" ] && [ "$body_lines" -le 150 ]; then
  ok "body is $body_lines lines (max 150)"
else
  bad "body is ${body_lines:-0} lines (max 150)"
fi

truth "source line names pinned upstream" grep -q 'Adapted from \[latent-spaces/brag\].*51a7c5adb8d8dbd766882b12aa35dd167dfa358f' "$SKILL/SKILL.md"
truth "source line names MIT and copyright" grep -q 'MIT, (c) 2026 Shunit Haviv Hakimi' "$SKILL/SKILL.md"

for opt in --tone --theme --format --duration --no-music --no-sfx --title --voice; do
  truth "option $opt is documented" grep -qF -- "$opt" "$SKILL/SKILL.md"
done

for step in 'step-1-inspect.md' 'step-2-plan.md' 'step-3-compose.md' 'step-4-deliver.md' 'theme-world.md' 'audio.md' 'tones.md' 'slim.md' 'scripts/check-tools.sh' 'scripts/check-theme.sh' 'assets/MANIFEST.md' 'assets/music/README.md' 'assets/sfx/sfx-analysis.md'; do
  truth "SKILL links $step" grep -qF -- "$step" "$SKILL/SKILL.md"
done

for f in references/step-1-inspect.md references/step-2-plan.md references/step-3-compose.md references/step-4-deliver.md references/theme-world.md references/audio.md references/tones.md scripts/check-tools.sh scripts/check-theme.sh; do
  truth "vendor file $f" test -f "$SKILL/$f"
done

mp3=$(find "$SKILL/assets/music" -maxdepth 1 -name '*.mp3' | wc -l | tr -d ' ')
[ "$mp3" -ge 5 ] && ok "bundled music tracks ($mp3)" || bad "bundled music tracks ($mp3, need 5)"
sfx=$(find "$SKILL/assets/sfx" -type f \( -name '*.ogg' -o -name '*.wav' \) | wc -l | tr -d ' ')
[ "$sfx" -ge 200 ] && ok "bundled SFX files ($sfx)" || bad "bundled SFX files ($sfx, need 200+)"
truth "music cues metadata present" grep -q 'music-cues.json' "$SKILL/assets/MANIFEST.md"

truth "music license and credit recorded" grep -q 'Music: Sascha Ende, ende.app (CC BY 4.0)' "$SKILL/assets/music/README.md"
truth "music is CC BY 4.0 not MIT" grep -q 'CC BY 4.0' "$SKILL/assets/music/README.md"
truth "music README excludes MIT" grep -q 'not covered by the repo.s MIT license' "$SKILL/assets/music/README.md"
truth "SFX source and CC0 recorded" grep -q 'CC0.*Kenney.nl' "$SKILL/references/audio.md"

truth "upstream MIT license vendored" grep -q 'Copyright (c) 2026 Shunit Haviv Hakimi' "$ROOT/licenses/latent-spaces-brag.txt"
truth "upstream license is MIT text" grep -q 'MIT License' "$ROOT/licenses/latent-spaces-brag.txt"
truth "NOTICE names upstream commit" grep -q '51a7c5adb8d8dbd766882b12aa35dd167dfa358f' "$ROOT/NOTICE.md"
truth "NOTICE names music credit" grep -q 'Music: Sascha Ende, ende.app (CC BY 4.0)' "$ROOT/NOTICE.md"
truth "NOTICE records CC BY 4.0" grep -q 'CC BY 4.0' "$ROOT/NOTICE.md"
truth "NOTICE records Kenney SFX" grep -q 'Kenney' "$ROOT/NOTICE.md"
truth "NOTICE keeps media out of MIT" grep -q 'not covered by the MIT license' "$ROOT/NOTICE.md"

# Tool-on-invocation-only: missing tools are a clear brag blocker, and install/verify
# never require Hyperframes, FFmpeg or Node 22.
truth "install.sh does not require video tools" sh -c "! grep -qiE 'hyperframes|ffmpeg|check-tools' '$ROOT/install.sh'"
truth "verify.sh does not require video tools" sh -c "! grep -qiE 'hyperframes|ffmpeg|check-tools' '$ROOT/verify.sh'"

mkdir -p "$tmp/empty"
PATH="$tmp/empty" /bin/sh "$SKILL/scripts/check-tools.sh" >"$tmp/tools.out" 2>&1
rc=$?
[ "$rc" -ne 0 ] && ok "missing tools exit non-zero ($rc)" || bad "missing tools exit 0"
truth "missing tools report Node 22 blocker" grep -q 'Node 22+' "$tmp/tools.out"
truth "missing tools report FFmpeg blocker" grep -q 'FFmpeg' "$tmp/tools.out"
truth "missing tools report Hyperframes blocker" grep -q 'Hyperframes' "$tmp/tools.out"
truth "missing tools say nothing was rendered" grep -q 'Nothing was rendered' "$tmp/tools.out"
truth "missing tools run creates no render" sh -c "[ -z \"\$(find '$tmp' -name 'brag.mp4' -o -name 'brag.jpg')\" ]"

truth "SKILL checks tools before inspecting" grep -q 'check-tools.sh' "$SKILL/SKILL.md"
truth "SKILL requires a pre-build question round" grep -q 'Pre-build question round' "$SKILL/SKILL.md"

# Visual-world contract: a valid plan/brief passes, and a missing section or key fails.
mkdir -p "$tmp/theme-ok" "$tmp/theme-missing-section" "$tmp/theme-missing-key"
for f in brag-plan.md composition-brief.md; do
  cat > "$tmp/theme-ok/$f" <<'EOF'
## Visual world
- World: a fern-filled greenhouse that grows with every plant
- Theme sources: README.md "Fernway"; styles.css --fern and --moss; assets/fern-mark.svg
- Palette: #173b2a, #e8f0df, #c76b3f
- Type: Fraunces display, Inter body
- Texture/motion: soft paper grain, frond shadows, slow leaf sway
- Continuity: frond and trellis motif frames every scene; real app UI stays foreground
- New assets: none
- Pre-build confirmation: confirmed
- Assumptions: none — all world choices trace to the listed cues
EOF
done
sh "$SKILL/scripts/check-theme.sh" "$tmp/theme-ok" >"$tmp/theme-ok.out" 2>&1
rc=$?
[ "$rc" -eq 0 ] && ok "theme check accepts a grounded plan and brief" || bad "theme check rejects a grounded plan and brief"
truth "theme check reports ok" grep -q 'theme check: ok' "$tmp/theme-ok.out"
truth "theme check has no sed errors" sh -c "! grep -q 'sed:' '$tmp/theme-ok.out'"

for f in brag-plan.md composition-brief.md; do
  if [ "$f" = brag-plan.md ]; then
    grep -v '^## Visual world$' "$tmp/theme-ok/$f" > "$tmp/theme-missing-section/$f"
  else
    cp "$tmp/theme-ok/$f" "$tmp/theme-missing-section/$f"
  fi
done
sh "$SKILL/scripts/check-theme.sh" "$tmp/theme-missing-section" >"$tmp/theme-missing-section.out" 2>&1
rc=$?
[ "$rc" -ne 0 ] && ok "theme check rejects a missing Visual world section" || bad "theme check accepts a missing Visual world section"
truth "theme check reports the missing section" grep -q 'no ## Visual world section' "$tmp/theme-missing-section.out"

cp "$tmp/theme-ok/brag-plan.md" "$tmp/theme-missing-key/brag-plan.md"
cp "$tmp/theme-ok/composition-brief.md" "$tmp/theme-missing-key/composition-brief.md"
grep -v '^- Assumptions:' "$tmp/theme-missing-key/brag-plan.md" > "$tmp/theme-missing-key/brag-plan.md.tmp"
mv "$tmp/theme-missing-key/brag-plan.md.tmp" "$tmp/theme-missing-key/brag-plan.md"
sh "$SKILL/scripts/check-theme.sh" "$tmp/theme-missing-key" >"$tmp/theme-missing-key.out" 2>&1
rc=$?
[ "$rc" -ne 0 ] && ok "theme check rejects a missing Assumptions key" || bad "theme check accepts a missing Assumptions key"
truth "theme check reports the missing key" grep -q 'missing.*Assumptions' "$tmp/theme-missing-key.out"

mkdir -p "$tmp/theme-assumption" "$tmp/theme-placeholder" "$tmp/theme-bad-asset"
cp "$tmp/theme-ok/brag-plan.md" "$tmp/theme-assumption/brag-plan.md"
cp "$tmp/theme-ok/composition-brief.md" "$tmp/theme-assumption/composition-brief.md"
sed 's/^- Pre-build confirmation:.*/- Pre-build confirmation: assumptions recorded/' "$tmp/theme-assumption/brag-plan.md" > "$tmp/theme-assumption/brag-plan.md.tmp"
mv "$tmp/theme-assumption/brag-plan.md.tmp" "$tmp/theme-assumption/brag-plan.md"
sh "$SKILL/scripts/check-theme.sh" "$tmp/theme-assumption" >"$tmp/theme-assumption.out" 2>&1
rc=$?
[ "$rc" -ne 0 ] && ok "theme check rejects assumptions recorded with Assumptions none" || bad "theme check accepts assumptions recorded with Assumptions none"
truth "theme check reports the assumptions contradiction" grep -q 'assumptions recorded but Assumptions is none' "$tmp/theme-assumption.out"

cp "$tmp/theme-ok/brag-plan.md" "$tmp/theme-placeholder/brag-plan.md"
cp "$tmp/theme-ok/composition-brief.md" "$tmp/theme-placeholder/composition-brief.md"
sed 's/^- World:.*/- World: [one sentence naming the concrete world]/' "$tmp/theme-placeholder/brag-plan.md" > "$tmp/theme-placeholder/brag-plan.md.tmp"
mv "$tmp/theme-placeholder/brag-plan.md.tmp" "$tmp/theme-placeholder/brag-plan.md"
sh "$SKILL/scripts/check-theme.sh" "$tmp/theme-placeholder" >"$tmp/theme-placeholder.out" 2>&1
rc=$?
[ "$rc" -ne 0 ] && ok "theme check rejects an unfilled placeholder" || bad "theme check accepts an unfilled placeholder"
truth "theme check reports the placeholder" grep -q 'unfilled placeholder for World' "$tmp/theme-placeholder.out"

cp "$tmp/theme-ok/brag-plan.md" "$tmp/theme-bad-asset/brag-plan.md"
cp "$tmp/theme-ok/composition-brief.md" "$tmp/theme-bad-asset/composition-brief.md"
sed 's/^- New assets:.*/- New assets: an extra flower/' "$tmp/theme-bad-asset/brag-plan.md" > "$tmp/theme-bad-asset/brag-plan.md.tmp"
mv "$tmp/theme-bad-asset/brag-plan.md.tmp" "$tmp/theme-bad-asset/brag-plan.md"
sh "$SKILL/scripts/check-theme.sh" "$tmp/theme-bad-asset" >"$tmp/theme-bad-asset.out" 2>&1
rc=$?
[ "$rc" -ne 0 ] && ok "theme check rejects a new asset without a theme cue" || bad "theme check accepts a new asset without a theme cue"
truth "theme check reports the missing asset cue" grep -q 'New assets needs a theme cue' "$tmp/theme-bad-asset.out"

for key in 'World' 'Theme sources' 'Palette' 'Type' 'Texture/motion' 'Continuity' 'New assets' 'Pre-build confirmation' 'Assumptions'; do
  truth "theme-world documents $key" grep -qF -- "- $key:" "$SKILL/references/theme-world.md"
  truth "slim documents $key" grep -qF -- "- $key:" "$SKILL/slim.md"
done
truth "SKILL carries the pre-build skip rule" grep -q 'no questions' "$SKILL/SKILL.md"
truth "slim carries the pre-build skip rule" grep -q 'no questions' "$SKILL/slim.md"
truth "slim theme-world link resolves" test -f "$SKILL/references/theme-world.md"
truth "slim links theme-world at the reference path" grep -qF 'references/theme-world.md' "$SKILL/slim.md"
truth "theme-world defines theme transitions" grep -q '## Theme transitions' "$SKILL/references/theme-world.md"
truth "theme-world requires shared-element morphs" grep -q 'shared-element morph' "$SKILL/references/theme-world.md"
truth "theme-world forbids full-frame covers" grep -q 'No full-screen wash' "$SKILL/references/theme-world.md"
truth "slim requires shared-element morphs" grep -q 'shared-element morph' "$SKILL/slim.md"
truth "step-2 plans morph transitions" grep -q 'Transition morph' "$SKILL/references/step-2-plan.md"
truth "step-3 requires shared-element morphs" grep -q 'shared-element morph' "$SKILL/references/step-3-compose.md"
truth "themed fixture app exists" test -f "$ROOT/dev/tests/fixtures/brag-theme/app/README.md"
truth "themed fixture has a fern cue" grep -q 'fern' "$ROOT/dev/tests/fixtures/brag-theme/app/README.md"
sh "$SKILL/scripts/check-theme.sh" "$ROOT/dev/tests/fixtures/brag-theme/plan" >"$tmp/theme-fixture.out" 2>&1
rc=$?
[ "$rc" -eq 0 ] && ok "themed fixture plan passes theme check" || bad "themed fixture plan fails theme check"
truth "themed fixture plan is grounded in the mark" grep -q 'fern-mark.svg' "$ROOT/dev/tests/fixtures/brag-theme/plan/brag-plan.md"
truth "themed fixture plan names the product world" grep -q 'World: A close, humid fern glasshouse' "$ROOT/dev/tests/fixtures/brag-theme/plan/brag-plan.md"
truth "slim documents --theme" grep -qF -- '--theme' "$SKILL/slim.md"
truth "slim requires a Visual world section" grep -q '## Visual world' "$SKILL/slim.md"
truth "slim writes a composition brief" grep -q 'composition-brief.md' "$SKILL/slim.md"
truth "slim runs the theme checker" grep -q 'check-theme.sh' "$SKILL/slim.md"
truth "slim requires pre-build questions" grep -q 'pre-build' "$SKILL/slim.md"
truth "README describes brag visual world" grep -q 'visual world' "$ROOT/README.md"
truth "NOTICE records brag visual-world change" grep -q 'visual-world' "$ROOT/NOTICE.md"

truth "README lists brag" grep -qF '`brag`' "$ROOT/README.md"
truth "router maps launch video to brag" grep -q '| .*launch video.* | `brag` |' "$ROOT/skills/router/SKILL.md"
truth "verify.sh runs brag-test" grep -q 'tests/brag-test.sh' "$ROOT/verify.sh"

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
