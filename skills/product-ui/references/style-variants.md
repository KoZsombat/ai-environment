# Style variants after the question gate

Five different first screens from the answers the user already gave. Use when the
style answer is real but the direction is still open, and seeing one page is
cheaper than arguing in adjectives. Run it **after** the question gate, never
instead of it: the brief is the user's answers, not a preset menu.

## Command

```bash
python3 scripts/style_variants.py brief.json --out variants/
python3 scripts/style_variants.py --schema
```

Stdlib only (tokens come from `scripts/palette.py`, supported fonts from
`scripts/scaffold.py`). Writes `variant-1.html` to `variant-5.html` plus a static
`index.html` chooser that links to each file. No iframes, no JS, no build step.
Put the output in `variants/` or a temp folder; it is working material, not
shipped pages.

## Brief

Required: `brand`, `main` (6-digit hex from the gate), `headline` (3-7 words,
max 12), `lead`, `primary`.

Optional fields that make the directions match the real product:

- `secondary`, `mode` (`system` default, `light`, `dark`), `lang` (`en` or `hu`).
- `adjectives`, `avoid` (lists of strings).
- `font`: one of scaffold.py's families (Bricolage Grotesque, Instrument Sans,
  Manrope, DM Sans, Plus Jakarta Sans, Geist, Inter Tight). Adds the Google Font
  link and CSS variable; omit it and the existing system stack is used with no
  font request.
- `logo`: raw inline SVG (<=4KB, no script/on* handlers/foreignObject/javascript
  or `url()` href). Rendered as the header brand mark; colours map onto palette
  variables, exact path geometry and viewBox are kept. Without it a square glyph
  mark is drawn.
- `references`: short list of strings naming the sources consulted. Shown on the
  chooser under **References consulted**; they signal a staged visual direction.
- `app`: `{"label", "meta", "fields": ["Name", ...], "action", "altAction",
  "note", "lines": [...]}`. `fields` (max 6 short labels) render as empty
  labelled rows in a static rounded phone artifact, `action` as the main button
  look, `altAction` as a quiet row. Legacy `app.lines` rows still render as ruled
  rows. No invented values, stats or extra rows.
- `differentiator` (the one idea that only fits this subject), `fiveSecond`
  (what the visitor must see in 5 seconds; `five_second` accepted) and `facts`
  (`[{"fact": "...", "source": "..."}]`, only user-supplied facts).

The script rejects missing fields, non-hex colour, bad mode, bad font, bad
references, unsafe/oversized logo and over-long copy or app data before writing
anything (exit 2).

## Hard rule: art direction before typography

Never generate or ship a text-only typographic poster when the adjectives,
references or product world describe something visual (consumer, food, travel,
creative, commerce, apps). Harvest concrete mechanisms from the references
first: stage/surface, artifact container, background geometry, control shapes,
spacing density and motif. Only if the brief is genuinely type-led should type
carry the screen.

Every direction below is a composed first screen sharing copy, tokens, font,
logo, app artifact and facts, and differing on composition, colour area, stage
shape, artifact placement, motif, density and motion.

| # | Direction (derived) | Composition | Stage / motif | Artifact & facts |
|---|---|---|---|---|
| 1 | Soft stage split | Warm paper split hero, rounded copy left, pill actions | Rounded illustrated stage, layered flat waves, sun and leaves, soft shadow | Phone signup screen on the stage, loose fact pills, facts ribbon under copy |
| 2 | Wave horizon centered | Centered headline/lead/actions on cream paper | Full-width flat layered wave horizon with ribbons and leaves | App artifact rising from the waves, two loose fact pills, compact facts ribbon |
| 3 | Illustrated still editorial | Split editorial copy left | Flat-vector still scene with depth layers, sun, hills, water, leaves, ellipse shadows (no gradients) | App artifact floating over the scene, understated two-column facts ribbon |
| 4 | Committed brand field with wavy cutout | Full main-colour field, reversed rounded headline, pill CTA | Cream organic wavy side cutout, leaf mark | App artifact in a cream rounded frame, reversed facts ribbon |
| 5 | Arch stage product editorial | Copy plus feature facts list with inline icons left | Large arch-shaped stage with sun, hills, ribbons and leaves | App artifact held in the arch, loose fact pill, ruled fact rows with sources |

Organic styling follows adjectives such as wavy, rounded, soft, playful,
welcoming, calm, organic, friendly (large radii, pill controls, layered flat
wave/blob SVG shapes, stage, soft shadow, one entrance motion). The avoid list
is enforced: **gradients** -> zero CSS/SVG gradients; **dots** -> no dot patterns
or grain; **cards** -> no bordered card grids (use stage panels, loose pills,
ruled fact ribbons); **fake data** -> only brief facts, app labels and headlines,
never invented numbers, rows or reviews.

## Guarantees in every output

- Palette tokens from `palette.py` in token blocks only; components use `var(--*)`
  and `color-mix` of tokens, so light, dark and `system` work (`mode` sets
  `<html data-theme>`). Derived paper/stage/sun tokens live in the token block.
- Full standalone HTML: `lang`, title, description, viewport, data-URI favicon,
  one `<h1>`, `<main>`, skip link, `:focus-visible` ring, reduced-motion path
  (motion inside `prefers-reduced-motion: no-preference`), 44px+ touch targets,
  real phone composition at 390px, no horizontal overflow.
- Copy is escaped; no external images or scripts; optional Google font only when
  `font` is supplied. The honest preview strip below the fold (`id="start"`,
  linked from the primary action) explains that the first screen is a direction
  preview and points back to the chooser.

## Verify before showing them

```bash
python3 scripts/design_lint.py variants/*.html --strict   # expect 0 failures, 0 warnings
bun scripts/check.mjs variants/variant-1.html --scheme light --out /tmp/v1
bun scripts/check.mjs variants/variant-5.html --scheme light --out /tmp/v5
```

Run `check.mjs` on the variants, view the 1440x900 and 390x844 PNGs, open
`variants/index.html` to confirm chooser links and references, and fix the brief
or templates rather than the tests. Never leave overlapping text, a clipped
artifact or an empty fold.

## After the user picks

The choice is a decision, not a page copy. Record it in `STYLE.md` (under the
composition plan or a short `Variants` block) and carry the values forward:

```md
## Variants (post-gate)
- Considered: variants/variant-1..5.html (generated 2026-12-17 from brief.json)
- Chosen: variant-4, "Committed brand field with wavy cutout"
- Why: user picked the committed main ground and cream cutout; kept pill radius
- Values locked from it: type voice, radius ladder, stage shape, accent area, motion budget
- Seed only: final page is rebuilt bespoke; no markup copied from the variant
```

**Second-wave check (advisory, not a ban):** before locking a pick, check the
reflex combo cream/warm paper + serif + rust/terracotta + italic emphasis word;
reject it unless the brief pins it, and don't let serif-on-paper become the
default fixed look for every subject. `check.mjs` emits a computed advisory
`second-wave?` (not a failure) for that combination. If the chosen direction is
serif-on-paper, `STYLE.md` must say the brief asked for it or record the swap to
a different direction.

Then build the real page from the chosen direction: keep the type voice, radius,
accent role, density and motion budget; write fresh markup from the brief's real
content and the composition plan. Remaining pages follow the same direction.
Never ship the variant file as the template, and never keep shipping the losing
directions as extra pages.
