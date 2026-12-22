---
name: product-ui
description: Design and build product interfaces with a style gate, real content, derived tokens, 1440/390 rendered screenshot proof and accessibility/contrast checks. Use for web pages, app screens and design systems.
---

# product-ui

> Original to this repo; adapted from the user's design-skill draft at [KoZsombat/design-skill](https://github.com/KoZsombat/design-skill) commit `748f54b392eb904b221cd275814b2ce19f617701`. Changes: local description/body budget, stack-neutral skill rules, checklist and runtime-proof wiring.

Related: `browser-verify` (fallback: drive the rendered page with the available browser tool and capture 1440 and 390 screenshots and console errors and accessibility tree), `verify` (fallback: run the project's checks and inspect the artifact)

Goal: interfaces that look designed by a small, opinionated product team, not generated. Replicate principles (restraint, density, precision, speed, honest copy); never copy logos, illustrations, brand copy or proprietary assets.

The user's stated constraints beat existing tokens/components, which beat this skill, which beats generic defaults. State a conflict in one line and follow the user.

## Workflow

### 1. First turn: the question gate

Creating a site or app is never started from guessed taste. Unless the user opts out ("no questions", "just build it"), your first response is intake only: no code, no `STYLE.md`, no file written, then wait.

Ask in one batch, skipping answers already in `STYLE.md`, the brief or the codebase; give 2-4 concrete options with one recommendation where it is a choice:

1. **What is it?** Surface, subject, audience, one job, real content/data. Mine footer/about/metadata for facts with a source (`fact | source | where`).
2. **Main colour.** A hex the user picks; never choose silently. If none, propose 2-3 exact hexes labelled *Proposed* and wait.
3. **Style question.** In words: "How should this feel and look? Give 3-5 adjectives, what to avoid, and any sites or brands you like and what you like in each." Never offer a preset menu or gallery. If they cannot answer, propose 2-3 concrete written directions (no names) and wait.
4. **Mode and density.** Light/dark/system; compact/comfortable/large.
5. **Hates and constraints.** Named patterns to avoid; existing brand, fonts, logo, assets.
6. **Product-only gate.** Platform/stack, data shape/storage, accounts/sharing, offline/sync and **Retention stance**: `none` default; `habit`, `social` or `combined` only when the brief asks. Never add points, streaks, leaderboards, notifications or gamification by default.

Record answers verbatim plus derived values and tokens in a compact `STYLE.md` (≤25 lines; template in `assets/STYLE.template.md`) with Stack, Retention stance, Decisions log, Open decisions and Terms. If a harness cannot wait, ask and stop naming the missing questions; never guess colour or style.

### 2. Load or build the style profile

Read `STYLE.md` if present. Otherwise gather the gate answers and read `references/styles.md`; an existing codebase means update mode. Write one sentence each: what it is, who uses it and when, the one job, the platform.

Turn the style words into a one-off system: type voice, radius ladder, surface logic, density/measure, motion budget and colour use. Do not map them to preset names or copy an exemplar's look.

- **Style variants:** when the direction is still open, run `python3 scripts/style_variants.py brief.json --out variants/` (shape: `--schema`; guide: `references/style-variants.md`). It writes five static first-screen variants from the user's copy and main colour; let the user pick; record the direction in `STYLE.md`. Variants are seeds, never templates.
- **Flow prototype:** apps and multi-screen flows only. Build a throwaway `prototype/<flow>.html` with the 2-3 core screens and real interactions (add, complete, empty, error, recovery); verify at 1440 and 390; record accepted changes. Skip for static or one-screen pages; detail in `references/surfaces.md` §13.

### 3. Own-world gate and composition plan

Before tokens or markup, write three lines: the default the category predicts; what this subject earns instead; ONE signature move at real scale. Spend boldness there and keep the rest quiet.

Write a six-line layout plan in `STYLE.md`: hero family (artifact/product-first only when real product UI exists; otherwise text-led, editorial, proof-led, catalog or committed colour band), argument order from real content, section rhythm (at least three distinct layouts for a landing), shell decisions, signature move, and content object → layout. Compare with the previous site built in this project: if three or more of hero family, argument order, rhythm, shell and signature move match, change at least two. Exemplars calibrate finish only, never structure.

### 4. Load references selectively

Start with `BUILD.md` for standard landings, or `references/build-guide.md` for bespoke builds and updates. Open a deeper reference only for a named gap or failed check: `references/extract-taste.md`, `premium.md`, `details.md`, `landing-references.md`, `ai-startups.md`, `mobile.md`, `surfaces.md`, `devices.md`, `production.md`, `design-system-loop.md`, `feedback-loop.md`, `multi-page.md`, `components.md`, `brands.md`.

### 5. Tokens before markup

Derive everything from the user's main colour with `python3 scripts/palette.py --main "#hex"` (contrast-checked light/dark; `--accent` is the golden-angle emphasis hue, `--tone-light`/`--tone-dark` are derived tones). Use `--tonal` when keeping an existing brand hue. Start from `assets/tokens.css` for web, `assets/tokens.json` for apps, and map to the platform theme. Write the style lock: spacing 0/4/8/12/16/24/32/48 (64/96 for marketing); five UI type sizes plus at most three display sizes; weights 400/500/600; at most four radii (0, control, panel, pill); semantic status colours only. Never invent values mid-build.

### 6. Build real content and every state

Real labels, data and states; never invent reviews, stats, awards or fake chrome. Fill the first viewport at 1440 and 390 with real evidence (product scene when one exists, owned image, proof data or typographic composition). Write every state: default, hover, press, focus, disabled, loading, empty, error, success. For a flow, write the 7-line flow spec first: entry trigger → steps → per-step states → failure/exit → handoff → return moment → payoff/peak-end → first-session value. Apps and flows prototype before the real build; static landings skip that.

### 7. Polish pass

Apply `references/details.md`: edges and radii, hover/press/focus, instant feedback, purposeful icon motion, text details. Use `assets/details.css` and `assets/feedback.js` where useful. Keep one flat radius across rounded controls/cards/chips; nested inner = outer − padding; no double divider lines; selects get a positioned chevron at least 14px from the right with `padding-right:40px`.

### 8. Verify with tools, then look

Run `python3 scripts/design_lint.py <paths>` and fix every failure and every warning you cannot justify with `--style STYLE.md`. For a renderable page run `bun scripts/check.mjs <file.html> --scheme dark --out /tmp/ui-check` (or `--url` for a dev server): zero deps, 1440×900 + true 390×844 PNGs, overflow, console errors, unnamed controls, <12px text and small touch targets. View both PNGs and fix real problems. `scripts/shot.py` is an optional deeper pass. Add `--states` for hidden panels or `--flows <flow.json>` for click-through proof. If you cannot render, do a mental render against 844/900px and report the gap honestly. Stop after three passes; complete the checklist in `references/checklist.md` and follow `references/verification.md` for combining this proof with browser-driven flow evidence.

### Update mode

See `BUILD.md` and `references/build-guide.md`. Audit first: `design_lint.py --report baseline.json`, `scripts/inspect_styles.py`, read all copy incl. footer/about, run the Swap test and claims audit, mine facts into `STYLE.md`, promote visitor-critical facts into the hero. Generic/slop or explicit redesign → propose rebuild-from-facts keeping routes/URLs, accessible names, real content contracts and user assets, with a new bespoke composition. Otherwise take the smallest diff: reuse tokens/components, design new states in the existing voice, and run `design_lint.py --baseline baseline.json` for zero new failures. A token change is a migration: touch every occurrence and recheck contrast.

## Floor rules (never bend)

- Accessible contrast: body text 4.5:1, large text and UI boundaries 3:1; meaning never colour-only; light and dark both work; visible `:focus-visible` ring; keyboard operation end to end; `prefers-reduced-motion` handled; only opacity/transform animated.
- Semantic structure: one `<h1>`, labelled controls, real alt text, tables with headers, forms with visible labels above inputs and inline errors naming the fix.
- States for everything: default, hover, press, focus, disabled, loading, empty, error, success. Fixed/reserved height across state swaps; disclosures animate open and close; loading skeletons shaped like the content; toasts name the action and offer undo where safe.
- Real content and sourced numbers: every figure has a source, date or `data-pending`; no unsourced proof, streak guilt, random rewards, fake urgency or confirmshaming; no leaked build details or banned buzzwords.
- Mobile is a second composition at ≤760px: one screen one job, 44px+ targets, no horizontal overflow except intentional scrollers, no desktop grid shrunk into a phone frame.
- One system per product: one token source, at most four radii, three weights, no raw hex outside token blocks, no remote image URLs that will not load.

## Slop audit

Slop is the statistical average of training data wearing a template. Apply the motivated-move test to every element: does it orient, communicate state or guide attention? If it only announces craft, delete it; a deliberate exception needs `design-allow: rule-id reason`. Machine checks cover gradients/glass/pulse, `transition: all`, hover scale, default purples, under-12px text, invented stats, unsourced claims, emoji icons, clickable divs, missing landmarks/labels/focus/reduced-motion/viewport/lang, long headlines, crowded radii/type sizes and border-plus-shadow. Judgment checks: identical three-card rows, cards inside cards, fake browser/phone chrome, centered everything, scroll-triggered fade-ups on every section, hover-lift on every card, equal-weight CTAs, default library themes, engagement that only makes the product stickier. Replace with real product/data, restrained neutral surfaces, one main colour and one derived accent, varied section structure, one signature move, and motion only in response to action.

## Assets, scripts and references

- Build path: `BUILD.md` (standard landing JSON spec + `scripts/scaffold.py`); `references/build-guide.md` (bespoke/update floor); `scripts/check.mjs` (`--url`, `--states`, `--flows`), `scripts/shot.py`, `scripts/design_lint.py`, `scripts/palette.py`, `scripts/plan_check.py`, `scripts/design_system.py`, `scripts/inspect_styles.py`, `scripts/style_variants.py`, `scripts/check_docs.py`.
- Tokens/styles: `assets/STYLE.template.md`, `assets/tokens.css`, `assets/tokens.json`, `assets/details.css`, `assets/feedback.js`.
- Calibration exemplars (finish only, never structure): `assets/exemplars/app-banking.html`, `assets/exemplars/app-habit.html`, `assets/exemplars/style-consumer-soft.html`, `assets/exemplars/style-dense-instrument.html`, `assets/exemplars/style-editorial.html`, `assets/exemplars/style-glass-depth.html`, `assets/exemplars/style-landing-bold.html`, `assets/exemplars/style-luxury.html`, `assets/exemplars/style-playful.html`, `assets/exemplars/style-quiet-mono.html`, `assets/exemplars/style-techy-sharp.html`.
- Flow fixtures: `fixtures/flows/form-dialog.html`, `fixtures/flows/form-dialog.json`, `fixtures/flows/lexi.json`.
- References: `references/styles.md`, `references/premium.md`, `references/details.md`, `references/landing-references.md`, `references/ai-startups.md`, `references/brands.md`, `references/mobile.md`, `references/surfaces.md`, `references/devices.md`, `references/production.md`, `references/design-system-loop.md`, `references/feedback-loop.md`, `references/multi-page.md`, `references/components.md`, `references/extract-taste.md`, `references/style-variants.md`, `references/checklist.md`, `references/verification.md`.

## Verified scope

End-to-end verified: single-file HTML/CSS/JS with `design_lint.py`, `check.mjs` (file, `--url`, `--states`, `--flows`), `palette.py`, `plan_check.py`, `scaffold.py --verify`. Other stacks are guidance-only: no stack-specific token emitter, fixture or recorded native/CSR verification yet. Evidence limits: no independent benchmark, competitor matrix, independent user study or blind eval; speed figures in the upstream repo are historical fixed-brief measurements (n=2 per arm).
