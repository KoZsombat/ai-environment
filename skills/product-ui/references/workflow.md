# Workflow: intake → direction → tokens/art → prototype → final

## 1. Intake and prompt coaching

When no approved spec or design brief exists, invoke the installed `grill-me` workflow as-is with reference inputs (existing site/code, brief, links, competitor references). Use the host structured question form every round — in omp, call the `ask` tool with one `<form>`, one named field per question and the recommended option preselected; never print a numbered block alongside it. Wait for answers; write no code and no `DESIGN.md` before intake completes. Only when `grill-me` or a form tool is absent, run the same questions yourself in one numbered batch per `direction.md`: surface/audience, one job, conversion action, look words/references and what specifically they like, hates/constraints, existing stack/assets, mode/density, main colour, content facts, retention stance, art preference.

Ask for references first (URLs, screenshots, brands, even disliked examples) and what specifically the user likes/dislikes; mine mechanisms only, never copy assets/layouts. For vague prompts or users who do not know design options, restate the goal in one clear sentence, offer 2–3 concrete written directions (composition/alignment, type voice, colour use, art medium, motion, density) with trade-offs and a recommendation, and wait for the user to choose/combine. No presets, named styles or exemplar galleries. Front-load precise requirements. If the harness cannot wait, ask and stop naming the blocking questions; never guess colour/style unless the user explicitly opts out (“just build it”) and record assumptions.

Record answers and the chosen look translation in `DESIGN.md` (template in `direction.md`): audience, job, conversion goal, look words/references/hates, constraints, direction and rationale, stack, mode/density, tokens path, brand worksheet when useful, content facts with sources, art prompt/seed, retention stance, states, open decisions and decisions log.

## 2. Direction and technical system

Before generating UI, load `slop.md`, `craft.md` and `systems.md`. Run marketing-council intake (fallback: positioning/SEO checklist in `research.md`) and `docs/product-marketing.md`; run runtime library research in `research.md` only for a real gap; never install a dependency without approval.

For open look choices (`layout`, density, radius, art direction), run `python3 skills/product-ui/scripts/design_board.py --brief site.json --out directions/` to render three genuinely different directions from the same brief and copy, then let the user pick/combine. No fixed exemplar gallery.

Pick fonts before tokens:
```sh
python3 skills/product-ui/scripts/fonts.py --look "quiet editorial warm serif" --pair
# optional self-host open family: --download Fraunces --out assets/fonts --weights 400,500,600
```
It ranks curated open families, prints license/source/fallbacks, live search links and `--font-display/--font-sans/--font-mono` values; verify current options/licenses with runtime web_search. Turn the chosen look words into a one-off technical system, never a preset: type families/sizes/weights, spacing scale, **one `--radius` value for the page** (no mixed pills/soft/arches), colour roles, depth, icons, control heights, density, motion budget, and no dot bullets/separators. Derive tokens from the user’s input with:

```sh
python3 skills/product-ui/scripts/tokens.py --main "#0b5d4f" --mode both \
  --density comfortable --radius friendly --out tokens.css
```

Use the emitted semantic variables in markup; edit only with a reason. If the user gave a JSON brief, pass `--direction brief.json`.

## 3. Art (optional, brief-earned)

When the user’s look words/references describe a visual world, write one scene/mood/composition prompt with palette, light, focal area and negative constraints (shape in `art.md`), then:

```sh
python3 skills/product-ui/scripts/art.py backdrop --brief art.json --out art/ --seeds 1,2,3
python3 skills/product-ui/scripts/art.py mark --brief brand.json --out mark.svg
python3 skills/product-ui/scripts/art.py logo --brief brand.json --out brand/
python3 skills/product-ui/scripts/art.py check mark.svg
python3 skills/product-ui/scripts/art.py check brand/logo.svg
```
`logo` writes `mark.svg`, `wordmark.svg`, `logo.svg` lockup and `favicon.svg` from the idea/name, palette, chosen font and seed; check each kind (`mark`, `favicon`, `wordmark`, `logo`). Marks and lockups are transparent flat single-ink modern AI-startup silhouettes (one metaphor, 16px legible, no badge/gradients); **favicons always get a rounded contrasting background tile**. Read the logo research and standard in `art.md` before choosing a seed. Ask how many theme images, how much motion and **what the motion should be about** (wind through leaves/boughs, drifting leaves/petals, clouds/mist, fireflies, water, UI feedback, none) before adding them; adapt the subject, medium and motifs to the user's chosen style instead of forcing pixel/bamboo/leaf/wind onto another world. Keep motion readable within ~2 seconds and controllable (`.art-bg--still`, reduced motion).

