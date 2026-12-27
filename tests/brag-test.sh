#!/bin/sh
# brag skill contract: budgets, upstream pin, licenses, bundled assets,
# media credits, slim handoff and invocation-only tool requirement.
# usage: sh tests/brag-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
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

for opt in --tone --format --duration --no-music --no-sfx --title --voice; do
  truth "option $opt is documented" grep -qF -- "$opt" "$SKILL/SKILL.md"
done

for step in 'step-1-inspect.md' 'step-2-plan.md' 'step-3-compose.md' 'step-4-deliver.md' 'audio.md' 'tones.md' 'slim.md' 'scripts/check-tools.sh' 'assets/MANIFEST.md' 'assets/music/README.md' 'assets/sfx/sfx-analysis.md'; do
  truth "SKILL links $step" grep -qF -- "$step" "$SKILL/SKILL.md"
done

for f in references/step-1-inspect.md references/step-2-plan.md references/step-3-compose.md references/step-4-deliver.md references/audio.md references/tones.md scripts/check-tools.sh; do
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
truth "README lists brag" grep -qF '`brag`' "$ROOT/README.md"
truth "router maps launch video to brag" grep -q '| .*launch video.* | `brag` |' "$ROOT/skills/router/SKILL.md"
truth "verify.sh runs brag-test" grep -q 'tests/brag-test.sh' "$ROOT/verify.sh"

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
