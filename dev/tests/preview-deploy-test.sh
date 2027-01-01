#!/bin/sh
# Proves the host-neutral PR preview contract in workplace, ship and verify.
# usage: sh dev/tests/preview-deploy-test.sh
set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
WORKPLACE="$ROOT/skills/workplace/SKILL.md"
PLAN="$ROOT/skills/workplace/references/plan.md"
SHIP="$ROOT/skills/ship/SKILL.md"
VERIFY="$ROOT/skills/verify/SKILL.md"
DRIVER="$ROOT/skills/verify/references/surface-driver.md"
VERIFY_SH="$ROOT/verify.sh"

pass=0
fail=0
ok()  { pass=$((pass + 1)); printf 'ok    %s\n' "$1"; }
bad() { fail=$((fail + 1)); printf 'FAIL  %s\n' "$1"; }

truth() { label=$1; shift; if "$@" >/dev/null 2>&1; then ok "$label"; else bad "$label"; fi; }
falsy() { label=$1; shift; if "$@" >/dev/null 2>&1; then bad "$label"; else ok "$label"; fi; }

for f in "$WORKPLACE" "$PLAN" "$SHIP" "$VERIFY" "$DRIVER"; do
  truth "exists: ${f#"$ROOT/"}" test -f "$f"
done

# Workplace plans the host-neutral preview contract, including none with a reason.
if [ -f "$PLAN" ]; then
  truth "plan has ## Preview section" grep -q '^## Preview$' "$PLAN"
  truth "plan names preview command or URL" grep -qi 'preview command or URL' "$PLAN"
  truth "plan names CI preview job" grep -qi 'CI preview job' "$PLAN"
  truth "plan uses docs/evidence/<slug>/ for preview evidence" grep -q 'docs/evidence/<slug>/' "$PLAN"
  truth "plan records none with a reason" grep -qiE 'none[^.]*reason|reason[^.]*none' "$PLAN"
  truth "plan keeps the preview contract host-neutral" grep -qi 'host-neutral' "$PLAN"
  truth "plan create track carries the preview contract" sed -n '/## Create track/,/## Refactor track/p' "$PLAN" | grep -qi 'Preview contract'
  truth "plan refactor track carries the preview contract" sed -n '/## Refactor track/,/## Operate track/p' "$PLAN" | grep -qi 'preview contract'
  truth "plan operate track carries the preview contract" sed -n '/## Operate track/,/## Start the loop/p' "$PLAN" | grep -qi 'preview contract'

  m=$(grep -n '^## Mode$' "$PLAN" | head -n 1 | cut -d: -f1)
  a=$(grep -n '^## Audit$' "$PLAN" | head -n 1 | cut -d: -f1)
  p=$(grep -n '^## Preview$' "$PLAN" | head -n 1 | cut -d: -f1)
  s=$(grep -n '^## Steps$' "$PLAN" | head -n 1 | cut -d: -f1)
  l=$(grep -n '^## Start the loop$' "$PLAN" | head -n 1 | cut -d: -f1)
  if [ -n "$m" ] && [ -n "$a" ] && [ -n "$p" ] && [ -n "$s" ] && [ -n "$l" ] && \
     [ "$m" -lt "$a" ] && [ "$a" -lt "$p" ] && [ "$p" -lt "$s" ] && [ "$s" -lt "$l" ]; then
    ok "plan keeps existing section order with Preview before Steps"
  else
    bad "plan section order: Mode=$m Audit=$a Preview=$p Steps=$s Loop=$l"
  fi
fi

if [ -f "$WORKPLACE" ]; then
  truth "workplace skill names the preview contract" grep -qi 'Preview contract' "$WORKPLACE"
  truth "workplace skill names preview command or URL" grep -qi 'preview command or URL' "$WORKPLACE"
  truth "workplace skill names CI preview job" grep -qi 'CI preview job' "$WORKPLACE"
  truth "workplace skill names the preview evidence path" grep -q 'docs/evidence/<slug>/' "$WORKPLACE"
  truth "workplace skill records none with a reason" grep -qiE 'none[^.]*reason|reason[^.]*none' "$WORKPLACE"
  truth "workplace skill keeps the preview contract host-neutral" grep -qi 'host-neutral' "$WORKPLACE"
