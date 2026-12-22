# Extract taste: reference → measured taste canvas

Use this when a user gives a URL, screenshot, video, or codebase and wants its design taste captured so an agent can read it before building something new. The output is a **static, readable taste canvas**, not a product mock and not a page template.

Artifacts are static HTML. They are meant to be read in a browser or by an agent, not clicked through. Do not add a JS canvas, fake dashboard, remote images, or interactive recreate of the source. CSS-only hover and focus examples are fine.

## 1. Sources and how to measure them

`scripts/inspect_styles.py` measures a **local HTML page or a reachable URL** directly with Playwright (Chromium; falls back to a local Chrome/Chromium binary when Playwright's bundled browser is missing). Images and video are measured by hand or with optional tools, with estimated values marked `≈`.

| Source | What to run | What you get |
|---|---|---|
| URL or local HTML | `python3 scripts/inspect_styles.py <page-or-url> --taste <slug> --out taste` | `taste/<slug>/index.html` filled from real computed styles |
| Existing codebase | Render the nearest real page or run its build, then the command above; read token files directly | Measured values plus the repo's own token names |
| Image (screenshot, brand board) | Sample colours and proportions by eye or with an eyedropper/grid overlay; write the canvas manually | Palette swatches, font guesses and scale marked `≈` |
| Video (screen recording, app demo) | Extract 3–5 representative stills (optional `ffmpeg`), then treat each as an image | Frames at hero, core interaction, and one state change; values marked `≈` unless a live URL also exists |
| App or flow | Stills of each state plus a live capture if possible | State inventory and motion notes |

### Video frames (optional ffmpeg)

No dependency is required. If `ffmpeg` is present, grab stills at meaningful moments instead of watching the whole clip:

```bash
ffmpeg -ss 00:05 -i reference.mp4 -frames:v 1 taste/<slug>/frames/05.png
ffmpeg -ss 00:40 -i reference.mp4 -frames:v 1 taste/<slug>/frames/40.png
```

If `ffmpeg` is absent, ask for or take screenshots by eye and mark every estimated number with `≈` (for example `≈ 16px body`, `≈ 32px section padding`). Do not present a guess as a computed value. Prefer a live URL when the video shows one: the script returns real computed values instead of estimates.

### Image fallback (no browser automation)

1. Open the still and zoom to 100%.
2. Overlay a rough grid: 12 columns across, 8 rows down. Record proportions (for example "hero copy occupies the left 5 of 12 columns"), not pixel coordinates.
3. Eyedropper the actual pixels: sample surface, body text, one accent, and one semantic colour. Note area share by eye (`≈ 60% dark ground`).
4. Estimate cap height and divide by the font's cap-height ratio (typically `≈ 0.7`) to get an approximate font size. Compare line spacing to get an approximate line height.
5. Mark all estimates with `≈` in the canvas and in `STYLE.md`. Never invent a hex, duration, or radius you did not sample.

## 2. Canvas convention: `taste/<slug>/index.html`

One folder per reference, one self-contained HTML file inside it:

```text
taste/
  app-banking/
    index.html          # static canvas, inline CSS only, no remote assets
```

Generate the measured base:

```bash
python3 scripts/inspect_styles.py product-ui/assets/exemplars/app-banking.html \
  --taste app-banking --out taste
# writes taste/app-banking/index.html
```

Flags:

- `--taste <slug>` writes `<out>/<slug>/index.html`; the slug is normalised to letters, digits, dots, dashes, and underscores.
- `--out <dir>` sets the output root (default `taste`). The folder `<out>/<slug>/` is created.
- `--width <px>` measures at a different viewport width (default 1440).
- Without `--taste`, the script keeps its original text report; `--json` still prints the original computed-stat JSON.

The generated canvas is self-contained: inline `<style>`, no `<script>`, no `<canvas>`, no font CDN, no remote or source images. Palette swatches are CSS blocks; font specimens use the measured stack and fall back to local fonts; type samples are real text copied from the page; spacing, radii, shadows, and motion values render as static samples.

The script fills the measurable pieces:

- Source note and anti-copy warning
- Header: **Rules / Feels / Swaps / Avoid**, written from measured evidence (size range, weight count, family count, palette shares, radius ladder, motion values, and measured flags)
- **Palette** with swatches, labels, uses, and sampled area/text shares
- **Fonts** with stacks, weights, sizes, and real-copy specimens
- **Type scale** with real text samples at each measured size, weight, and line-height
- **Spacing, radii, and depth** samples (padding, gaps, radii boxes, shadow boxes)
- **Motion** samples (durations, easings, and a reduced-motion-safe hover preview)

The agent authors the remaining pieces after reading those measurements. Do not leave the canvas as a bare token dump and do not replace it with a fake product UI.

Keep any raw reference screenshots or video frames outside the artifact (or in a gitignored `taste/<slug>/source/` folder). Never embed the source's photos, logos, illustrations, or fonts in the canvas. Cite the source once in the Source note.

## 3. The six pieces

A complete taste canvas has six readable pieces. The generator fills the measured foundation; finish the rest in original code.

| # | Piece | What it shows | Source |
|---|---|---|---|
| 1 | **Palette** | Swatches for backgrounds and text, usage counts and shares, one accent logic, semantic colours, and contrast notes. Shares are hints, not a layout map. | Measured by script or sampled `≈` from stills |
| 2 | **Fonts** | Each family with its stack, weights, role (display/body/mono), and a specimen in real copy. Never embed proprietary font files. | Measured; replace with a licensed/local equivalent |
| 3 | **Type scale** | Every size step set in real words from the page, with weight and line-height, so the ladder can be judged as text rather than numbers. | Measured / `≈` estimate |
| 4 | **Signature** | One distinctive move rebuilt in original CSS/SVG: the moment someone would remember after one viewport (a rule that resolves, a real product crop, a single material edge). Not a dashboard mock. | Inferred from the reference mechanism, authored by the agent |
| 5 | **Key elements** | 6–14 core elements redrawn in original HTML/CSS with real states: default, hover, focus-visible, disabled, loading, empty, error where relevant. Buttons, inputs, rows, tabs, dialogs, cards, nav. No fake logos or copy. | Authored from observed anatomy; states are designed, not copied |
| 6 | **Application** | One small piece of **new** content (a new headline, row, form, or empty state for the product being built) using the chosen values. This is the transfer test: if it only works with the source's words and layout, the taste is not extracted yet. | Authored on new content |

If a piece cannot be measured from the source, say so in one line rather than inventing values. Estimated values carry `≈`.

## 4. Header: Rules, Feels, Swaps, Avoid

Write the header first so an agent can read six lines and know how to build. Use evidence, not adjectives alone:

- **Rules** (3–6 numeric rules): type steps and most-used size, family and weight counts, colour counts and dominant fill share, radius ladder and shadows, spacing values, motion durations and easings.
- **Feels** (4 measured readings): base size and density word (`compact` ≤14px, `comfortable` ≤16px, `large` above), type variety, palette balance, shape/motion budget.
- **Swaps** (what to replace when translating): swap measured families for licensed/system fonts and re-check the ladder; re-derive the palette from one main hex with `scripts/palette.py`; replace source copy and layout with the new brief; compress anything over house limits.
- **Avoid** (anti-copy + measured flags): never copy layout, logo, imagery, fonts, or copy; never reuse measured colours as a token file; list measured flags such as more than 9 sizes, more than 4 radii, more than 3 weights, or more than 2 families.

The generated canvas writes these from the measurement. If you hand-edit the canvas for an image or video, keep the same four headings and cite the still/frame the evidence came from.

## 5. Measurement math

- **Palette share (backgrounds):** sum the bounding-box area of visible elements carrying a non-transparent background colour, add the body background as the base canvas area, then divide each colour's area by the total. Treat this as a rhythm hint, not exact paint coverage (nested elements overlap).
- **Text share:** count elements with direct text and characters per computed text colour. Report both node share and character share when useful.
- **Type scale:** group computed `font-size` values from visible elements with direct text. Sort descending, count uses, and keep one real text sample per size (prefer headings for display sizes and paragraphs/buttons for UI sizes). Flag more than 9 sizes. For stills, estimate size as `cap height ÷ 0.7` and mark `≈`.
- **Weights and families:** count computed `font-weight` and the first family in `font-family`; flag more than 3 weights and more than 2 families.
- **Spacing:** collect computed `padding-top`, `padding-left`, and `row-gap` values; group by frequency. Derive a base unit from repeated steps (commonly 4px or 8px) and keep the measured ladder.
- **Radii:** collect computed `border-radius` values, skip `0px`, flag more than 4 distinct values. Redraw one box per radius at its real curvature.
- **Shadows:** collect computed `box-shadow` stacks without truncation; redraw the top few on a neutral panel.
- **Motion:** split computed `transition-duration` and `transition-timing-function` lists, count occurrences separately, and list values. The source may pair values differently, so do not claim a measured pairing; label any preview as the two most-used values combined. Under `prefers-reduced-motion`, transitions stop.
- **Contrast:** do not eyeball it. Feed the chosen main hex to `scripts/palette.py --main "#HEX"` and keep its contrast-checked light/dark tokens.

## 6. Anti-copy gate

Check every piece before handing the canvas to a build:

- [ ] Original product name and copy; no source headlines, labels, or testimonials reused.
- [ ] No source photos, logos, illustrations, icons, or proprietary fonts; redraw with CSS/SVG or use licensed/local assets.
- [ ] Source cited once in the Source note; no raw source screenshots embedded in the canvas.
- [ ] No reuse of the source layout or section order; the canvas records values and mechanisms, never a skeleton.
- [ ] Values are measurements, not a licence: re-derive the new project's palette and tokens, then verify contrast.
- [ ] One primary style reference leads; supporting references contribute named mechanisms only.
- [ ] Signature, key elements, and application are rebuilt in original code; no fake dashboards or filler UI.
- [ ] Every new site gets its own composition; two products never share a skeleton.

If a user asks to "make it look exactly like" the source, follow the floor and the anti-copy gate: keep the measurable grammar (density, type roles, colour behaviour, motion budget), change the identity, copy, layout, and assets.

## 7. From canvas to `STYLE.md`

The canvas is the evidence binder; `STYLE.md` is the project decision. Chosen values feed `STYLE.md` like this:

| Canvas evidence | `STYLE.md` field |
|---|---|
| Rules/Feels readings, measured density and type voice | Style adjectives and derived values (type voice, shape, surfaces, density, motion, colour use) |
| Palette swatches, dominant fill share, semantic counts | Colour use and main hex; run `scripts/palette.py --main "<hex>"` and paste the derived tokens |
| Font specimens and type scale | Type family choice (licensed/local substitute, not a copy) and the style-lock type ladder (5 UI sizes + up to 3 display) |
| Radii, shadows, spacing | Style-lock shape and spacing scales (≤4 radii, 3 weights, spacing steps) |
| Motion samples | Motion budget and reduced-motion path |
| Swaps/Avoid and flags | User dos/don'ts, waivers with reasons, and the reference line |
| Source note and one mechanism | Reference discipline line in `STYLE.md`: which primary reference led and exactly which mechanism was taken |

Write one line in `STYLE.md` naming the canvas path (`taste/<slug>/index.html`) and the mechanism taken from it (for example "dense type ladder and 12px row rhythm; not its layout or palette"). Record any estimated value with `≈`. Never paste source colours or font assets into the token file without the palette derivation and contrast check.

## 8. Verify the canvas

```bash
python3 scripts/design_lint.py taste/<slug>/index.html
bun scripts/check.mjs taste/<slug>/index.html --scheme light --out /tmp/taste-check
```

Target 0 failures and 0 avoidable warnings, then view both PNGs (1440×900 and 390×844): no overflow, no clipped specimens, no unreadable swatch labels. Static artifacts need no interaction probes; check only that they are readable, self-contained, and responsive.
