# Art, assets and brand marks

Art is optional and brief-earned: use it when the user's look words, references or brand describe a visual world. It must never hide missing content or fake product UI. Copy principles, never assets, galleries or proprietary work. There are no shipped style, motif or scene menus; the brief decides what the visual world is.

Sources for the principles below: generative branding guide (https://gradiently.design/guide/generative-branding), deterministic SVG renderer (https://github.com/xianshi3/sigilgen), brand consistency prompt template (https://aiunmark.com/blog/brand-consistency-ai-images), illustration prompt guide (https://elements.envato.com/learn/illustration-prompts), AI art for brands (https://jackrighteous.com/en-us/blogs/ai-art-visuals-creatives/integrating-ai-art-into-your-brand), startup logo research (https://www.ebaqdesign.com/blog/ai-startups-logos).

## Asset ladder

Climb from the top; use the lowest rung only when higher ones are unavailable or unnecessary.

1. **Owned or real assets.** The user's own photography, product shots, logos, screenshots, or licensed illustrations. Prefer these for real products, people, testimonials and anything that must be literally true. Record the real license, origin, intrinsic width/height and a meaningful `alt`.
2. **Connected host image tool.** When the host exposes an image generation or editing tool, craft a prompt from the brief, generate at a size suited to placement, save the raster locally (WebP/PNG), and record prompt, seed/tool, license and origin. Never call an external image API from the skill and never block the workflow on image generation.
3. **Procedural fallback (`scripts/art.py`).** No external API, stdlib only. Brief words, palette, size, composition, density and seed hash into a generic geometric SVG programmatically; same input and seed produce the same bytes. It is a simple structural fallback, not bespoke illustration and not a claim to any specific illustration medium.

Ask for the art preference with the look intake (`direction.md`): subject/world, mood, one explicit medium if the user has one, palette relationship from the token colours, light, focal area, negative space for copy, and "must not appear". If the brief asks for a particular illustration medium and the procedural fallback cannot honestly reach it, use rungs 1 or 2 instead; for rungs 1-2 adapt the usage rules to the real asset's medium and keep the page's hierarchy clear.

```text
A [medium/story] of [subject/world], [wide/vertical composition], [light], [palette relationship],
[negative space for copy], [one focal point], [texture/detail], no text, no logos, no [banned elements].
```

Keep prompt, seed, palette and origin in `DESIGN.md` and the manifest so the result is reproducible or replaceable. Generated people or products must be labelled illustrative or replaced with the real owned asset.

## Local procedural tool (`scripts/art.py`)

```sh
python3 scripts/art.py backdrop --brief art.json --out art/ --seeds 1,2,3
python3 scripts/art.py mark --brief brand.json --out mark.svg --seed 7
python3 scripts/art.py logo --brief brand.json --out brand/ --seed 7
python3 scripts/art.py check mark.svg
python3 scripts/art.py check brand/logo.svg --kind logo
python3 scripts/art.py check brand/favicon.svg --kind favicon
python3 scripts/art.py check art/backdrop-1.svg --kind backdrop
```

`art.py` has no motif or style allowlist: any prompt words, `palette` (2-6 hex colours from tokens), `composition` words, `density` (`sparse|medium|dense`), `size` (`1440x640` default) and `seed` are folded into the deterministic hash. It emits `backdrop-<seed>.svg` plus `meta.json` with `source` (procedural), `origin`, `prompt`, `seed`, `width`, `height`, `alt`, palette/composition/density. `logo` writes a transparent `mark.svg`, `wordmark.svg`, horizontal `logo.svg` and a `favicon.svg` on a rounded contrasting background tile, plus `meta.json` with per-file manifest metadata; optional `font`, `tagline`, `ink`, `wordmark_size`, `wordmark_case`. Every SVG is checked for viewBox, accessible name, allowed elements and shape/colour minimums; marks must be flat one-ink silhouettes with at least two shapes, and favicons need a rounded contrasting tile.

## Asset manifest and checker

`scaffold.py` writes `<out>/assets/manifest.json`. Schema:

```json
{
  "assets": [
    {
      "path": "art-1.svg",
      "kind": "backdrop",
      "source": "procedural",
      "license": "project-owned",
      "origin": "art.py procedural SVG (prompt: ...; seed 3)",
      "width": 1440,
      "height": 640,
      "alt": "..."
    }
  ]
}
```

- `path` is relative to the prototype output directory; every local image referenced from HTML or CSS is listed exactly once.
- `kind` is a short asset kind (mark, favicon, wordmark, logo, backdrop, image, etc.).
- `source` is one of `owned`, `licensed`, `generated`, `procedural`.
- `license` and `origin` are non-empty; `width` and `height` are positive integers matching the intrinsic dimensions; `alt` key is always present (`""` for decorative).
- No remote image URLs (`http://`, `https://`, protocol-relative `//`) or hotlinked brand assets; no inline `<image>`, scripts or external `href`.

Check a prototype or single page:

```sh
python3 skills/product-ui/scripts/assets_check.py prototype/
python3 skills/product-ui/scripts/assets_check.py prototype/index.html --manifest prototype/assets/manifest.json
```

It scans HTML `img` `src`/`srcset`, `link rel=icon`, inline `style` and CSS `url()`; rejects remote URLs; verifies every referenced local file exists and has one manifest entry with all required fields. Exit 0 = valid, exit 2 = named findings. If a real owned asset is added, list it in the manifest with its true license/origin/dimensions instead of substituting the procedural fallback.

## Placement: background art and drops

- **Hero art belongs in the background** when art leads a hero: full-bleed behind the copy (`art-bg` + `art-bg__media` + solid/dark scrim or one masked fade), not a rounded framed plate beside the headline. Verify contrast on rendered 1440/390 screenshots because the checker skips ancestors with background images.
- **Full-bleed means edge-to-edge, zero padding:** mark full-bleed wrappers with `data-bleed="full"`, place them outside `.container` and padded sections, with zero horizontal padding/margin on the wrapper, and make sure image content itself reaches the visible edges. `check.mjs` reports full-bleed art that is inset or padded.
- **Art drops are full-width bands** between sections; use them where the page has breathing room, not between every section. Keep deliberate vertical breathing room before a band (section spacing above), and inspect the seam screenshot at desktop width.
- **Backgrounds in some sections only:** hero and one or two full-bleed bands are usually enough; keep forms, FAQ and detail sections calm and readable. Do not wallpaper every section.
- Use `data-art`, `data-layout` (`footer|cover|plate|hero`), `data-focal="x% y%"`, `data-contrast` (`contained|scrim|panel`) on an art wrapper. Decorative SVG: `aria-hidden="true"`; meaningful art: `role="img"` + `aria-label`; raster: local path, explicit `width`/`height`, `alt`. Never put dense body copy on a busy image without a scrim or field.
- Prefer compressed WebP/PNG sized for placement; `loading="lazy" decoding="async"` below the fold. No logo or illustration copied from another product.

**Motion is a brief decision, not a default.** Ask what motion is about and why (`direction.md`); animate only isolated subject layers the brief names, never a whole scene containing ground, horizon or architecture, keep motion behind copy, and always provide a `prefers-reduced-motion: reduce` stop. No shipped style-specific animation classes; write motion per brief (see `motion.md`).

## Brand mark standard

Research across modern AI product logos (Luminary, Mistral, Claude, Perplexity, Linear, Cursor, Vercel, Raycast and 109 AI homepages):

- Most funded products pair an abstract symbol with a plain sans wordmark; some use a confident wordmark alone. Hexagons, swirls, glowing orbs and rounded app tiles with a white glyph are category clichés. A specific metaphor tied to the product beats a generic one.
- **Do:** flat single ink with no gradients, glow, 3D, shadow or badge by default; transparent canvas; 2-4 bold shapes or strokes; legible silhouette at 16/32/96px on light and dark; simple lowercase wordmark; mark and wordmark in a horizontal lockup; one chromatic colour from the brand palette.
- **Don't:** generic rounded-square tile + glyph, multi-colour concentric circles, clipped badges, sparkles/emoji, swirl/hexagon, initials-in-circle, thin hairlines that vanish at 16px.
- **Try three seeds first:** test on light and dark at 16, 32 and 96px; pick by silhouette and record the chosen concept, ink and seed in `DESIGN.md`. Never copy another brand's mark or wordmark.
- **File contract:** standalone SVG with `viewBox`, `width`/`height`, `role="img"` + `aria-label` or `<title>`, no baked-in text in the mark, no `<image>`/script/remote href. Standalone mark and lockup stay transparent; the favicon always sits on a rounded background tile with a contrasting brand colour (`art.py logo` emits it; `art.py check favicon.svg` requires it). `art.py check mark.svg` rejects generic badge marks and marks with fewer than two shapes.

## Honest limits of the procedural fallback

Procedural SVG is generic geometric composition with seeded shapes, palette and a label; it cannot produce representational scenes, people, product photography, detailed illustration or a claimed illustration medium. Never describe a procedural result as bespoke illustration or a specific artistic style. When the brief needs that, use owned/real assets or a connected host image tool. Photographic/AI raster, video, 3D/WebGL and native app art are provider/pipeline dependent: the skill can prepare prompts/contracts, wire known assets and check the page, but cannot generate those models offline.

## Verify

```sh
python3 scripts/art.py check mark.svg
python3 scripts/art.py check brand/logo.svg --kind logo
python3 scripts/assets_check.py prototype/
python3 scripts/design_lint.py prototype/ --strict
bun scripts/check.mjs prototype/index.html --scheme light --out /tmp/art --states
```

Open the rendered screenshots and the 16px mark crop; if art competes with the primary action, hides content or forces a contrast waiver, choose another seed/asset, move the art or drop it.