fi

# Ship gates merge on the configured preview and discloses none honestly.
if [ -f "$SHIP" ]; then
  gate=$(sed -n '/^## Merge gate$/,/^## /p' "$SHIP")
  printf '%s\n' "$gate" | grep -qi 'preview' && ok "ship merge gate has a preview check" || bad "ship merge gate lacks a preview check"
  printf '%s\n' "$gate" | grep -qF 'latest head' && ok "ship merge gate checks the latest head" || bad "ship merge gate does not check the latest head"
  printf '%s\n' "$gate" | grep -qiF 'screenshots and logs' && ok "ship merge gate requires screenshots and logs" || bad "ship merge gate lacks screenshots and logs"
  printf '%s\n' "$gate" | grep -qF 'preview URL' && ok "ship merge gate names the preview URL" || bad "ship merge gate lacks the preview URL"
  printf '%s\n' "$gate" | grep -qF 'docs/evidence/<slug>/' && ok "ship merge gate attaches the preview evidence path" || bad "ship merge gate lacks the evidence path"
  printf '%s\n' "$gate" | grep -qiE 'none.*(no preview|not checked)|no preview.*(checked|none)' && ok "ship merge gate discloses none honestly" || bad "ship merge gate does not disclose none"

  truth "ship procedure checks the PR preview" grep -qF 'Check the PR preview' "$SHIP"
  truth "ship procedure deploys or confirms via the CI preview job" grep -qF 'CI preview job' "$SHIP"
  truth "ship procedure says do not pretend when none" grep -qF 'do not pretend it was checked' "$SHIP"
  truth "ship output has a Preview row" grep -qF '## Preview' "$SHIP"
  truth "ship keeps ready mode from merging" grep -qF 'ready mode never merges' "$SHIP"
  truth "ship keeps the explicit-only merge rule" grep -qF "Never merge without the user's explicit request" "$SHIP"
fi

# Verify allows runtime proof against the configured preview URL through surface/1.
if [ -f "$VERIFY" ]; then
  truth "verify names the configured preview URL" grep -qF 'preview URL' "$VERIFY"
  truth "verify captures preview screenshots and logs" grep -qiF 'screenshots and logs' "$VERIFY"
  truth "verify routes preview proof through the surface contract" grep -qF 'surface contract' "$VERIFY"
  truth "verify mentions the preview evidence row" grep -qF 'preview evidence row' "$VERIFY"
  truth "verify uses docs/evidence/<slug>/ for preview evidence" grep -qF 'docs/evidence/<slug>/' "$VERIFY"
  truth "verify reports none preview as no preview configured" grep -qF 'no preview configured' "$VERIFY"
fi

if [ -f "$DRIVER" ]; then
  truth "surface driver has a configured PR preview section" grep -qF 'Configured PR preview' "$DRIVER"
  truth "surface driver names the preview URL" grep -qF 'preview URL' "$DRIVER"
  truth "surface driver names the CI preview job" grep -qF 'CI preview job' "$DRIVER"
  truth "surface driver checks the latest head" grep -qF 'latest head' "$DRIVER"
  truth "surface driver reports the preview evidence row" grep -qF 'preview evidence row' "$DRIVER"
  truth "surface driver stays host-neutral with no provider-specific adapter" grep -qiE 'host-neutral.*no provider-specific adapter|no provider-specific adapter' "$DRIVER"
  truth "surface driver discloses none" grep -qF 'records `none`' "$DRIVER"
fi

# No provider-specific preview rules or CLI calls leak into the skills.
PROVIDERS='(vercel|netlify|cloudflare|heroku|flyctl|fly\.io|railway|render\.com|surge\.sh|pages\.dev|workers\.dev|firebase|aws|azure|gcp|amplify|gh-pages|wrangler)'
for f in "$WORKPLACE" "$PLAN" "$SHIP" "$VERIFY" "$DRIVER"; do
  falsy "no provider-specific preview rule in ${f#"$ROOT/"}" \
    grep -qiE "(^|[^a-z])$PROVIDERS([^a-z]|$)" "$f"
done

truth "verify.sh runs preview-deploy-test" grep -qF 'tests/preview-deploy-test.sh' "$VERIFY_SH"

printf '\n%s passed, %s failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
