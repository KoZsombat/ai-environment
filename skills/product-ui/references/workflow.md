# Workflow: intake → direction → tokens/art → prototype → critique → approval handoff

`<skill-dir>` is this skill's installed directory. Commands below run from the project directory; a bare `scripts/...` path means `<skill-dir>/scripts/...`.

## 1. Intake and prompt coaching

Read the request, repo facts and any existing page first. Default to fast intake: three questions (audience + one main action; 1–3 concrete references and what specifically you like/dislike; constraints + art/motion amount), record `Intake: fast` and `Assumptions:` in `DESIGN.md`, and proceed. For production, complex or high-risk briefs, invoke installed `grill-me` through the host structured question form (`ask` tool in omp — one `<form>`, one named field per question, recommended preselected, never a numbered block alongside); record `Intake: deep`. Only when `grill-me` or a form tool is absent, run the questions yourself in one numbered batch per `direction.md`. Ask for references first; mine mechanisms only, never copy assets or layouts. For vague prompts, restate the goal, offer 2–3 concrete written directions generated from the product (not a preset menu) with trade-offs and a recommendation, then wait. Never guess colour or style unless the user explicitly opts out and you record assumptions.

For an existing project or page, run:

```sh
python3 <skill-dir>/scripts/inspect_styles.py existing/index.html [--width 1440] [--json]
# optional taste canvas: --taste <slug> --out taste
```

Record the real fonts, sizes, weights, colours, radii, shadows, spacing, transitions/tokens and content facts in `DESIGN.md`; keep routes/URLs, accessible names and real content contracts. If Playwright is unavailable the tool prints a skip and exits 0; do not pretend it extracted values.

## 2. Direction and technical system

Before generating UI, load `slop.md`, `craft.md` and `systems.md`. Run marketing-council intake (fallback: positioning/SEO checklist in `research.md`) and `docs/product-marketing.md` when useful; run runtime library research in `research.md` only for a real gap; never install a dependency without approval.

For open look choices, run `python3 <skill-dir>/scripts/design_board.py --brief site.json --out directions/` — it derives genuinely different directions from the brief and renders runnable prototypes; no fixed variant gallery. Let the user pick or combine.

Pick fonts before tokens:

```sh
python3 <skill-dir>/scripts/fonts.py --look "your look words" --pair
# optional self-host open family: --download Fraunces --out assets/fonts --weights 400,500,600
```

It ranks open families, prints license/source/fallbacks and live search links; verify current options/licenses with runtime web_search. Turn the chosen look words into a one-off technical system (type families/sizes/weights, spacing scale, `--radius` preference, colour roles, depth, icons, control heights, density, motion intent) and record deviations in `DESIGN.md`. Derive tokens from the user's input:

```sh
python3 <skill-dir>/scripts/tokens.py --main "#0b5d4f" --mode both \
  --density comfortable --radius friendly --out tokens.css
python3 <skill-dir>/scripts/tokens.py --main "#0b5d4f" --mode both --tailwind > palette-theme.css
```

Use the emitted semantic variables in markup; edit only with a reason. If the user gave a JSON brief, pass `--direction brief.json`. `--tonal` keeps a same-hue accent set instead of the golden-angle emphasis hue.

## 3. Art and assets (optional, brief-earned)

When the user's look words/references describe a visual world, load `art.md` and follow its **asset ladder**: owned/real product screenshots and brand assets first → a connected host image tool → procedural `scripts/art.py` fallback. Procedural SVG is a simple fallback for patterns, icons, backdrops and logo exploration; never call it a bespoke illustration and never pretend a missing model/asset exists. Write the prompt/shape from the user's brief, not a fixed scene/style menu:

```sh
python3 <skill-dir>/scripts/art.py backdrop --brief art.json --out art/ --seeds 1,2,3
python3 <skill-dir>/scripts/art.py logo --brief brand.json --out brand/
python3 <skill-dir>/scripts/art.py check brand/logo.svg --kind logo
python3 <skill-dir>/scripts/assets_check.py prototype/
```

`art.py` is deterministic from whatever words, palette, composition, density and seed the brief supplies (same input → same bytes). `logo` writes `mark.svg`, `wordmark.svg`, `logo.svg` lockup and `favicon.svg` from the idea/name, palette, chosen font and seed; check each kind (`mark`, `favicon`, `wordmark`, `logo`). Marks and lockups are transparent single-ink silhouettes; favicons always sit on a rounded contrasting tile. Record every image in `assets/manifest.json` (path, kind, source, license, origin, dimensions, alt); no remote URLs. Put art in the hero/some bands as a full-bleed background with scrim and use full-width drops between sections where the brief earns them; mark full-bleed wrappers `data-bleed="full"` with zero padding/margin, keep deliberate bottom spacing on the section above, and do not wallpaper every section. Ask how much art and motion the user wants and what the motion is about; see `motion.md` and write it per brief, not from a canned list.

## 4. Editable prototype and critique

Build or update `prototype/index.html` first. Fast neutral shell from a JSON brief:

```sh
python3 <skill-dir>/scripts/scaffold.py --brief site.json --out prototype/
```

It writes `index.html` (a neutral structural shell using only user-supplied content — no look presets or canned marketing copy), `tokens.css`, `components.css`, `interactions.js` (tabs, dialogs, calculator, smooth height-animated accordions, toast, scroll-film, auto-hide sticky header, optional PWA shell), brand/art files as applicable, `assets/manifest.json`, `flows.json` and `DESIGN.md`. Hand-build HTML/CSS/JS when the brief needs a bespoke layout; keep semantic tokens and the reusable kit. Run the humanizer pass on customer-facing copy. Include default, hover, press, focus, disabled, loading/skeleton, empty, error, success, long-text and offline states where relevant, no backend.

