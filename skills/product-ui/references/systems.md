# Technical UI/UX system

Strong starting defaults, not laws unless marked WCAG, law or floor; the floor never bends, taste preferences live in the project's style profile. Free look, enforced structure.

Sources: WCAG 2.2 (https://www.w3.org/TR/WCAG22/), WAI focus appearance (https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html), target size (https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html), Material 3 easing/duration (https://m3.material.io/styles/motion/easing-and-duration/applying-easing-duration), Chrome motion guidance (https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/motion), Apple HIG motion (https://developer.apple.com/design/human-interface-guidelines/motion), design tokens (https://shieldthemes.com/blog/design-system-start-with-tokens), cloud-four nested corners (linked via CSS-Tricks; use the formula below), NN/g animation duration (https://www.nngroup.com/articles/animation-duration).

## Floor versus style profile

The floor (contrast, focus, keyboard, target size, semantic structure, reduced-motion, real content) always fails the linter and cannot be waived. Taste preferences (one radius, no dot markers, gradient text, shadow/weight/type counts, motion durations, raw colour, spacing scale) warn by default and fail only with `--strict` or a `DESIGN.md` `style-profile: strict`; deliberate deviations use `design-allow: rule-id reason` or `allow:` in `DESIGN.md`. Choose the project's profile from the user's brief; do not silently impose a taste rule as a floor.

## Typography

- **Families:** 1 family, or 2 (display + body); add monospace only for code/data. Choose a typeface for a reason in `DESIGN.md`; search open/licensed options with `scripts/fonts.py --look "your words" --pair` (curated shortlist, license/source, live search links, optional woff2 download); verify the license and self-host with `font-display: swap`.
- **Sizes:** app 5 (e.g. 12, 14, 16, 20, 28); marketing 5–6 (e.g. 14, 16, 20, 32, 56). Extra display sizes are exceptions with a reason.
- **Weights:** 2, at most 3 (400, 500, 600/650/700).
- **Body:** 16px for reading, 14px for dense app UI; 12px only minor labels. Inputs 16px on mobile or iOS zooms. Line-height ≈1.5 body, 1.1–1.25 headings; prose 45–75ch. Numbers in tables: tabular figures, right-aligned.
- **Copy hierarchy:** one `<h1>`, ordered headings, no ordinal/index labels as the only section title ("01 / The loop" → plain name).

## Spacing and layout

- **Scale:** 4, 8, 12, 16, 24, 32, 48, 64, 96; nothing in between except a deliberate exception. Proximity: space inside a group is smaller than between groups.
- **Padding:** buttons ~16px sideways; cards 16–24px; page sections 64–96px.
- **Control heights:** 32, 40, 48; a button and input in one row match.
- **Width:** content ~1100–1280px, prose ~680px (45–75ch). Every element aligns with something. Mobile is a second composition, not a shrunken desktop grid.
- **Full-bleed art:** mark full-bleed media/background layers with `data-bleed="full"`. Never nest them in `.container` or a padded section, and put **zero padding/margin** on the wrapper; use `overflow: clip` on the containing band. `check.mjs`/lint fail if a marked full-bleed wrapper is inset or padded. Hero/section background art and art drops are edge-to-edge; normal `.container` content stays inside.

## Radius, depth, colour, icons

- **One corner radius per page** is the default preference: pick one `--radius` value (sharp 4, friendly 12, pill 999) and use it for every rounded control and surface. Mixing soft cards, pill buttons and arch media looks stitched together; this is a taste rule and fails only under strict/style profile. Keep square `0` for border-only rows/backgrounds; nested content sits inside the outer shape with `overflow: clip` or gaps rather than inventing a second radius value.
- **Colour:** one neutral ramp, one accent, plus success/warning/error. Roughly 60% background, 30% surfaces/text, 10% accent. One accent; name colours by job (`action`, `danger`, `surface`, `text`, `line`), not hue. Never colour alone as a signal. One primary button per view, then secondary, then text link. No raw hex outside the token block (taste warning unless strict). No leading dot bullets or middle-dot separators in labels/copy is the default preference; plain text, commas, lines or space do the separating.
- **Depth:** at most 2 shadow levels (raised menu, modal); cards can use a 1px border. No border + shadow decoration on every card. Dark mode is its own palette, not inverted colours; build only the requested mode.
- **Icons:** one set, sizes 16, 20, 24; no emoji as icons; one stroke width.

## Components and runtime kit

Use `assets/components.css` with `tokens.css` and `assets/interactions.js` (or let `scripts/scaffold.py` copy them) for buttons, fields, checks, cards, bento/grid layouts, tables, tabs/state panels, accordions, dialogs, toasts, skeleton/empty/error states, calculator widget, app shell, scroll-film stages and optional PWA shell. It is a reusable primitive kit, not a fixed page template: select and combine components for the brief, keep semantic tokens, and customise layout/art per project.

- Progressive JS (`interactions.js`) covers tabs with arrow keys, native `<dialog>` focus/escape/close, live calculator output, smooth height/opacity accordions (every item, open and close, interruptible; instant only under reduced motion), copy/toast, scroll-film rAF layers with reduced-motion static fallback, auto-hide sticky header and optional service-worker registration over HTTP.
- No decorative dot markers is the default preference: no leading `•`/`·` dots before kickers or labels, no pseudo-element dots for status or separators; use plain text, spacing, rules or lines.
- `scaffold.py` emits a neutral structural shell from user-supplied content; `design_board.py` derives distinct structural directions from the brief; `assets_check.py` validates the asset manifest; `check.mjs --flows` proves real interactions; `fonts.py` searches/pairs/self-hosts fonts; `art.py logo` emits a subject-driven mark, wordmark, lockup and favicon; `inspect_styles.py` reads an existing page; `shot.py`/`check.mjs --frames` add deeper/frame proof.
- Photographic, AI-generated raster, video, 3D/WebGL, native iOS/Android and Figma artifacts require external host tools/assets; local support is procedural SVG, headless-Chrome PNG capture (`render_asset.py`), HTML/CSS/JS UI and responsive/PWA web shells. Product-ui stops at `prototype/index.html`; the loop copies the approved design into the real stack.

## Tokens

Run `python3 scripts/tokens.py --main "#hex" --out tokens.css` (options: `--mode light|dark|both`, `--density compact|comfortable|large`, `--radius sharp|friendly|pill`, `--surface app|marketing`, `--font-sans NAME --font-display NAME --font-mono NAME`, `--json`, `--tailwind`, `--tonal`). It derives contrast-checked roles (light and/or dark), spacing, type, radius, motion and layout variables from the user's input; edit roles by hand only with a reason. Components use variables; no invented values mid-build. Token names are semantic; a token change is a migration — update every occurrence and recheck contrast.

## Controls, forms, feedback

- **Every control:** default, hover, pressed, keyboard focus, disabled, loading, plus selected/success/error where relevant. Press scale ~0.97 for 100–160ms. Submit blocks double clicks, shows progress inside the button and keeps its width. Disabled controls say why nearby; often better to leave enabled and explain the error on click.
- **Optimistic UI:** for low-risk reversible actions (like, star, reorder), update immediately and roll back on failure. Never for payments or destructive actions. Destructive actions prefer Undo over "Are you sure?"; confirm only what cannot be undone.
- **Waiting:** under 0.1s show only the result; 0.1–1s pressed state, no loader (delay loaders ~300ms); 1–10s skeleton matching real layout for known content, spinner for one action/module; over 10s percent/step progress, cancel, let them leave and notify. Fix real speed first; skeletons are not automatically better.
- **Forms:** visible labels, never placeholder-only; one column; ask only what is needed; validate on blur (or after interaction, never first keystroke — inline live validation also defensible when careful); error text sits by the field and names the fix; never wipe typed input; allow autofill, paste and password managers; mobile inputs 16px.
- **Empty/error states:** empty explains what goes here, why it is useful and one action to start; error says what happened, what to do now, and whether the user's work is safe. Include long-text and offline where relevant.

## Motion

- **Choose from the brief, not a menu:** load `references/motion.md` and ask what the motion is for and what should move. Pick the technique from the stack, performance and accessibility constraints: CSS transitions/keyframes or WAAPI for UI feedback; scroll-driven/IntersectionObserver for reveals; Canvas/SVG/WAAPI for procedural or ambient; optional libraries only with explicit dependency approval. Never hardcode a style-specific motion file or prefix a fixed animation catalogue; generate what the user asks for.
- **Budget (starting points):** button press 100–160ms; tooltip/small popover 125–200ms; dropdown 150–250ms; modal/drawer 200–500ms. Ease-out for entering/leaving, ease-in-out for moving on screen; avoid ease-in. Exits slightly faster than entrances. Transform and opacity only (colour/border changes are fine); never `transition: all` (taste warning unless strict; performance preference). Little/no animation for keyboard-heavy repeated actions.
- **Restraint:** respect `prefers-reduced-motion`: replace movement with a fade or nothing, keeping a composed static result. Continuous JS `requestAnimationFrame`/`setInterval` loops without a reduced-motion guard fail floor lint `quality/reduced-motion-js`. Motion must read in about 2 seconds; a tiny 20–30s drift alone reads static. Keep fixed ground/horizon/architecture stationary when animating a scene; move only the subject layers.
- **Disclosure:** native `<details>` snaps. Animate height + padding-bottom + opacity from measured height to auto/scrollHeight on open and back to zero on close for **every** item; collapse the padding too (animating height alone stops at the padding height and snaps, which feels laggy). Close slightly faster (≤180ms) than open (≤240ms), keep it interruptible, set `aria-expanded`, keep keyboard reachable, no focus trap; reduced motion is the only instant path. The scaffold `details[data-animated]` + `interactions.js` implements this.
- **Source detail:** Material 3 emphasized 500ms (enter/exit screen), emphasized decelerate 400ms enter, accelerate 200ms exit, standard 300ms; keep product UI under ~300ms except modals/drawers.

## Accessibility and performance floor

- **Contrast:** text 4.5:1; large text (24px, or ~19px bold) 3:1; control borders, icons and focus rings 3:1. Never colour-only.
- **Targets:** at least 24×24px (WCAG 2.2 AA); aim 44×44px on touch. Everything works by keyboard; focus visible and not hidden behind sticky bars (WCAG 2.4.11/2.4.13).
- **Structure:** real HTML (`button`, `a`, `label`), alt text, headings in order, landmarks, labelled controls, inline errors naming the fix, tables with headers, drag has a click alternative.
- **Resilience:** works at 200% zoom and 320px wide; no horizontal overflow; test a real phone and slow network.
- **Performance:** Core Web Vitals good thresholds — LCP ≤2.5s, INP ≤200ms, CLS ≤0.1. Size images/fonts, lazy-load below fold, avoid layout shift and blocking scripts; measure with PageSpeed Insights/Lighthouse, axe and WAVE. No remote assets that fail or leaked build details.
