# Art backdrops (optional)

An art backdrop is an optional full-bleed or plate image behind hero, footer or
app chrome content. It is never the default. Use it when the brief's references
or style words describe a visual world: illustrated footers, a painted scene
behind the closing band, a full-bleed landscape behind app chrome. Do not use it
to hide missing content or fake a product UI.

## Mechanisms worth borrowing

- **Full-bleed illustrated footer:** one wide duotone landscape panel closes the
  page under a solid brand field; the footer brand/links sit in the clear field
  above the horizon, and the scene carries the closing band. Aim for a wide,
  layered horizon with hatched fields, stippled ground, and one readable focal
  silhouette or figure, not an abstract shape blob. `layout: footer` is the
  landing default.
- **Wallpaper behind app chrome:** a scene fills the viewport behind floating
  panels; the UI panels keep their own opaque surface and contrast (T3 desktop
  setup reference). Never put dense body copy directly on a busy photograph.
- **Specimen plate:** an illustrated plate sits as a stage beside the copy, with
  the phone/card artifact overlapping; the copy stays on the ground.

## Modes and the contract

`design.json` stores the art on every direction and in the final artifact:

- `none` — no backdrop.
- `scene` — deterministic local vector illustration: `field` (rider in a
  hatched field under a ringed sun), `dunes` (lone walker crossing stippled
  dunes), `ridge` (star-filled alpine night with moon, pine forest and a hiker),
  `riders` (three horse-and-rider silhouettes against a radial sunburst),
  `ice` (penguins on an ice shelf before a cracked glacier and rippled sea);
  legacy names `botanical`, `horizon`, `clouds`, `arch`, `lantern` remain
  accepted aliases. Scenes are wide 1440×640 duotone panoramas with layered
  terrain, hatching/stipple patterns, forest or figure details and crisp vector
  edges at any DPI. They use only palette tokens, are built deterministically
  from fixed seeds, render inline offline, and stay lint-safe.
- `layout` — where the art sits: `footer` (full-bleed landscape band under the
  footer brand field; landing default), `cover` (full-bleed hero backdrop with a
  dark-token scrim and light copy tokens; `data-contrast="scrim"`, default for
  `ridge`), or `hero` (contained plate inside the media stage).
- `image` — a local raster asset path relative to the design folder (or a data
  URI). Missing files are conflicts, not silent fallbacks; set
  `"fallback": "scene"` only when a scene fallback is acceptable.
- `generate` — a generation prompt. When a connected host image tool exists, run
  it, store the result locally (PNG/WebP under the design assets folder) and set
  the direction to `image`. When no image tool exists, keep the prompt in
  `design.json` and render the deterministic scene fallback; never block the
  workflow.

Every rendered art backdrop carries:

```html
<div class="art art--footer" data-art="scene|image" data-layout="footer" data-edit="art" data-focal="62% 38%" data-contrast="contained">
```

- `data-layout` mirrors `layout` (`footer|cover|hero`) and `data-edit="art"`
  lets the canvas editor select the backdrop directly.
- `data-focal` is the crop point (`"x% y%"` from 0 to 100) and maps to
  `object-position` on raster images; deterministic scenes use
  `preserveAspectRatio="xMidYMid slice"` so the horizon stays anchored.
- `data-contrast` declares how copy stays readable: `contained` (art never sits
  behind copy), `scrim` (a solid/token overlay sits between art and copy) or
  `panel` (copy sits on its own opaque panel).
- Scene/generate backdrops are decorative: the wrapper carries `aria-hidden="true"`
  (or `role="img"` with an `aria-label`) and the SVG stays text-free. Raster images
  need `alt` and explicit `width`/`height`; a data-art image wrapper needs
  `aria-hidden="true"`, `role="img"` + `aria-label`, or a local `<img>` with `alt`.
- No remote image URLs, no scripts, no external canvas services. `design_lint.py`
  fails remote/missing assets (`quality/art-remote`, `quality/art-missing`),
  missing focal/contrast declarations (`quality/art-contract`) and missing
  role/alt on the backdrop (`quality/art-role`).

## Prompt shape

Write one scene, one mood, one composition; leave negative space for the copy
when the art is full-bleed. Name the medium, palette relationship, light, focal
area and what must not appear. Example:

```text
A quiet botanical watercolor of a garden bed at dusk, wide horizontal composition,
soft paper texture, muted teal and warm ochre, generous empty sky at left for copy,
no text, no people, no logos.
```

Keep the prompt in the artifact so a connected image tool can reproduce or
replace the asset. Generated art of people or products must be labelled
illustrative or replaced with the real owned asset.

## Contrast and performance

- `check.mjs` looks at the rendered first viewport; still inspect 1440×900 and
  390×844 PNGs for legibility over the scene.
- A full-bleed backdrop needs a scrim or an opaque copy panel; text contrast is
  a floor, not a style choice.
- Prefer a compressed WebP/PNG sized for the largest real placement, with
  `loading="lazy"` and `decoding="async"` below the fold; keep the focal crop
  controlled instead of shipping multiple oversized images.
- The skill never calls an external generator API. The host agent uses whatever
  image tool is connected; the committed fixture `art-sample.png` is a local
  procedural raster for testing, not AI-generated art.

## Verify

```bash
python3 scripts/design_lint.py design/ --strict
bun scripts/check.mjs design/frames/direction-1.html --scheme light --out /tmp/art
```

Open the PNGs; if the art hides the product, competes with the CTA or forces a
contrast override, choose `scene`, `none` or another focal crop instead.