Verify before showing the user:

```sh
python3 <skill-dir>/scripts/design_lint.py prototype/ --style prototype/DESIGN.md
bun <skill-dir>/scripts/check.mjs prototype/index.html --scheme light --out proof/ \
  --states --flows prototype/flows.json --json proof/check.json
bun <skill-dir>/scripts/check.mjs prototype/index.html --scheme light --out proof/ --frames 0,250,750
python3 <skill-dir>/scripts/assets_check.py prototype/
python3 <skill-dir>/scripts/critique.py --check proof/check.json --out proof/critique.md
```

`design_lint.py` fails the unwaivable floor; taste rules warn by default and fail with `--strict` or a `DESIGN.md` `style-profile: strict`. Waive only non-floor exceptions with `<!-- design-allow: rule-id reason -->`, `/* design-allow: ... */` or `DESIGN.md` `allow:`. `check.mjs` proves 1440×900 desktop, 390×844 mobile, 320×568 narrow and 720px/200% layout, overflow, console errors, contrast, heading order, unnamed/unfocusable controls, <12px text, targets, broken images, hidden [data-state-panel] states and real flows (`click`, `fill`, `check`, `hover`, `press`, `scroll`, `wait`, `screenshot`, `expect`, `goto`, `reload`, `select`, `viewport`, `reducedMotion`, `sleep`, `expectNoConsoleErrors`); report-only heuristics (halo, radii/dividers, art contract, sticky header, icon centering, app-home) never fail the run. `--json` writes the metrics; `--frames` writes sequential desktop frames for motion. `critique.py` reports deterministic proxies only; then run the visual critique loop in `critique.md`: capture 1440/390/320/200% and motion frames, score hierarchy/clarity/distinctiveness/consistency/copy/motion, fix the two worst problems, re-capture at most twice, and record `Critique:` in `DESIGN.md`.

Present the prototype and let the user request changes; guide one focused question at a time and capture accepted changes in `DESIGN.md`. Iterate until they explicitly say `final` or `build`.

## 5. Approval and handoff

Only explicit user `final` or `build` approves the prototype. Run the final prototype gates:

- marketing-council critique and SEO pass; full humanizer audit with every fact/name/number/claim preserved.
- deterministic metadata: title/description, canonical, Open Graph/Twitter image with dimensions, robots, sitemap, valid JSON-LD, one `<h1>` and ordered headings, performance sanity.
- `design_lint.py` floor clean (strict/profile clean too when enabled); no floor rule waived.
- browser proof at 1440×900/390×844 plus 320×568 and 200% width on the prototype, all states probed, keyboard/focus/contrast/reduced-motion/targets checked, zero console errors/overflow, `--frames` for motion.
- `assets_check.py` clean; every asset in `assets/manifest.json` with source/license/origin/dimensions/alt.
- `critique.py` proxies generated and `Critique:` recorded; production floor and ship checklist in `craft.md`/`production.md` complete.
- real phone and slow-network check where applicable; Core Web Vitals targets LCP ≤2.5s, INP ≤200ms, CLS ≤0.1; PageSpeed Insights/axe/WAVE where available.

Leave the approved `prototype/index.html` plus tokens, components, interactions, manifest, `DESIGN.md` and proof as the handoff. **The loop copies the approved design into the repo's real stack; product-ui does not build the production stack or do Figma/native handoff.** Never claim production, native or Figma proof that was not run.

Update mode: audit the existing page first with `inspect_styles.py`, lint and browser checks; read all copy, compare against facts, keep routes/URLs/accessible names, then take the smallest change that reaches the bar or produce an updated `prototype/index.html`; a generic or explicit redesign request rebuilds from facts and user look.

## Verification gates summary

| Gate | Tool | Pass condition |
| --- | --- | --- |
| slop + style + a11y/UX static | `scripts/design_lint.py` | default floor exit 0; taste warnings fixed or justified; `--strict` or `style-profile: strict` opt-in |
| tokens | `scripts/tokens.py` | contrast pairs pass; semantic CSS/JSON emitted; optional `--tailwind`/`--tonal` |
| art/mark/assets | `scripts/art.py`, `scripts/assets_check.py` | deterministic SVG; manifest covers every local image with source/license/origin/dimensions/alt |
| fonts/logo assets | `scripts/fonts.py`, `scripts/art.py` | ranked font pair with license/source; mark/wordmark/logo/favicon checks pass |
| rendered desktop/mobile | `scripts/check.mjs` | `desktop 1440x900 …: ok` and `mobile 390x844 …: ok`; PNGs exist |
| narrow/zoom | `scripts/check.mjs` | `narrow 320x568 …: ok`, `zoom-200 720x450 …: ok` |
| hidden states | `scripts/check.mjs --states` | every `[data-state-panel]` state reports `ok` |
| interaction flows | `scripts/check.mjs --flows` | every flow reports `ok` with no console errors; restored actions work |
| motion frames | `scripts/check.mjs --frames` | sequential desktop frame PNGs exist |
| critique proxies | `scripts/critique.py` | deterministic scorecard generated; no taste score claimed |
| existing page audit | `scripts/inspect_styles.py` | real computed styles extracted, or clear skip when optional deps absent |
| optional deeper proof | `scripts/shot.py` | checks run, or clear skip when Playwright/Pillow absent |
| design-system sheet | `scripts/design_system.py` | static sheet generated from `tokens.py` when used |
| project contract | repo verify command | exit 0; inspect artifact/screenshots |
