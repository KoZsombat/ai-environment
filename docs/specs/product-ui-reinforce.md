# Product-ui reinforcement: free direction, enforced principles, tokens and art
Status: ready
Tracker: none

## Change brief
- Problem: the compacted product-ui kept slop/a11y basics but dropped most of the requested UI/UX playbook, art generation, prompt coaching, token/type/radius/spacing/motion enforcement; old site-exemplar galleries caused sameness.
- Outcome: product-ui takes free user look input, coaches vague prompts to concrete directions, generates contrast-checked tokens and deterministic free SVG art/marks, and enforces researched slop/style/UX/accessibility/performance principles without presets or borrowed site galleries.
- Non-goals: no restored site exemplars, fixed scene gallery, external image API, or new dependencies; no rewrite of the landing site or unrelated skills.

## Decided
- Input: `direction.md` look intake + prompt coaching + brand worksheet + DESIGN.md template.
- Technical system: `systems.md` + `tokens.py` semantic CSS/JSON from user main colour/mode/density/radius/fonts; its generated tokens enforce type/spacing/radius/colour/motion rules.
- Art: `art.md` + deterministic `art.py` backdrop/mark generator and SVG checker from brief words/palette/seed/composition (free, no fixed scene list); host image prompt contract retained.
- Enforcement: extended `design_lint.py` with typography, spacing, radius, shadow, raw-colour, motion, metadata, heading-order, input/button/form, multiple-primary and style rules; extended `check.mjs` with text contrast, heading order, unfocusable controls, 24px/44px targets, 320×568 narrow and 720×450 (200% zoom) layouts.
- Research: added 2026 AI-slop study findings, WCAG 2.2 focus/target criteria, NN/g cognitive load/heuristics, validation nuance, Material/Chrome/Apple motion, EU Digital Fairness proposal + dark patterns, Core Web Vitals thresholds, prompt research, generative art/brand research; all cited in references.
- Tests: `tests/product-ui-test.sh` updated for 12 files, all references/tools, new lint rules, clean/fixture contrast, tokens generator failure/success, deterministic art/mark/check, browser narrow/zoom/contrast/targets and bad-fixture rejection.

## Verify
ACCEPT: `sh verify.sh`
Also checked manually: clean fixture 0 failures/0 warnings; bad fixture 31 failures/33 warnings; tokens 16/16 contrast pairs (8/8 dark-only); art determinism same sha256; landing site checks 74/0; skills budget 727/0; product-ui 121/0.