No fixed scenery list: keywords, palette, composition, density, style words and seed drive free vector compositions. Same input → same bytes. Medium is brief-earned: flat vector is the default; pass `pixel`/`8-bit`/`dither` style words for pixel-art scenes (bamboo groves, dithered suns, leaf drops); watercolor filters run **only** when the brief explicitly asks for watercolor/gouache/painterly/brushwork. If a connected host image tool exists, use the prompt, save locally and record the asset; local SVG or `none` is the fallback; never block. Never use remote images or borrowed galleries. Put art in the hero as a full-bleed background with scrim (not a framed side image), use art drops as full-width strips between some sections, and keep background art to some sections rather than every section. Mark full-bleed wrappers `data-bleed="full"`: edge-to-edge with zero padding/margin and never inside `.container` or a padded section; `check.mjs` fails any inset/padded full-bleed art. Animate only the subject layers chosen at intake (leaf boughs, drifting particles, water shimmer, cloud layer matching the brief's style; readable within ~2s; reduced-motion static). Keep landscape backgrounds, ground, horizon and sun fixed — never sway/pan whole scenes with a horizon; opt-in `.art-drift` only for abstract/cloud fields. Wrap art with `data-art`, `data-layout`, `data-focal`, `data-contrast` and decorative/role/alt rules in `art.md`.

Pixel-art full-bleed drops use dense `fine` pixels by default (`pixel_size: fine`) and `composition: "band"` so detail reaches the top/bottom edges with no flat empty band that reads as padding; other media adapt their own composition/crop. Full-bleed wrappers keep zero horizontal padding/margin, while the section above owns deliberate bottom padding on the spacing scale (e.g. `--space-12`/`--space-16`, 48–64px) so controls have a real gap before the band; avoid accidental column-height gaps and verify the rendered seam screenshot at desktop widths. For wind/leaf or other subject-led motion use `.wind-sway` and `.wind-leaves` from `components.css` (reskin via custom properties/tokens) and keep landscape images static; for game-like pixel life pass `ambient_pixels: true` to `art.py` for a `life` grid config, add a low-res `<canvas class="pixel-life" data-pixel-life='...'>` over the static `<img>` with the same cover/focal point, load `assets/pixel-life.js`, and redraw only ephemeral integer pixels (sun halo/rays, leaves, fireflies, birds) at a throttled tick while the ground stays fixed. Never put smooth CSS transform/opacity tweens on pixel-art sprites. Verify the rendered seam, prove the canvas pixels actually change between frames in a real-time browser flow, and ensure only leaves/particles/sun-halo pixels move while ground/horizon stay fixed. Every rule adapts to the brief's chosen medium/world (flat, pixel, painterly, hand-drawn, cut-paper, photographic, 3D); never push one style's motifs onto another.

## 4. Cheap static prototype

Build `prototype/` first. Fast path from a JSON brief:

```sh
python3 skills/product-ui/scripts/scaffold.py --brief site.json --out prototype/ [--kind landing|app|story]
```

It writes `index.html`, `tokens.css` (one `--radius`), the reusable `components.css`, progressive `interactions.js` (tabs, dialogs, calculator, smooth height-animated accordions open/close on every item, toast, scroll-film, auto-hide sticky header, optional PWA shell), `icon.svg`, `favicon.svg`, `wordmark.svg`, `logo.svg`, optional flat/pixel/painterly `art-*.svg` (hero art as full-bleed background plus a full-width art drop), `manifest.webmanifest`/`sw.js` when `pwa`, `flows.json` and `DESIGN.md`. Hand-build HTML/CSS/JS when the brief needs a bespoke layout; keep the component classes/tokens and one radius value. Run the humanizer pass on customer-facing copy. No dot bullets or dot separators. Include default, hover, press, focus, disabled, loading/skeleton, empty, error, success, long-text and offline states where relevant; FAQ/disclosure animation is smooth both directions with reduced-motion fallback. Use real sourced proof only.

Optional raster assets: `python3 skills/product-ui/scripts/render_asset.py art/art-1.svg --out art/art-1.png --width 1440 --height 640` (or `--format webp` when `cwebp`/`ffmpeg` is installed). For photographic/3D/video/native art, use a connected host image tool and keep its output local; the local fallback is procedural SVG (flat, pixel or explicitly requested painterly), not a raster model.

Verify before showing the user:

```sh
python3 skills/product-ui/scripts/design_lint.py prototype/ --strict
bun skills/product-ui/scripts/check.mjs prototype/index.html --scheme dark --out /tmp/ui-check --states --flows prototype/flows.json
```

`design_lint.py` flags deterministic slop, style-system, copy, motion and accessibility/UX defects; waive only non-floor exceptions with `<!-- design-allow: rule-id reason -->` or `/* design-allow: rule-id reason */` on the line or above, or in `DESIGN.md` (`allow:`). `check.mjs` proves 1440×900 desktop + true 390×844 mobile (+ 320×568 and 720px/200% layout), horizontal overflow, console errors, text contrast, heading order, unnamed/unfocusable controls, <12px text, <24px desktop / <44px touch targets, broken images, hidden `[data-state-panel]` states with `--states`, and real interaction flows with `--flows` (`click`, `fill`, `check`, `hover`, `press`, `scroll`, `wait`, `screenshot`, `expect` visible/hidden/text/value/checked/disabled/attr). Run `browser-verify` or the available browser for click-through proof when needed.

Present the prototype and let the user request changes; guide one focused question at a time and capture accepted changes in `DESIGN.md`. Iterate until they explicitly say `final` or `build`. A prototype never ships as the production app.

## 5. Final production build and ship gates

Only explicit user `final` or `build` starts the production app/site in the chosen stack (the repo’s existing stack when one exists). Carry the selected direction, tokens, copy, art and states forward; implement real data, routing and interactions rather than stubbing them.

Final gates before handoff:
- Marketing-council critique and SEO pass; full humanizer audit with every fact/name/number/claim preserved.
- Deterministic metadata: title/description, canonical, Open Graph/Twitter image with dimensions, robots, sitemap, valid JSON-LD, one `<h1>` and ordered headings, performance sanity; no missing share image/description.
- `design_lint.py --strict` clean or justified; no floor rule waived; no dark patterns or invented proof.
- Browser proof at 1440×900/390×844 plus 320×568 and 200% width on the production build, all states probed, keyboard/focus/contrast/reduced-motion/targets checked, zero console errors/overflow.
- Real phone and slow-network check; Core Web Vitals targets LCP ≤2.5s, INP ≤200ms, CLS ≤0.1; PageSpeed Insights/axe/WAVE where available.
- Ship checklist in `craft.md` complete; run the project’s own test/verify command.

## Verification gates summary

| Gate | Tool | Pass condition |
| --- | --- | --- |
| slop + style + a11y/UX static | `scripts/design_lint.py` | exit 0 (`--strict` for style warnings); failures fixed or documented non-floor `design-allow` |
| tokens | `scripts/tokens.py` | contrast pairs pass; semantic CSS/JSON emitted with scale/radius/motion |
| art/mark | `scripts/art.py` | deterministic SVG; `check` exits 0 on mark |
| fonts/logo assets | `scripts/fonts.py`, `scripts/art.py` | ranked font pair with license/source; mark/wordmark/logo/favicon checks pass |
| rendered desktop/mobile | `scripts/check.mjs` | lines `desktop 1440x900 …: ok` and `mobile 390x844 …: ok`; PNGs exist |
| narrow/zoom | `scripts/check.mjs` | `narrow 320x568 …: ok`, `zoom-200 720x450 …: ok` |
| hidden states | `scripts/check.mjs --states` | every `[data-state-panel]` state reports `ok` |
| interaction flows | `scripts/check.mjs --flows` | every flow reports `ok` with no console errors |
| project contract | repo verify command | exit 0; inspect artifact/screenshots |
