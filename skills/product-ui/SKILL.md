---
name: product-ui
description: Design product interfaces with style/Figma gates, tokens, design board, brand/motion checks, 1440/390 proof and accessibility. Use for pages, apps or design systems.
---

# product-ui

> Original to this repo; adapted from the user's design-skill draft at [KoZsombat/design-skill](https://github.com/KoZsombat/design-skill) commit `e9380690d872bea8511340291fef069245dcd00b`. Changes: local description/body budget, stack-neutral skill rules, updated design board/art/stack scope, checklist and runtime-proof wiring.

Related: `browser-verify` (fallback: drive the rendered page with the available browser tool and capture 1440 and 390 screenshots and console errors and accessibility tree), `verify` (fallback: run the project's checks and inspect the artifact)

Goal: interfaces that look designed by a small, opinionated product team, not generated. Replicate principles (restraint, density, precision, speed, honest copy); never copy logos, illustrations, brand copy or proprietary assets.

The user's stated constraints beat existing tokens/components, which beat this skill, which beats generic defaults. State a conflict in one line and follow the user. The floor (accessibility, focus, keyboard, reduced motion, semantic structure, real sourced content, no dark patterns, no leaked build, every state, one system per product) never bends; house defaults can be overridden by a style profile with a stated reason.

## Workflow

### 1. First turn: the question gate

Creating a site or app is never started from guessed taste. Unless the user explicitly opts out ("no questions", "just build it"), your first response is intake only: no code, no `STYLE.md`, no file written, then wait.

Ask in one batch, skipping answers already in `STYLE.md`, the brief or the codebase; give 2-4 concrete options with one recommendation where it is a choice:

1. **What is it?** Surface, subject, audience, one job, real content/data, and **the goal of the site: the primary conversion action** (star on GitHub, install, sign up, buy, book a demo — ask it explicitly; never assume install/demo/star). Mine footer/about/metadata for facts with a source (`fact | source | where`); ask once for missing facts.
2. **Main colour.** A hex the user picks; never choose silently. If none, propose 2-3 exact hexes labelled *Proposed* and wait.
3. **Style question.** In words: "How should this feel and look? Give 3-5 adjectives, what to avoid, and any sites or brands you like and what you like in each." Never offer a preset menu or gallery. If they cannot answer, propose 2-3 concrete written directions (no names) and wait.
4. **Mode and density.** Light/dark/system; compact/comfortable/large.
5. **Hates and constraints.** Named patterns to avoid; existing brand, fonts, logo, assets.
6. **Product-only gate** (apps/flows; simple landings skip): platform/stack, data shape/storage, accounts/sharing, offline/sync and **Retention stance**: `none` default; `habit`, `social` or `combined` only when the brief asks. Never add points, streaks, leaderboards, notifications or gamification by default.

Record answers verbatim plus derived values and tokens in a compact `STYLE.md` (≤25 lines; template in `assets/STYLE.template.md`) with Stack, Retention stance, Decisions log, Open decisions and Terms. If a harness cannot wait, ask and stop naming the missing questions; never guess colour or style.

### 2. Load or build the style profile

Read `STYLE.md` if present. Otherwise gather the gate answers and read `references/styles.md`; an existing codebase means update mode. Write one sentence each: what it is, who uses it and when, the one job, the platform.

Turn the style words into a one-off system: type voice, radius ladder, surface logic, density/measure, motion budget and colour use. Do not map them to preset names or copy an exemplar's look.

- **Design board (open direction):** after the gate, run `python3 scripts/design_board.py --schema`, then `python3 scripts/design_board.py init brief.json --out design/` (guide: `references/design-board.md`). It writes five art-directed examples, comparison/property questions, compact `design.json` and an editable `review.html` board. Use `serve ... --site ../real-site/index.html` to edit a local real site and export edited HTML; `apply design.json --answers answers.json --out design/` emits `final.html` after conflicts resolve. Record the chosen direction and why in `STYLE.md`; seeds and candidates are never shipped templates.
- **Figma phase:** when a Figma link or Figma MCP/plugin/exporter is available, capture frames, variables, type/spacing/radius, motion notes, component states and copy into `design/figma-handoff.json`; run `python3 scripts/figma_handoff.py design/figma-handoff.json --out design/figma-report.md` and translate variables to `palette.py` tokens (`references/figma.md`). If no connection/file exists, record `Figma: unavailable — design board used` in `STYLE.md`; never claim a file was read. Do not ship exported frames as templates.
- **Flow prototype:** apps and multi-screen flows only. Build a throwaway `prototype/<flow>.html` with the 2-3 core screens and real interactions (add, complete, empty, error, recovery); verify at 1440 and 390; record accepted changes. Skip for static or one-screen pages; detail in `references/surfaces.md` §13.

### 3. Own-world gate and composition plan

Before tokens or markup, write three lines: the default the category predicts; what this subject earns instead; ONE signature move at real scale. Spend boldness there and keep the rest quiet. Plan a distinctive brand mark (`references/brand-mark.md`), a sticky top header with a stuck state, a motion signature and equal section top/bottom rhythm (`references/motion.md`); bland/no-motion/generic-mark pages fail the existing-site verdict and are rebuilt from facts.

Write a six-line layout plan in `STYLE.md`: hero family (artifact/product-first only when real product UI exists; otherwise text-led, editorial, proof-led, catalog or committed colour band), argument order from real content, section rhythm (at least three distinct layouts for a landing), shell decisions, signature move, and content object → layout. Compare with the previous site built in this project: if three or more of hero family, argument order, rhythm, shell and signature move match, change at least two. Exemplars calibrate finish only, never structure.

### 4. Load references selectively

Start with `BUILD.md` for standard landings, or `references/build-guide.md` for bespoke builds and updates. Open a deeper reference only for a named gap or failed check: `references/extract-taste.md`, `premium.md`, `details.md`, `landing-references.md`, `ai-startups.md`, `mobile.md`, `surfaces.md`, `devices.md`, `production.md`, `design-system-loop.md`, `feedback-loop.md`, `multi-page.md`, `components.md`, `brands.md`, `design-board.md`, `art-backdrops.md`, `stacks.md`.

### 5. Tokens before markup

Derive everything from the user's main colour with `python3 scripts/palette.py --main "#hex"` (contrast-checked light/dark; `--accent` is the golden-angle emphasis hue, `--tone-light`/`--tone-dark` are derived tones). Use `--tonal` when keeping an existing brand hue; use the theme bridge in `references/stacks.md` (`palette.py --tailwind`) for the verified multi-file fixture, never raw hex or default palette classes. Start from `assets/tokens.css` for web, `assets/tokens.json` for apps, and map to the platform theme. Style lock: spacing 0/4/8/12/16/24/32/48 (64/96 for marketing); five UI type sizes plus at most three display sizes; weights 400/500/600; at most four radii (0, control, panel, pill); semantic status colours only. Never invent values mid-build.

### 6. Build real content and every state

Real labels, data and states; never invent reviews, stats, awards or fake chrome. Fill the first viewport at 1440 and 390 with real evidence (product scene when one exists, owned image, proof data, optional art backdrop or typographic composition). Write every state: default, hover, press, focus, disabled, loading, empty, error, success. For a flow, write the 7-line flow spec first: entry trigger → steps → per-step states → failure/exit → handoff → return moment → payoff/peak-end → first-session value. Apps and flows prototype before the real build; static landings skip that. Art backdrops are optional and brief-earned (`references/art-backdrops.md`): local assets or deterministic scenes only, with `data-art`, `data-layout`, `data-focal`, `data-contrast` and `aria-hidden`/`alt`/`role`; no remote images.

### 7. Polish pass

Apply `references/details.md`: edges and radii, hover/press/focus, instant feedback, purposeful icon motion, text details. Use `assets/details.css` and `assets/feedback.js` where useful. Add the motion pass from `references/motion.md`: one purposeful signature (hero entrance, slow orbit or scroll reveal), sticky header `position: sticky` with `data-stuck` toggled after 4-12px and matching scroll offsets, hover/press/copy feedback, and a reduced-motion static composition. Run `python3 scripts/brand_check.py <logo.svg>` on any new or refreshed mark (background, 3+ foreground shapes, 2+ chromatic colours); never ship a default blue-square check. Keep one flat radius across rounded controls/cards/chips; nested inner = outer − padding; no double divider lines; selects get a positioned chevron at least 14px from the right with `padding-right:40px`; sticky elements sit below sticky headers; section top/bottom padding stays equal with no zero-top overrides.

### 8. Verify with tools, then look

Run `python3 scripts/design_lint.py <paths>` and fix every failure and every warning you cannot justify with `--style STYLE.md`; landing pages (`body[data-surface="landing"]`) need keyframe/entrance motion, sticky-header CSS and in-page data (no raw `.md` download links; embed quickstart/skills/proof or link rendered HTML) or the lint fails. For a renderable page run `bun scripts/check.mjs <file.html> --scheme dark --out /tmp/ui-check` (or `--url` for a dev server): zero deps, 1440×900 + true 390×844 PNGs, overflow, console errors, unnamed controls, <12px text, small touch targets, halo, radius/dividers, art contract and hidden states. View both PNGs and fix real problems. `scripts/shot.py` is the optional deeper pass. Add `--states` for hidden panels or `--flows <flow.json>` for click-through proof; prove sticky scroll state, motion and reduced motion with a flow or browser probe. If you cannot render, do a mental render against 844/900px and report the gap honestly. Stop after three passes; complete the checklist in `references/checklist.md` and follow `references/verification.md` for combining this with browser proof.

### Update mode

See `BUILD.md` and `references/build-guide.md`, and route by stack with `references/stacks.md`. Audit first: `design_lint.py --report baseline.json`, `scripts/inspect_styles.py`, read all copy incl. footer/about, run the Swap test and claims audit, mine facts into `STYLE.md`, promote visitor-critical facts into the hero. Generic/slop or explicit redesign → propose rebuild-from-facts keeping routes/URLs, accessible names, real content contracts and user assets, with a new bespoke composition. Otherwise take the smallest diff: reuse tokens/components, design new states in the existing voice, and run `design_lint.py --baseline baseline.json` for zero new failures. A token change is a migration: touch every occurrence and recheck contrast.

## Floor rules (never bend)

- Accessible contrast: body text 4.5:1, large text and UI boundaries 3:1; meaning never colour-only; the requested mode works (light, dark or both only when explicitly requested); visible `:focus-visible` ring; keyboard operation end to end; `prefers-reduced-motion` handled; only opacity/transform animated.
- Semantic structure: one `<h1>`, labelled controls, real alt text, tables with headers, forms with visible labels above inputs and inline errors naming the fix.
- States for everything: default, hover, press, focus, disabled, loading, empty, error, success. Fixed/reserved height across state swaps; disclosures animate open and close; loading skeletons shaped like the content; toasts name the action and offer undo where safe.
- Real content and sourced numbers: every figure has a source, date or `data-pending`; no unsourced proof, streak guilt, random rewards, fake urgency or confirmshaming; no leaked build details or banned buzzwords.
- Mobile is a second composition at ≤760px: one screen one job, 44px+ targets, no horizontal overflow except intentional scrollers, no desktop grid shrunk into a phone frame.
- One system per product: one token source, at most four radii, three weights, no raw hex outside token blocks, no remote image URLs that will not load.
- Brand mark: distinctive silhouette tied to the subject, deliberate background, 3+ foreground shapes and 2+ chromatic colours; passes `scripts/brand_check.py`; no generic blue-square check or copied asset.
- Shell and rhythm: sticky header with `data-stuck`, `scroll-padding-top`/`scroll-margin-top`, equal section top/bottom padding, consistent label/caption spacing; header in normal flow/padded so it never covers hero art; show the logo once in the header (optional footer), not repeated in the hero; landing pages require purposeful keyframe/entrance motion plus reduced-motion still and keep their data in the page (no raw Markdown download links); no ordinal/index section or step labels (`01 / The loop`, numbered step badges — use plain names like "Quickstart"); give instruction-heavy how-to sections room (single column or generous spacing, not three compressed columns; landing lint `quality/numbered-section-label`).
- Mode fidelity: build only the requested mode; a dark-only brief has no light CSS, no theme toggle, no `prefers-color-scheme` swap and no second render evidence; ask before adding a second theme (landing lint `quality/unrequested-theme`).
- Colour discipline: one ground per page; the hero or one atmospheric field may carry colour, other sections reuse the ground/neutral tone with accent on type, CTA, links and data marks only; never a new full-bleed hue or coloured left/top stripe, bar or pill per section (landing lint `quality/accent-stripe`).
- Conversion goal: record the explicitly asked primary action in `STYLE.md` (`Conversion goal:`); the hero has one primary CTA matching it (GitHub-star goal = "Star on GitHub" linking the real repo; no fake star counts), with install/quickstart secondary and quiet.
- External links: every `http(s)` link opens in a new tab (`target="_blank"` + `rel="noopener noreferrer"`) with a visible external cue; in-page anchors and internal files stay in the same tab (landing lint `quality/external-link-target`).

## Slop audit

Slop is the statistical average of training data wearing a template. Apply the motivated-move test to every element: does it orient, communicate state or guide attention? If it only announces craft, delete it; a deliberate exception needs `design-allow: rule-id reason`. Machine checks cover gradients/glass/pulse, `transition: all`, hover scale, default purples, under-12px text, invented stats, unsourced claims/community counts, emoji icons, clickable divs, missing landmarks/labels/focus/reduced-motion/viewport/lang, long headlines, manual paragraph breaks, crowded radii/type sizes, border-plus-shadow, streak guilt, random rewards and remote/missing art. Judgment checks: identical three-card rows, cards inside cards, fake browser/phone chrome, centered everything, scroll-triggered fade-ups on every section, hover-lift on every card, equal-weight CTAs, house-tell budget overflow, second-wave cream+serif+terracotta defaults, fake chrome and engagement that exists only to make the product stickier.

## Assets, scripts and references

- Build path: `BUILD.md` (standard landing JSON spec + `scripts/scaffold.py`); `references/build-guide.md` (bespoke/update floor); `scripts/design_board.py`, `design_lint.py`, `palette.py`, `check.mjs`, `shot.py`, `plan_check.py`, `design_system.py`, `inspect_styles.py`, `figma_handoff.py`, `brand_check.py`.
- Tokens/styles: `assets/STYLE.template.md`, `assets/tokens.css`, `assets/tokens.json`, `assets/details.css`, `assets/feedback.js`.
- Calibration exemplars (finish only, never structure): `assets/exemplars/app-banking.html`, `app-habit.html`, `style-consumer-soft.html`, `style-dense-instrument.html`, `style-editorial.html`, `style-glass-depth.html`, `style-landing-bold.html`, `style-luxury.html`, `style-playful.html`, `style-quiet-mono.html`, `style-techy-sharp.html`.
- Flow fixtures: `fixtures/flows/form-dialog.html`, `form-dialog.json`, `lexi.json`, `board-live-edit.json`, `board-site-edit.json`. Art/design fixtures: `fixtures/design/art-sample.png`, `brief-app.json`, `brief-landing.json`; gate fixtures: `fixtures/gates/halo-double-primary.html`, `halo-waived.html`.
- Stack fixture: `fixtures/stacks/tailwind4/bun.lock`, `package.json`, `flow.json`, `index.html`, `src/app.js`, `src/input.css`, `src/palette-theme.css`, `src/palette-tokens.css`, `styles/tailwind.css` (verified by `references/stacks.md`; no framework runtime is bundled).
- References: `references/styles.md`, `premium.md`, `details.md`, `landing-references.md`, `ai-startups.md`, `brands.md`, `mobile.md`, `surfaces.md`, `devices.md`, `production.md`, `design-system-loop.md`, `feedback-loop.md`, `multi-page.md`, `components.md`, `extract-taste.md`, `design-board.md`, `figma.md`, `motion.md`, `brand-mark.md`, `art-backdrops.md`, `stacks.md`, `checklist.md`, `verification.md`.

## Verified scope

End-to-end verified: single-file HTML/CSS/JS with `design_lint.py`, `check.mjs` (file, `--url`, `--states`, `--flows`), `palette.py` (including `--tailwind`/`--tonal`), `plan_check.py`, `scaffold.py --verify`, `design_board.py`, `figma_handoff.py`, `brand_check.py`, plus the verified multi-file theme fixture in `references/stacks.md`. Existing component-framework projects use edit routing and `check.mjs --url`; no framework runtime or fixture is bundled, so no framework parity claim. Other stacks are guidance-only. Evidence limits: no independent benchmark, competitor matrix, independent user study or blind eval; speed figures in upstream notes are historical fixed-brief measurements (n=2 per arm).
